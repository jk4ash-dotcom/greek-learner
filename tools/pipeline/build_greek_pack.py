#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import io
import json
import re
import unicodedata
from pathlib import Path

PACK_NAME = "Greek Learner (POC)"
PACK_VERSION = "0.1.0-poc"
GREEK_TOKEN_RE = re.compile(r"[\u0370-\u03FF\u1F00-\u1FFF]+(?:\u02BC|\u2019|')?")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def deterministic_gzip_bytes(payload: bytes) -> bytes:
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(payload)
    return buf.getvalue()


def canonical_json_bytes(obj: object) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def build_pack(repo_root: Path, out_data_dir: Path) -> dict[str, str]:
    grc_rows = json.loads((repo_root / "vendor/grcbrent/gen_ch1.json").read_text(encoding="utf-8"))
    en_rows = json.loads((repo_root / "vendor/englxxup/gen_ch1.json").read_text(encoding="utf-8"))
    lex_bundle = json.loads((repo_root / "vendor/lexicon/gen_ch1_lexicon.json").read_text(encoding="utf-8"))

    en_by_key = {(int(r["chapter"]), int(r["verse"])): nfc(r["text"]) for r in en_rows}
    token_analyses = lex_bundle["token_analyses"]
    raw_glosses = lex_bundle["glosses"]

    verses = []
    used_gloss_ids: set[str] = set()
    total_tokens = 0

    for row in sorted(grc_rows, key=lambda r: (int(r["chapter"]), int(r["verse"]))):
        ch = int(row["chapter"])
        vs = int(row["verse"])
        verse_id = f"Gen.{ch}.{vs}"
        greek_text = nfc(row["text"])
        english_text = en_by_key.get((ch, vs))
        if english_text is None:
            raise ValueError(f"Missing englxxup companion for {verse_id}")

        words = []
        for match in GREEK_TOKEN_RE.finditer(greek_text):
            surface = nfc(match.group(0))
            analysis = token_analyses.get(surface)
            if analysis is None:
                raise ValueError(f"Unresolved Greek token {surface!r} in {verse_id}")
            gloss_id = analysis["glossId"]
            if gloss_id not in raw_glosses or gloss_id.startswith("stub:"):
                raise ValueError(f"Missing or stub gloss {gloss_id!r} for {surface!r} in {verse_id}")
            used_gloss_ids.add(gloss_id)
            words.append(
                {
                    "grc": surface,
                    "lemma": nfc(analysis["lemma"]),
                    "pos": analysis["pos"],
                    "glossId": gloss_id,
                }
            )
            total_tokens += 1

        verses.append(
            {
                "id": verse_id,
                "book": "Gen",
                "chapter": ch,
                "verse": vs,
                "greek": greek_text,
                "english": {
                    "text": english_text,
                    "source": "eBible englxxup (Updated Brenton)",
                    "license": "Public Domain",
                },
                "words": words,
            }
        )

    glosses = {
        gid: {
            "id": gid,
            "lemma": nfc(raw_glosses[gid]["lemma"]),
            "pos": raw_glosses[gid]["pos"],
            "primary": nfc(raw_glosses[gid]["primary"]),
            "senses": [nfc(s) for s in raw_glosses[gid]["senses"]],
            "definition": nfc(raw_glosses[gid]["definition"]),
            "source": raw_glosses[gid]["source"],
            "strong": raw_glosses[gid].get("strong", ""),
        }
        for gid in sorted(used_gloss_ids)
    }

    gen_pack = {
        "meta": {
            "name": PACK_NAME,
            "version": PACK_VERSION,
            "scope": "Genesis chapter 1 (LXX grcbrent + englxxup)",
            "book": "Gen",
            "title": "Genesis",
            "division": "Pentateuch",
            "greek": {
                "source": "eBible grcbrent (Brenton LXX)",
                "license": "Public Domain",
            },
            "english": {
                "source": "eBible englxxup (Updated Brenton)",
                "license": "Public Domain",
            },
            "glosses": {
                "source": "STEPBible TBESG (CC BY 4.0) + Dodson (CC0 1.0) + Abbott-Smith (PD)",
                "license": "CC BY 4.0 / CC0 1.0 / Public Domain",
            },
        },
        "chapters": [
            {
                "book": "Gen",
                "chapter": 1,
                "verseIds": [v["id"] for v in verses],
            }
        ],
        "verses": verses,
    }

    catalog = {
        "name": PACK_NAME,
        "version": PACK_VERSION,
        "scope": "Genesis chapter 1 (LXX grcbrent + englxxup)",
        "navOrder": "Catholic 73-book canon (46 OT + 27 NT)",
        "books": [
            {
                "osis": "Gen",
                "title": "Genesis",
                "division": "Pentateuch",
                "order": 1,
                "chapters": 1,
                "verses": len(verses),
                "asset": "books/Gen.json",
                "assetGz": "books/Gen.json.gz",
            }
        ],
        "glossesAsset": "data/glosses.json",
        "glossesAssetGz": "data/glosses.json.gz",
        "totals": {
            "books": 1,
            "verses": len(verses),
            "tokens": total_tokens,
            "glosses": len(glosses),
            "glossStubs": 0,
        },
    }

    books_dir = out_data_dir / "books"
    books_dir.mkdir(parents=True, exist_ok=True)

    gen_gz_path = books_dir / "Gen.json.gz"
    glosses_gz_path = out_data_dir / "glosses.json.gz"
    catalog_path = out_data_dir / "catalog.json"

    gen_gz_bytes = deterministic_gzip_bytes(canonical_json_bytes(gen_pack))
    glosses_gz_bytes = deterministic_gzip_bytes(canonical_json_bytes(glosses))
    catalog_bytes = canonical_json_bytes(catalog)

    gen_gz_path.write_bytes(gen_gz_bytes)
    glosses_gz_path.write_bytes(glosses_gz_bytes)
    catalog_path.write_bytes(catalog_bytes)

    return {
        "Gen.json.gz": hashlib.sha256(gen_gz_bytes).hexdigest(),
        "glosses.json.gz": hashlib.sha256(glosses_gz_bytes).hexdigest(),
        "catalog.json": hashlib.sha256(catalog_bytes).hexdigest(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build deterministic Greek Learner asset packs.")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output assets data directory (default: app/src/main/assets/data)",
    )
    args = parser.parse_args()
    repo_root = Path(__file__).resolve().parents[2]
    out_dir = args.out if args.out is not None else repo_root / "app/src/main/assets/data"
    shas = build_pack(repo_root, out_dir)
    print(json.dumps(shas, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import html
import io
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

PACK_NAME = "Greek Learner (POC)"
PACK_VERSION = "0.1.18-poc"
PACK_SCOPE = "Complete 73-book Catholic Bible in Koine Greek: Full 46-book Old Testament (Gen-2Macc, LXX grcbrent + englxxup) + Full 27-book New Testament (Matt-Rev, SBLGNT + stripped macula-greek + Douay-Rheims Challoner) — 73 of 73 Catholic canon books"
GREEK_TOKEN_RE = re.compile(r"[\u0370-\u03FF\u1F00-\u1FFF]+(?:\u02BC|\u2019|')?")
INVISIBLE_FORMAT_RE = re.compile(r"[\u00ad\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
HTML_BLOCK_TAG_RE = re.compile(r"</?(?:br|lb|date|author)\b[^>]*>", re.IGNORECASE)
HTML_TAG_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"\s+")
SPACE_BEFORE_PUNCT_RE = re.compile(r"\s+([,.;:)])")
SPACE_AFTER_OPEN_RE = re.compile(r"([(\[])\s+")
SOURCE_LOWERCASE_PROPER_OVERRIDES = frozenset({("Gen.46.31:27", "χαναὰν"), ("2Kgs.25.10:9", "χαλδαίων"), ("1Chr.21.1:13", "ἰσραήλ"), ("1Chr.21.2:4", "δαυὶδ"), ("Neh.12.17:9", "βαλγὰς"), ("Ezek.21.2:7", "θαιμὰν"), ("Ezek.48.28:23", "βαριμὼθ"), ("Dan.14.39:2", "δανιὴλ"), ("Jer.52.7:42", "ἄραβα"), ("Ezek.36.33:2", "ἀδωναῒ"), ("Ezek.36.37:2", "ἀδωναῒ")})
ALLOWED_POS = frozenset(
    {
        "noun",
        "verb",
        "adjective",
        "adverb",
        "pronoun",
        "article",
        "preposition",
        "conjunction",
        "particle",
        "numeral",
        "interjection",
        "proper noun",
    }
)
BOOKS = [
    ("Gen", "Genesis", "Pentateuch", 1, "gen.json"),
    ("Exo", "Exodus", "Pentateuch", 2, "exo.json"),
    ("Lev", "Leviticus", "Pentateuch", 3, "lev.json"),
    ("Num", "Numbers", "Pentateuch", 4, "num.json"),
    ("Deut", "Deuteronomy", "Pentateuch", 5, "deut.json"),
    ("Josh", "Joshua", "Historical Books", 6, "josh.json"),
    ("Judg", "Judges", "Historical Books", 7, "judg.json"),
    ("Ruth", "Ruth", "Historical Books", 8, "ruth.json"),
    ("1Sam", "1 Samuel", "Historical Books", 9, "1sam.json"),
    ("2Sam", "2 Samuel", "Historical Books", 10, "2sam.json"),
    ("1Kgs", "1 Kings", "Historical Books", 11, "1kgs.json"),
    ("2Kgs", "2 Kings", "Historical Books", 12, "2kgs.json"),
    ("1Chr", "1 Chronicles", "Historical Books", 13, "1chr.json"),
    ("2Chr", "2 Chronicles", "Historical Books", 14, "2chr.json"),
    ("Ezra", "Ezra", "Historical Books", 15, "ezra.json"),
    ("Neh", "Nehemiah", "Historical Books", 16, "neh.json"),
    ("Tob", "Tobit", "Historical Books", 17, "tob.json"),
    ("Jdt", "Judith", "Historical Books", 18, "jdt.json"),
    ("Esth", "Esther", "Historical Books", 19, "esth.json"),
    ("Job", "Job", "Wisdom Books", 20, "job.json"),
    ("Ps", "Psalms", "Wisdom Books", 21, "ps.json"),
    ("Prov", "Proverbs", "Wisdom Books", 22, "prov.json"),
    ("Eccl", "Ecclesiastes", "Wisdom Books", 23, "eccl.json"),
    ("Song", "Song of Songs", "Wisdom Books", 24, "song.json"),
    ("Wis", "Wisdom", "Wisdom Books", 25, "wis.json"),
    ("Sir", "Sirach", "Wisdom Books", 26, "sir.json"),
    ("Isa", "Isaiah", "Prophetic Books", 27, "isa.json"),
    ("Jer", "Jeremiah", "Prophetic Books", 28, "jer.json"),
    ("Lam", "Lamentations", "Prophetic Books", 29, "lam.json"),
    ("Bar", "Baruch", "Prophetic Books", 30, "bar.json"),
    ("Ezek", "Ezekiel", "Prophetic Books", 31, "ezek.json"),
    ("Dan", "Daniel", "Prophetic Books", 32, "dan.json"),
    ("Hos", "Hosea", "Prophetic Books", 33, "hos.json"),
    ("Joel", "Joel", "Prophetic Books", 34, "joel.json"),
    ("Amos", "Amos", "Prophetic Books", 35, "amos.json"),
    ("Obad", "Obadiah", "Prophetic Books", 36, "obad.json"),
    ("Jonah", "Jonah", "Prophetic Books", 37, "jonah.json"),
    ("Mic", "Micah", "Prophetic Books", 38, "mic.json"),
    ("Nah", "Nahum", "Prophetic Books", 39, "nah.json"),
    ("Hab", "Habakkuk", "Prophetic Books", 40, "hab.json"),
    ("Zeph", "Zephaniah", "Prophetic Books", 41, "zeph.json"),
    ("Hag", "Haggai", "Prophetic Books", 42, "hag.json"),
    ("Zech", "Zechariah", "Prophetic Books", 43, "zech.json"),
    ("Mal", "Malachi", "Prophetic Books", 44, "mal.json"),
    ("1Macc", "1 Maccabees", "Historical Books", 45, "1macc.json"),
    ("2Macc", "2 Maccabees", "Historical Books", 46, "2macc.json"),
    ("Matt", "Matthew", "Gospels", 47, "matt.json"),
    ("Mark", "Mark", "Gospels", 48, "mark.json"),
    ("Luke", "Luke", "Gospels", 49, "luke.json"),
    ("John", "John", "Gospels", 50, "john.json"),
    ("Acts", "Acts", "Acts", 51, "acts.json"),
    ("Rom", "Romans", "Pauline Epistles", 52, "rom.json"),
    ("1Cor", "1 Corinthians", "Pauline Epistles", 53, "1cor.json"),
    ("2Cor", "2 Corinthians", "Pauline Epistles", 54, "2cor.json"),
    ("Gal", "Galatians", "Pauline Epistles", 55, "gal.json"),
    ("Eph", "Ephesians", "Pauline Epistles", 56, "eph.json"),
    ("Phil", "Philippians", "Pauline Epistles", 57, "phil.json"),
    ("Col", "Colossians", "Pauline Epistles", 58, "col.json"),
    ("1Thess", "1 Thessalonians", "Pauline Epistles", 59, "1thess.json"),
    ("2Thess", "2 Thessalonians", "Pauline Epistles", 60, "2thess.json"),
    ("1Tim", "1 Timothy", "Pauline Epistles", 61, "1tim.json"),
    ("2Tim", "2 Timothy", "Pauline Epistles", 62, "2tim.json"),
    ("Titus", "Titus", "Pauline Epistles", 63, "titus.json"),
    ("Phlm", "Philemon", "Pauline Epistles", 64, "phlm.json"),
    ("Heb", "Hebrews", "Pauline Epistles", 65, "heb.json"),
    ("Jas", "James", "Catholic Epistles", 66, "jas.json"),
    ("1Pet", "1 Peter", "Catholic Epistles", 67, "1pet.json"),
    ("2Pet", "2 Peter", "Catholic Epistles", 68, "2pet.json"),
    ("1John", "1 John", "Catholic Epistles", 69, "1john.json"),
    ("2John", "2 John", "Catholic Epistles", 70, "2john.json"),
    ("3John", "3 John", "Catholic Epistles", 71, "3john.json"),
    ("Jude", "Jude", "Catholic Epistles", 72, "jude.json"),
    ("Rev", "Revelation", "Revelation", 73, "rev.json"),
]
NT_BOOKS = frozenset({"Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"})


def nfc(text: str) -> str:
    return INVISIBLE_FORMAT_RE.sub("", unicodedata.normalize("NFC", text))


def clean_gloss_text(text: str) -> str:
    cleaned = HTML_BLOCK_TAG_RE.sub(" ", nfc(text))
    cleaned = HTML_TAG_RE.sub("", cleaned)
    cleaned = html.unescape(cleaned)
    cleaned = WHITESPACE_RE.sub(" ", cleaned).strip()
    cleaned = SPACE_BEFORE_PUNCT_RE.sub(r"\1", cleaned)
    cleaned = SPACE_AFTER_OPEN_RE.sub(r"\1", cleaned)
    return nfc(cleaned)


def is_capitalized(text: str) -> bool:
    for ch in text:
        if ch.isalpha():
            return ch.isupper()
    return False


def deterministic_gzip_bytes(payload: bytes) -> bytes:
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(payload)
    return buf.getvalue()


def canonical_json_bytes(obj: object) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def build_pack(repo_root: Path, out_data_dir: Path) -> dict[str, str]:
    lex_bundle = json.loads((repo_root / "vendor/lexicon/lexicon.json").read_text(encoding="utf-8"))
    token_analyses = lex_bundle["token_analyses"]
    verse_overrides = lex_bundle.get("verse_overrides", {})
    raw_glosses = lex_bundle["glosses"]

    for override_key, override in verse_overrides.items():
        expected_surface = override.get("surface")
        if not isinstance(expected_surface, str) or not expected_surface.strip():
            raise ValueError(f"Verse override at {override_key} must specify non-empty 'surface'")

    books_dir = out_data_dir / "books"
    books_dir.mkdir(parents=True, exist_ok=True)

    used_gloss_ids: set[str] = set()
    used_override_keys: set[str] = set()
    catalog_books = []
    total_verses = 0
    total_tokens = 0
    shas: dict[str, str] = {}

    for osis, title, division, order, filename in BOOKS:
        is_nt = osis in NT_BOOKS
        grc_dir = "vendor/sblgnt_macula" if is_nt else "vendor/grcbrent"
        en_dir = "vendor/drbo" if is_nt else "vendor/englxxup"
        en_source_label = "Douay-Rheims Challoner (drbo.org)" if is_nt else "eBible englxxup (Updated Brenton)"
        grc_source_meta = (
            {"source": "Faithlife SBLGNT + stripped Clear-Bible/macula-greek", "license": "CC BY 4.0"}
            if is_nt
            else {"source": "eBible grcbrent (Brenton LXX)", "license": "Public Domain"}
        )
        grc_rows = json.loads((repo_root / grc_dir / filename).read_text(encoding="utf-8"))
        en_rows = json.loads((repo_root / en_dir / filename).read_text(encoding="utf-8"))
        en_by_key = {(int(r["chapter"]), int(r["verse"])): nfc(r["text"]) for r in en_rows}

        verses = []
        chapter_verse_ids: dict[int, list[str]] = defaultdict(list)

        for row in sorted(grc_rows, key=lambda r: (int(r["chapter"]), int(r["verse"]))):
            ch = int(row["chapter"])
            vs = int(row["verse"])
            verse_id = f"{osis}.{ch}.{vs}"
            greek_text = nfc(row["text"])
            english_text = en_by_key.get((ch, vs))
            if english_text is None:
                raise ValueError(f"Missing englxxup companion for {verse_id}")

            words = []
            nt_tokens = row.get("tokens") if is_nt else None
            matches = list(GREEK_TOKEN_RE.finditer(greek_text))
            if is_nt and (not isinstance(nt_tokens, list) or len(nt_tokens) != len(matches)):
                raise ValueError(f"NT token alignment mismatch in {verse_id}: {len(matches)} vs {len(nt_tokens or [])}")
            for token_index, match in enumerate(matches):
                surface = nfc(match.group(0))
                override_key = f"{verse_id}:{token_index}"
                override = verse_overrides.get(override_key)
                if override is not None:
                    expected_surface = override.get("surface")
                    if not isinstance(expected_surface, str) or not expected_surface.strip():
                        raise ValueError(f"Verse override at {override_key} must specify non-empty 'surface'")
                    if nfc(expected_surface) != surface:
                        raise ValueError(
                            f"Verse override surface mismatch at {override_key}: expected {expected_surface!r}, got {surface!r}"
                        )
                    analysis = override
                    used_override_keys.add(override_key)
                elif is_nt:
                    nt_tok = nt_tokens[token_index]
                    if nfc(nt_tok["surface"]) != surface:
                        raise ValueError(f"NT surface mismatch at {override_key}: {nt_tok['surface']!r} != {surface!r}")
                    analysis = nt_tok
                else:
                    analysis = token_analyses.get(surface)
                if analysis is None:
                    raise ValueError(f"Unresolved Greek token {surface!r} in {verse_id}")
                gloss_id = analysis["glossId"]
                if gloss_id not in raw_glosses or gloss_id.startswith("stub:"):
                    raise ValueError(f"Missing or stub gloss {gloss_id!r} for {surface!r} in {verse_id}")
                pos = analysis["pos"]
                if pos not in ALLOWED_POS:
                    raise ValueError(f"Invalid POS {pos!r} for {surface!r} in {verse_id}")
                if (
                    pos == "proper noun"
                    and not is_capitalized(surface)
                    and (override_key, surface) not in SOURCE_LOWERCASE_PROPER_OVERRIDES
                ):
                    raise ValueError(f"Lowercase token {surface!r} resolved to proper noun in {override_key}")
                gloss_pos = raw_glosses[gloss_id]["pos"]
                if pos != gloss_pos:
                    raise ValueError(
                        f"Token POS {pos!r} != gloss POS {gloss_pos!r} for {surface!r} ({gloss_id}) in {verse_id}"
                    )
                used_gloss_ids.add(gloss_id)
                words.append(
                    {
                        "grc": surface,
                        "lemma": nfc(analysis["lemma"]),
                        "pos": pos,
                        "glossId": gloss_id,
                    }
                )
                total_tokens += 1

            chapter_verse_ids[ch].append(verse_id)
            verses.append(
                {
                    "id": verse_id,
                    "book": osis,
                    "chapter": ch,
                    "verse": vs,
                    "greek": greek_text,
                    "english": {
                        "text": english_text,
                        "source": en_source_label,
                        "license": "Public Domain",
                    },
                    "words": words,
                }
            )

        chapters = [
            {
                "book": osis,
                "chapter": ch,
                "verseIds": chapter_verse_ids[ch],
            }
            for ch in sorted(chapter_verse_ids)
        ]

        book_pack = {
            "meta": {
                "name": PACK_NAME,
                "version": PACK_VERSION,
                "scope": PACK_SCOPE,
                "book": osis,
                "title": title,
                "division": division,
                "greek": grc_source_meta,
                "english": {
                    "source": en_source_label,
                    "license": "Public Domain",
                },
                "glosses": {
                    "source": "STEPBible TBESG (CC BY 4.0) + Dodson (CC0 1.0) + Abbott-Smith (PD) + Curated LXX/NT (PD)",
                    "license": "CC BY 4.0 / CC0 1.0 / Public Domain",
                },
            },
            "chapters": chapters,
            "verses": verses,
        }

        book_gz_name = f"{osis}.json.gz"
        book_gz_bytes = deterministic_gzip_bytes(canonical_json_bytes(book_pack))
        (books_dir / book_gz_name).write_bytes(book_gz_bytes)
        shas[book_gz_name] = hashlib.sha256(book_gz_bytes).hexdigest()

        total_verses += len(verses)
        catalog_books.append(
            {
                "osis": osis,
                "title": title,
                "division": division,
                "order": order,
                "chapters": len(chapters),
                "verses": len(verses),
                "asset": f"books/{osis}.json",
                "assetGz": f"books/{osis}.json.gz",
            }
        )

    unused_overrides = sorted(set(verse_overrides.keys()) - used_override_keys)
    if unused_overrides:
        raise ValueError(f"Unused verse_overrides entries: {unused_overrides[:10]}")

    glosses = {}
    for gid in sorted(used_gloss_ids):
        rg = raw_glosses[gid]
        g_pos = rg["pos"]
        if g_pos not in ALLOWED_POS:
            raise ValueError(f"Invalid gloss POS {g_pos!r} for {gid}")
        glosses[gid] = {
            "id": gid,
            "lemma": nfc(rg["lemma"]),
            "pos": g_pos,
            "primary": clean_gloss_text(rg["primary"]),
            "senses": [clean_gloss_text(s) for s in rg["senses"]],
            "definition": clean_gloss_text(rg["definition"]),
            "source": nfc(rg["source"]),
            "strong": nfc(rg.get("strong", "")),
        }

    catalog = {
        "name": PACK_NAME,
        "version": PACK_VERSION,
        "scope": PACK_SCOPE,
        "navOrder": "Catholic 73-book canon (46 OT + 27 NT)",
        "books": catalog_books,
        "glossesAsset": "data/glosses.json",
        "glossesAssetGz": "data/glosses.json.gz",
        "totals": {
            "books": len(catalog_books),
            "verses": total_verses,
            "tokens": total_tokens,
            "glosses": len(glosses),
            "glossStubs": 0,
        },
    }

    glosses_gz_bytes = deterministic_gzip_bytes(canonical_json_bytes(glosses))
    catalog_bytes = canonical_json_bytes(catalog)

    (out_data_dir / "glosses.json.gz").write_bytes(glosses_gz_bytes)
    (out_data_dir / "catalog.json").write_bytes(catalog_bytes)

    shas["glosses.json.gz"] = hashlib.sha256(glosses_gz_bytes).hexdigest()
    shas["catalog.json"] = hashlib.sha256(catalog_bytes).hexdigest()
    return shas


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
    print(json.dumps(shas, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

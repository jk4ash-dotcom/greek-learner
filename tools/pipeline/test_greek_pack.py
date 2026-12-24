import gzip
import hashlib
import json
import re
import tempfile
import unicodedata
import unittest
from pathlib import Path

from build_greek_pack import ALLOWED_POS, build_pack

REPO = Path(__file__).resolve().parents[2]
ASSETS_DATA = REPO / "app/src/main/assets/data"
VERSE_MAP = REPO / "vendor/verse_map_mt_lxx_vulgate.json"
FORBIDDEN_KEYS = {"@ln", "@domain", "ln", "domain", "marble_domain", "semantic_domain"}
FORBIDDEN_PROVENANCE = re.compile(
    r"\b(?:CC-BY-SA|CC BY-SA|CC-BY-NC|CC BY-NC|CATSS|CCAT|MorphGNT|lxx-morph|lxx-swete)\b",
    re.IGNORECASE,
)
FORBIDDEN_AGENT_LEAKS = re.compile(
    r"\b(?:grammateus|scriba|sofer|mahomes|andy|flagged|review pass|check by|TODO|TBD)\b",
    re.IGNORECASE,
)


def walk_keys(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from walk_keys(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from walk_keys(item)


class GreekPackPipelineTest(unittest.TestCase):
    def test_deterministic_rebuild_matches_shipped_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "data"
            shas_a = build_pack(REPO, out)
            with tempfile.TemporaryDirectory() as tmp2:
                out2 = Path(tmp2) / "data"
                shas_b = build_pack(REPO, out2)
                self.assertEqual(shas_a, shas_b)

            for rel in ("books/Gen.json.gz", "glosses.json.gz", "catalog.json"):
                self.assertEqual(
                    (ASSETS_DATA / rel).read_bytes(),
                    (out / rel).read_bytes(),
                    f"Shipped {rel} differs from deterministic rebuild",
                )

    def test_catalog_and_genesis_full_parity_zero_stubs(self):
        catalog = json.loads((ASSETS_DATA / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["version"], "0.1.1-poc")
        self.assertEqual(catalog["totals"]["books"], 1)
        self.assertEqual(catalog["books"][0]["chapters"], 50)
        self.assertEqual(catalog["totals"]["verses"], 1532)
        self.assertEqual(catalog["totals"]["tokens"], 32789)
        self.assertEqual(catalog["totals"]["glossStubs"], 0)

        gen = json.loads(gzip.decompress((ASSETS_DATA / "books/Gen.json.gz").read_bytes()).decode("utf-8"))
        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))

        grc_src = json.loads((REPO / "vendor/grcbrent/gen.json").read_text(encoding="utf-8"))
        en_src = json.loads((REPO / "vendor/englxxup/gen.json").read_text(encoding="utf-8"))

        self.assertEqual(len(gen["verses"]), 1532)
        self.assertEqual(len(gen["chapters"]), 50)
        self.assertEqual([c["chapter"] for c in gen["chapters"]], list(range(1, 51)))
        self.assertEqual(sum(len(c["verseIds"]) for c in gen["chapters"]), 1532)

        token_count = 0
        used_gloss_ids = set()
        for idx, verse in enumerate(gen["verses"]):
            exp_ch = int(grc_src[idx]["chapter"])
            exp_vs = int(grc_src[idx]["verse"])
            self.assertEqual(verse["id"], f"Gen.{exp_ch}.{exp_vs}")
            self.assertEqual(verse["greek"], unicodedata.normalize("NFC", grc_src[idx]["text"]))
            self.assertEqual(verse["english"]["text"], unicodedata.normalize("NFC", en_src[idx]["text"]))
            self.assertGreater(len(verse["words"]), 0)
            for tok in verse["words"]:
                token_count += 1
                self.assertEqual(tok["grc"], unicodedata.normalize("NFC", tok["grc"]))
                self.assertEqual(tok["lemma"], unicodedata.normalize("NFC", tok["lemma"]))
                self.assertIn(tok["pos"], ALLOWED_POS, f"Invalid token POS {tok['pos']!r} in {verse['id']}")
                gid = tok["glossId"]
                self.assertFalse(gid.startswith("stub:"), f"Stub gloss in {verse['id']}: {tok}")
                self.assertIn(gid, glosses)
                used_gloss_ids.add(gid)
                g = glosses[gid]
                self.assertIn(g["pos"], ALLOWED_POS, f"Invalid gloss POS {g['pos']!r} for {gid}")
                self.assertTrue(g["primary"].strip())
                self.assertTrue(g["definition"].strip())
                self.assertTrue(g["source"].strip())
                self.assertNotEqual(g["source"], "stub")

        self.assertEqual(token_count, 32789)
        self.assertEqual(len(glosses), catalog["totals"]["glosses"])
        self.assertEqual(set(glosses.keys()), used_gloss_ids, "Unused glosses found in shipped glosses.json.gz")

    def test_genesis_lxx_curated_glosses_and_pronoun_guards(self):
        gen = json.loads(gzip.decompress((ASSETS_DATA / "books/Gen.json.gz").read_bytes()).decode("utf-8"))
        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))
        by_lemma = {g["lemma"]: g for g in glosses.values()}

        self.assertIn("firmament", by_lemma["στερέωμα"]["primary"].lower())
        self.assertIn("gathering", by_lemma["σύστημα"]["primary"].lower())
        self.assertIn("tree", by_lemma["ξύλον"]["primary"].lower())
        self.assertIn("hover", by_lemma["ἐπιφέρω"]["primary"].lower())
        self.assertIn("gathering", by_lemma["συναγωγή"]["primary"].lower())
        self.assertIn("herb", by_lemma["βοτάνη"]["primary"].lower())
        self.assertIn("covenant", by_lemma["διαθήκη"]["primary"].lower())
        self.assertIn("burnt offering", by_lemma["ὁλοκάρπωσις"]["primary"].lower())

        for verse in gen["verses"]:
            for w in verse["words"]:
                if w["grc"] in ("αὐτούς", "αὐτοὺς"):
                    self.assertEqual(w["lemma"], "αὐτός", f"Mis-lemmatized {w['grc']} in {verse['id']}")

    def test_zero_soft_hyphens_in_assets_and_vendor(self):
        for rel in ("catalog.json",):
            raw = (ASSETS_DATA / rel).read_text(encoding="utf-8")
            self.assertNotIn("\u00ad", raw, f"Soft hyphen U+00AD found in {rel}")
        for rel in ("books/Gen.json.gz", "glosses.json.gz"):
            raw = gzip.decompress((ASSETS_DATA / rel).read_bytes()).decode("utf-8")
            self.assertNotIn("\u00ad", raw, f"Soft hyphen U+00AD found in {rel}")
        for vendor_json in sorted((REPO / "vendor").rglob("*.json")):
            raw = vendor_json.read_text(encoding="utf-8")
            self.assertNotIn("\u00ad", raw, f"Soft hyphen U+00AD found in {vendor_json.relative_to(REPO)}")

    def test_polytonic_greek_nfc_preserved(self):
        gen = json.loads(gzip.decompress((ASSETS_DATA / "books/Gen.json.gz").read_bytes()).decode("utf-8"))
        v1 = gen["verses"][0]
        self.assertIn("ἀρχῇ", v1["greek"])
        self.assertIn("ἐποίησεν", v1["greek"])
        self.assertIn("γῆν", v1["greek"])
        has_polytonic = any(
            0x1F00 <= ord(ch) <= 0x1FFF
            for v in gen["verses"]
            for ch in v["greek"]
        )
        self.assertTrue(has_polytonic, "Expected polytonic Greek codepoints (U+1F00..U+1FFF)")

    def test_zero_marble_sa_nc_catss_and_agent_leaks_in_assets_and_vendor(self):
        json_payloads = [
            ("catalog.json", json.loads((ASSETS_DATA / "catalog.json").read_text(encoding="utf-8"))),
            ("Gen.json.gz", json.loads(gzip.decompress((ASSETS_DATA / "books/Gen.json.gz").read_bytes()).decode("utf-8"))),
            ("glosses.json.gz", json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))),
        ]
        for vendor_json in sorted((REPO / "vendor").rglob("*.json")):
            rel = str(vendor_json.relative_to(REPO))
            json_payloads.append((rel, json.loads(vendor_json.read_text(encoding="utf-8"))))

        scanned_labels = {label for label, _ in json_payloads}
        self.assertTrue(any(l.startswith("vendor/grcbrent/") for l in scanned_labels))
        self.assertTrue(any(l.startswith("vendor/englxxup/") for l in scanned_labels))
        self.assertTrue(any(l.startswith("vendor/lexicon/") for l in scanned_labels))

        for label, payload in json_payloads:
            keys = set(walk_keys(payload))
            bad_keys = keys & FORBIDDEN_KEYS
            self.assertFalse(bad_keys, f"{label} contains forbidden MARBLE/domain keys: {bad_keys}")
            raw_text = json.dumps(payload, ensure_ascii=False)
            self.assertIsNone(
                FORBIDDEN_PROVENANCE.search(raw_text),
                f"{label} references forbidden SA/NC/CATSS/MorphGNT provenance",
            )
            self.assertIsNone(
                FORBIDDEN_AGENT_LEAKS.search(raw_text),
                f"{label} contains agent/draft leak term",
            )

    def test_verse_map_mt_lxx_vulgate_integrity(self):
        digest = hashlib.sha256(VERSE_MAP.read_bytes()).hexdigest()
        self.assertEqual(
            digest,
            "e70551b60e7da6bb15415df6ede011f51e25ccf557803e215ad621f8c4fa503a",
        )
        vm = json.loads(VERSE_MAP.read_text(encoding="utf-8"))
        self.assertEqual(vm["schema_version"], "1.0")
        self.assertEqual(vm["entry_count"], 225)
        self.assertEqual(len(vm["entries"]), 225)
        self.assertEqual(len(vm["books_covered"]), 25)
        for entry in vm["entries"]:
            for required in ("book", "lxxRef", "vulgateRef", "mtRef", "kind"):
                self.assertIn(required, entry)


if __name__ == "__main__":
    unittest.main()

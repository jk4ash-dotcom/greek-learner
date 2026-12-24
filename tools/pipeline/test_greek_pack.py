import gzip
import hashlib
import json
import re
import tempfile
import unicodedata
import unittest
from pathlib import Path

from build_greek_pack import ALLOWED_POS, BOOKS, build_pack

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
EXPECTED_BOOKS = [
    ("Gen", "gen.json", 50, 1532, 32789),
    ("Exo", "exo.json", 40, 1164, 24823),
    ("Lev", "lev.json", 27, 859, 19134),
    ("Num", "num.json", 36, 1288, 25052),
    ("Deut", "deut.json", 34, 958, 22842),
]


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

            rels = [f"books/{osis}.json.gz" for osis, *_ in BOOKS] + ["glosses.json.gz", "catalog.json"]
            for rel in rels:
                self.assertEqual(
                    (ASSETS_DATA / rel).read_bytes(),
                    (out / rel).read_bytes(),
                    f"Shipped {rel} differs from deterministic rebuild",
                )

    def test_catalog_and_pentateuch_books_full_parity_zero_stubs(self):
        catalog = json.loads((ASSETS_DATA / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["version"], "0.1.3-poc")
        self.assertEqual(catalog["totals"]["books"], 5)
        self.assertEqual(catalog["totals"]["verses"], 5801)
        self.assertEqual(catalog["totals"]["tokens"], 124640)
        self.assertEqual(catalog["totals"]["glossStubs"], 0)

        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))
        used_gloss_ids = set()
        total_tokens = 0

        for idx_book, (osis, filename, exp_ch, exp_vs, exp_tok) in enumerate(EXPECTED_BOOKS):
            self.assertEqual(catalog["books"][idx_book]["osis"], osis)
            self.assertEqual(catalog["books"][idx_book]["chapters"], exp_ch)
            self.assertEqual(catalog["books"][idx_book]["verses"], exp_vs)

            pack = json.loads(gzip.decompress((ASSETS_DATA / f"books/{osis}.json.gz").read_bytes()).decode("utf-8"))
            grc_src = json.loads((REPO / "vendor/grcbrent" / filename).read_text(encoding="utf-8"))
            en_src = json.loads((REPO / "vendor/englxxup" / filename).read_text(encoding="utf-8"))

            self.assertEqual(len(pack["verses"]), exp_vs)
            self.assertEqual(len(pack["chapters"]), exp_ch)
            self.assertEqual([c["chapter"] for c in pack["chapters"]], list(range(1, exp_ch + 1)))
            self.assertEqual(sum(len(c["verseIds"]) for c in pack["chapters"]), exp_vs)

            book_tokens = 0
            for idx, verse in enumerate(pack["verses"]):
                ch_num = int(grc_src[idx]["chapter"])
                vs_num = int(grc_src[idx]["verse"])
                self.assertEqual(verse["id"], f"{osis}.{ch_num}.{vs_num}")
                self.assertEqual(verse["greek"], unicodedata.normalize("NFC", grc_src[idx]["text"]))
                self.assertEqual(verse["english"]["text"], unicodedata.normalize("NFC", en_src[idx]["text"]))
                self.assertGreater(len(verse["words"]), 0)
                for tok in verse["words"]:
                    book_tokens += 1
                    total_tokens += 1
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

            self.assertEqual(book_tokens, exp_tok)

        self.assertEqual(total_tokens, 124640)
        self.assertEqual(len(glosses), catalog["totals"]["glosses"])
        self.assertEqual(set(glosses.keys()), used_gloss_ids, "Unused glosses found in shipped glosses.json.gz")

    def test_lxx_curated_glosses_and_homograph_guards(self):
        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))
        by_lemma = {g["lemma"]: g for g in glosses.values()}

        expected_substrs = {
            "στερέωμα": "firmament",
            "σύστημα": "gathering",
            "ξύλον": "tree",
            "ἐπιφέρω": "hover",
            "συναγωγή": "gathering",
            "βοτάνη": "herb",
            "διαθήκη": "covenant",
            "ὁλοκάρπωσις": "burnt offering",
            "ὁλοκαύτωμα": "burnt offering",
            "λέπρα": "mildew",
            "χαλκοῦς": "bronze",
            "σημεῖον": "signal-pole",
            "παραβολή": "oracle",
            "εὐλογία": "blessing",
            "εὔχομαι": "vow",
            "ἁγνισμός": "consecration",
            "ἐπιφαίνω": "shine",
            "ἐλεέω": "mercy",
            "φυγαδευτήριον": "refuge",
            "ἀγχιστεύω": "avenger",
            "ἀκουσίως": "unintentionally",
            "φονευτής": "manslayer",
            "δικαίωμα": "ordinance",
            "ἀνάθεμα": "destruction",
            "ἀναθεματίζω": "destruction",
            "προσήλυτος": "sojourner",
            "ἀσάλευτος": "frontlet",
            "ἀποστάσιον": "divorce",
            "θραύω": "crush",
            "ἱλαστήριον": "mercy seat",
            "σκηνή": "tabernacle",
            "κιβωτός": "ark",
            "θυσιαστήριον": "altar",
            "θυσία": "sacrifice",
            "ἐξιλάσκομαι": "atonement",
            "ἐξιλασμός": "atonement",
            "πάσχα": "passover",
            "ἄζυμος": "unleavened",
            "ἅγιος": "holy",
            "ἁγιάζω": "consecrate",
            "ἁγίασμα": "sanctuary",
            "λειτουργία": "ministry",
            "λειτουργέω": "service",
            "ἱερεύς": "priest",
            "ἱερατεία": "priesthood",
            "ἀρχιερεύς": "high priest",
            "καθαρός": "clean",
            "ἀκάθαρτος": "unclean",
            "ἀποπομπαῖος": "scapegoat",
            "πρόθεσις": "presence",
            "λυχνία": "lampstand",
            "θυμίαμα": "incense",
            "καταπέτασμα": "veil",
            "ἐπωμίς": "ephod",
            "λογεῖον": "breastpiece",
            "χρίω": "anoint",
            "χρῖσμα": "anointing",
            "βδέλυγμα": "abomination",
            "σάββατον": "sabbath",
            "ἄφεσις": "jubilee",
            "εἰμί": "3:14",
            "ἁφή": "skin",
            "κρέας": "flesh",
            "κανοῦν": "basket",
        }
        for lemma, substr in expected_substrs.items():
            self.assertIn(lemma, by_lemma, f"Missing curated lemma {lemma}")
            self.assertIn(
                substr,
                by_lemma[lemma]["primary"].lower(),
                f"Expected {substr!r} in primary gloss for {lemma}: {by_lemma[lemma]['primary']!r}",
            )

        surface_guards = {
            "αὐτούς": "αὐτός",
            "αὐτοὺς": "αὐτός",
            "κρεῶν": "κρέας",
            "βοὸς": "βοῦς",
            "βοᾷ": "βοάω",
            "κανᾶ": "κανοῦν",
            "λινῆν": "λινοῦς",
            "ἐπαύλεσιν": "ἔπαυλις",
            "βλαστούς": "βλαστός",
            "νέα": "νέος",
            "εἷς": "εἷς",
            "εἰς": "εἰς",
            "Ἐσεβὼν": "Ἐσεβών",
            "Ἀρνῶν": "Ἀρνών",
            "δορκάδα": "δορκάς",
            "χαλκοῦν": "χαλκοῦς",
            "θραύσει": "θραύω",
            "ὤσῃ": "ὠθέω",
            "ἁλῷ": "ἁλίσκομαι",
            "Ναυῆ": "Ναυή",
        }
        for osis, *_ in BOOKS:
            pack = json.loads(gzip.decompress((ASSETS_DATA / f"books/{osis}.json.gz").read_bytes()).decode("utf-8"))
            for verse in pack["verses"]:
                for w in verse["words"]:
                    if w["grc"] in surface_guards:
                        self.assertEqual(
                            w["lemma"],
                            surface_guards[w["grc"]],
                            f"Mis-lemmatized {w['grc']} in {verse['id']}: got {w['lemma']}",
                        )

    def test_zero_soft_hyphens_in_assets_and_vendor(self):
        raw_cat = (ASSETS_DATA / "catalog.json").read_text(encoding="utf-8")
        self.assertNotIn("\u00ad", raw_cat, "Soft hyphen U+00AD found in catalog.json")
        for rel in [f"books/{osis}.json.gz" for osis, *_ in BOOKS] + ["glosses.json.gz"]:
            raw = gzip.decompress((ASSETS_DATA / rel).read_bytes()).decode("utf-8")
            self.assertNotIn("\u00ad", raw, f"Soft hyphen U+00AD found in {rel}")
        for vendor_json in sorted((REPO / "vendor").rglob("*.json")):
            raw = vendor_json.read_text(encoding="utf-8")
            self.assertNotIn("\u00ad", raw, f"Soft hyphen U+00AD found in {vendor_json.relative_to(REPO)}")

    def test_polytonic_greek_nfc_preserved(self):
        for osis, *_ in BOOKS:
            pack = json.loads(gzip.decompress((ASSETS_DATA / f"books/{osis}.json.gz").read_bytes()).decode("utf-8"))
            has_polytonic = any(
                0x1F00 <= ord(ch) <= 0x1FFF
                for v in pack["verses"]
                for ch in v["greek"]
            )
            self.assertTrue(has_polytonic, f"Expected polytonic Greek codepoints in {osis}")

    def test_zero_marble_sa_nc_catss_and_agent_leaks_in_assets_and_vendor(self):
        json_payloads = [
            ("catalog.json", json.loads((ASSETS_DATA / "catalog.json").read_text(encoding="utf-8"))),
            ("glosses.json.gz", json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))),
        ]
        for osis, *_ in BOOKS:
            json_payloads.append(
                (
                    f"{osis}.json.gz",
                    json.loads(gzip.decompress((ASSETS_DATA / f"books/{osis}.json.gz").read_bytes()).decode("utf-8")),
                )
            )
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

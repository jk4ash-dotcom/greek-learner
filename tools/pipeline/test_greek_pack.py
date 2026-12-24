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
CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
TRAILING_HYPHEN_RE = re.compile(r"\w-\s*$")
NON_VERB_EIN_LEMMAS = frozenset({"ἵν", "εἰς", "τρεῖς"})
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


def strip_diacritics(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)).lower()


def load_book_verses(osis: str) -> dict[str, dict]:
    pack = json.loads(gzip.decompress((ASSETS_DATA / f"books/{osis}.json.gz").read_bytes()).decode("utf-8"))
    return {v["id"]: v for v in pack["verses"]}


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
                    self.assertEqual(
                        tok["pos"],
                        g["pos"],
                        f"Token POS {tok['pos']!r} != gloss POS {g['pos']!r} for {tok['grc']} ({gid}) in {verse['id']}",
                    )
                    self.assertTrue(g["primary"].strip())
                    self.assertTrue(g["definition"].strip())
                    self.assertTrue(g["source"].strip())
                    self.assertNotEqual(g["source"], "stub")

            self.assertEqual(book_tokens, exp_tok)

        self.assertEqual(total_tokens, 124640)
        self.assertEqual(len(glosses), catalog["totals"]["glosses"])
        self.assertEqual(set(glosses.keys()), used_gloss_ids, "Unused glosses found in shipped glosses.json.gz")

    def test_no_duplicate_lemmas_and_curated_gloss_guards(self):
        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))
        by_lemma_pos: dict[tuple[str, str], str] = {}
        by_lemma: dict[str, dict] = {}
        for gid, g in glosses.items():
            key = (g["lemma"], g["pos"])
            self.assertNotIn(key, by_lemma_pos, f"Duplicate (lemma, pos) {key}: {by_lemma_pos.get(key)} and {gid}")
            by_lemma_pos[key] = gid
            self.assertNotIn(g["lemma"], by_lemma, f"Duplicate lemma {g['lemma']!r}: {gid}")
            by_lemma[g["lemma"]] = g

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
            "ἄρσην": "male",
            "ταώς": "peacock",
        }
        for lemma, substr in expected_substrs.items():
            self.assertIn(lemma, by_lemma, f"Missing curated lemma {lemma}")
            self.assertIn(
                substr,
                by_lemma[lemma]["primary"].lower(),
                f"Expected {substr!r} in primary gloss for {lemma}: {by_lemma[lemma]['primary']!r}",
            )
        self.assertIn("skin", by_lemma["λέπρα"]["primary"].lower())
        self.assertIn("mildew", by_lemma["λέπρα"]["primary"].lower())

    def test_contextual_verse_token_pins_and_pos_hygiene(self):
        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))
        books = {osis: load_book_verses(osis) for osis, *_ in BOOKS}

        verse_token_pins = [
            ("Gen", "Gen.1.27", 11, "ἄρσεν", "ἄρσην", "adjective", "male"),
            ("Gen", "Gen.3.15", 25, "τηρήσει", "τηρέω", "verb", "watch"),
            ("Gen", "Gen.3.15", 29, "τηρήσεις", "τηρέω", "verb", "watch"),
            ("Gen", "Gen.4.4", 17, "ἐπεῖδεν", "ἐφοράω", "verb", "inspect"),
            ("Gen", "Gen.4.15", 14, "παραλύσει", "παραλύω", "verb", "paralyze"),
            ("Gen", "Gen.16.12", 22, "κατοικήσει", "κατοικέω", "verb", "dwell"),
            ("Gen", "Gen.17.9", 11, "διατηρήσεις", "διατηρέω", "verb", "keep"),
            ("Gen", "Gen.17.10", 5, "διατηρήσεις", "διατηρέω", "verb", "keep"),
            ("Gen", "Gen.18.19", 3, "συντάξει", "συντάσσω", "verb", "direct"),
            ("Gen", "Gen.31.50", 1, "ταπεινώσεις", "ταπεινόω", "verb", "humble"),
            ("Gen", "Gen.41.30", 17, "ἀναλώσει", "ἀναλίσκω", "verb", "consume"),
            ("Gen", "Gen.43.2", 4, "καταφαγεῖν", "κατεσθίω", "verb", "devour"),
            ("Gen", "Gen.45.10", 1, "κατοικήσεις", "κατοικέω", "verb", "dwell"),
            ("Gen", "Gen.49.13", 2, "κατοικήσει", "κατοικέω", "verb", "dwell"),
            ("Exo", "Exo.7.4", 27, "ἐκδικήσει", "ἐκδίκησις", "noun", "vengeance"),
            ("Num", "Num.10.35", 3, "καταπαύσει", "κατάπαυσις", "noun", "rest"),
            ("Deut", "Deut.12.10", 17, "καταπαύσει", "καταπαύω", "verb", "keep"),
            ("Deut", "Deut.23.17", 11, "θλίψεις", "θλίβω", "verb", "press"),
            ("Deut", "Deut.28.52", 29, "θλίψει", "θλίβω", "verb", "press"),
            ("Deut", "Deut.28.53", 23, "θλίψει", "θλῖψις", "noun", "pressure"),
            ("Deut", "Deut.28.53", 26, "θλίψει", "θλίβω", "verb", "press"),
            ("Deut", "Deut.28.57", 32, "θλίψει", "θλῖψις", "noun", "pressure"),
            ("Deut", "Deut.28.57", 35, "θλίψει", "θλίβω", "verb", "press"),
            ("Deut", "Deut.31.17", 28, "θλίψεις", "θλῖψις", "noun", "pressure"),
            ("Deut", "Deut.32.43", 30, "ἐκδικήσει", "ἐκδικέω", "verb", "avenge"),
        ]
        for osis, vid, idx, exp_grc, exp_lemma, exp_pos, exp_prim_sub in verse_token_pins:
            word = books[osis][vid]["words"][idx]
            self.assertEqual(word["grc"], exp_grc, f"Unexpected token at {vid}:{idx}: {word}")
            self.assertEqual(word["lemma"], exp_lemma, f"Wrong lemma at {vid}:{idx}: {word}")
            self.assertEqual(word["pos"], exp_pos, f"Wrong POS at {vid}:{idx}: {word}")
            self.assertIn(exp_prim_sub, glosses[word["glossId"]]["primary"].lower())

        by_lemma = {g["lemma"]: g for g in glosses.values()}
        self.assertEqual(by_lemma["ἕνεκεν"]["pos"], "preposition")
        self.assertEqual(by_lemma["ἐντεῦθεν"]["pos"], "adverb")
        self.assertNotEqual(by_lemma["ὡς"]["pos"], "preposition")
        self.assertEqual(by_lemma["ὡς"]["pos"], "adverb")
        for num_lemma in (
            "ογδοηκονταέξ",
            "ἐννενήκοντα",
            "τρεῖς",
            "τέσσαρες",
            "τεσσεράκοντα",
            "διακόσιοι",
            "χίλιοι",
        ):
            self.assertEqual(by_lemma[num_lemma]["pos"], "numeral", f"Expected numeral POS for {num_lemma}")

        for gid, g in glosses.items():
            self.assertIsNone(
                TRAILING_HYPHEN_RE.search(g["primary"]),
                f"Trailing-hyphen root stub in primary for {gid}: {g['primary']!r}",
            )
            for s in g["senses"]:
                self.assertIsNone(
                    TRAILING_HYPHEN_RE.search(s),
                    f"Trailing-hyphen root stub in sense for {gid}: {s!r}",
                )
            if g["primary"].strip().lower().startswith("to "):
                self.assertEqual(g["pos"], "verb", f"Verb gloss {gid} ({g['lemma']}) tagged {g['pos']!r}")

        for osis, verses in books.items():
            for vid, verse in verses.items():
                for w in verse["words"]:
                    sp = strip_diacritics(w["grc"])
                    if sp.endswith(("ειν", "σθαι")) and w["pos"] != "proper noun" and w["lemma"] not in NON_VERB_EIN_LEMMAS:
                        self.assertEqual(w["pos"], "verb", f"Infinitive-like token {w['grc']} in {vid} tagged {w['pos']!r}")

    def test_zero_cyrillic_and_zero_soft_hyphens_in_assets_and_vendor(self):
        raw_cat = (ASSETS_DATA / "catalog.json").read_text(encoding="utf-8")
        self.assertNotIn("\u00ad", raw_cat, "Soft hyphen U+00AD found in catalog.json")
        self.assertIsNone(CYRILLIC_RE.search(raw_cat), "Cyrillic character found in catalog.json")
        for rel in [f"books/{osis}.json.gz" for osis, *_ in BOOKS] + ["glosses.json.gz"]:
            raw = gzip.decompress((ASSETS_DATA / rel).read_bytes()).decode("utf-8")
            self.assertNotIn("\u00ad", raw, f"Soft hyphen U+00AD found in {rel}")
            self.assertIsNone(CYRILLIC_RE.search(raw), f"Cyrillic character found in {rel}")
        for vendor_json in sorted((REPO / "vendor").rglob("*.json")):
            raw = vendor_json.read_text(encoding="utf-8")
            self.assertNotIn("\u00ad", raw, f"Soft hyphen U+00AD found in {vendor_json.relative_to(REPO)}")
            self.assertIsNone(CYRILLIC_RE.search(raw), f"Cyrillic character found in {vendor_json.relative_to(REPO)}")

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

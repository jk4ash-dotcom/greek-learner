import gzip
import hashlib
import json
import re
import shutil
import tempfile
import unicodedata
import unittest
from pathlib import Path

from build_greek_pack import (
    ALLOWED_POS,
    BOOKS,
    NT_BOOKS,
    GREEK_TOKEN_RE,
    HTML_TAG_RE,
    INVISIBLE_FORMAT_RE,
    SOURCE_LOWERCASE_PROPER_OVERRIDES,
    build_pack,
    is_capitalized,
)

REPO = Path(__file__).resolve().parents[2]
ASSETS_DATA = REPO / "app/src/main/assets/data"
VERSE_MAP = REPO / "vendor/verse_map_mt_lxx_vulgate.json"
README_PATH = REPO / "README.md"
FORBIDDEN_KEYS = {"@ln", "@domain", "ln", "domain", "marble_domain", "semantic_domain"}
FORBIDDEN_PROVENANCE = re.compile(
    r"\b(?:CC-BY-SA|CC BY-SA|CC-BY-NC|CC BY-NC|CATSS|CCAT|MorphGNT|lxx-morph|lxx-swete)\b",
    re.IGNORECASE,
)
FORBIDDEN_AGENT_LEAKS = re.compile(
    r"\b(?:grammateus|scriba|sofer|mahomes|andy|flagged|review pass|(?<!held in )check by|TODO|TBD)\b",
    re.IGNORECASE,
)
CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
TRAILING_HYPHEN_RE = re.compile(r"\w-\s*$")
README_GLOSSES_RE = re.compile(r"([0-9,]+)\s+glosses")
NON_VERB_EIN_LEMMAS = frozenset({"ἵν", "εἰς", "τρεῖς", "ἱερεύς", "κλείς"})
VERB_ENDING_PROPER_GUARD_SUFFIXES = (
    "ειτωσαν",
    "ατωσαν",
    "ετωσαν",
    "τωσαν",
    "ωμεν",
    "ομεν",
    "ομεθα",
    "αμεθα",
    "σατε",
    "ησθε",
    "εσθε",
    "ασθε",
    "οντο",
    "αντο",
    "ομαι",
    "εται",
    "ονται",
    "θησαν",
    "ησεν",
    "ασεν",
    "ισεν",
    "ωσεν",
    "υσεν",
    "ησαν",
    "ισαν",
    "ωσαν",
    "υσαν",
    "θητι",
    "ατω",
    "ετω",
    "ετε",
    "ητε",
    "ατε",
    "ωσι",
    "ωσιν",
    "σον",
)
ALLOWED_PROPER_VERB_ENDING_LEMMAS = frozenset({"Ἰασόν", "Μαρισά", "Σοσομαΐ", "Ἡμισουσεωσίν", "Σουσά", "Ἁλικαρνασσός"})
ALLOWED_MID_VERSE_CAP_NON_PROPER = frozenset(
    {
        ("νομάς", "adjective"),
        ("Αἰγύπτιος", "adjective"),
        ("Βορρᾶς", "noun"),
        ("Ναζίρ", "noun"),
        ("βαδίζω", "verb"),
        ("βοάω", "verb"),
        ("βαμά", "noun"),
        ("βουνός", "noun"),
        ("γράμμα", "noun"),
        ("δεσπότης", "noun"),
        ("εἰμί", "verb"),
        ("εὐρυχωρία", "noun"),
        ("ζωή", "noun"),
        ("θεός", "noun"),
        ("καί", "conjunction"),
        ("καλέω", "verb"),
        ("κατά", "preposition"),
        ("καταβαίνω", "verb"),
        ("καταγράφω", "verb"),
        ("κατοικέω", "verb"),
        ("κλαυθμών", "noun"),
        ("κύριος", "noun"),
        ("λέγω", "verb"),
        ("λίψ", "noun"),
        ("λοιδόρησις", "noun"),
        ("λύω", "verb"),
        ("μαλακίζομαι", "verb"),
        ("μάν", "noun"),
        ("μετά", "preposition"),
        ("μνῆμα", "noun"),
        ("Συριακός", "adjective"),
        ("Ἀράβισσα", "noun"),
        ("ἑωσφόρος", "noun"),
        ("ἕσπερος", "noun"),
        ("νέος", "adjective"),
        ("νότος", "noun"),
        ("ποιμαίνω", "verb"),
        ("χριστός", "adjective"),
        ("οἶδα", "verb"),
        ("οὐ", "particle"),
        ("οὗτος", "pronoun"),
        ("πάσχα", "noun"),
        ("πένθος", "noun"),
        ("παρεμβολή", "noun"),
        ("ἀετός", "noun"),
        ("ζάω", "verb"),
        ("καταισχύνω", "verb"),
        ("ἐμπίμπλημι", "verb"),
        ("λέων", "noun"),
        ("γῆ", "noun"),
        ("οἶκος", "noun"),
        ("συνάγω", "verb"),
        ("μανή", "noun"),
        ("θεκέλ", "noun"),
        ("ἕως", "preposition"),
        ("δράκων", "noun"),
        ("πειρασμός", "noun"),
        ("περιαιρέω", "verb"),
        ("πηγή", "noun"),
        ("πικρία", "noun"),
        ("ποιέω", "verb"),
        ("ποτίζω", "verb"),
        ("σάρδιος", "noun"),
        ("σαβέκ", "noun"),
        ("σκηνή", "noun"),
        ("σύγχυσις", "noun"),
        ("τίς", "pronoun"),
        ("φάραγξ", "noun"),
        ("φέρω", "verb"),
        ("φεύγω", "verb"),
        ("φρέαρ", "noun"),
        ("φυλάσσω", "verb"),
        ("φωνή", "noun"),
        ("χείρ", "noun"),
        ("ἀγαθός", "adjective"),
        ("ἀδικία", "noun"),
        ("ἀνάθεμα", "noun"),
        ("ἀντιλογία", "noun"),
        ("ἀπέρχομαι", "verb"),
        ("ἀποστέλλω", "verb"),
        ("ἁγίασμα", "noun"),
        ("Δαμασκηνός", "adjective"),
        ("Ἰουδαΐζω", "verb"),
        ("ἀπό", "preposition"),
        ("βασιλεύς", "noun"),
        ("δίκαιος", "adjective"),
        ("ἐξάρχω", "verb"),
        ("ἔρχομαι", "verb"),
        ("εὐλογητός", "adjective"),
        ("ὅπως", "conjunction"),
        ("παντοκράτωρ", "noun"),
        ("φρουραί", "noun"),
        ("ἄγγελος", "noun"),
        ("ἄχει", "noun"),
        ("ἐγγίζω", "verb"),
        ("ἐλωΐ", "noun"),
        ("ἐμπυρισμός", "noun"),
        ("ἐπάνω", "preposition"),
        ("ἐπιλέγω", "verb"),
        ("ἐχθρία", "noun"),
        ("Ἑβραΐς", "adjective"),
        ("ἰδού", "interjection"),
        ("Ἰσραηλῖτις", "noun"),
        ("ὁ", "article"),
        ("ὁράω", "verb"),
        ("ὅρκος", "noun"),
        ("ὅτι", "conjunction"),
        ("βουλή", "noun"),
        ("ἥλιος", "noun"),
        ("κονιορτός", "noun"),
        ("σῴζω", "verb"),
        ("υἱός", "noun"),
        ("ὅδε", "pronoun"),
        ("ὅριον", "noun"),
        ("διακοπή", "noun"),
        ("εὐλογία", "noun"),
        ("ἐάν", "conjunction"),
        ("ἐκλέγομαι", "verb"),
        ("ἰσχύς", "noun"),
        ("ἱκανόω", "verb"),
        ("καθίζω", "verb"),
        ("κατόρθωσις", "noun"),
        ("κοιλάς", "noun"),
        ("λαμβάνω", "verb"),
        ("μή", "particle"),
        ("οὐχί", "particle"),
        ("οὕτως", "adverb"),
        ("προστίθημι", "verb"),
        ("στενός", "adjective"),
        ("χάρις", "noun"),
        ("μηδέ", "particle"),
        ("ἵνα", "conjunction"),
        ("ἐκκλησιαστής", "noun"),
        ("πίστις", "noun"),
        ("πατήρ", "noun"),
        ("εὐεργέτης", "noun"),
        ("ἅγιος", "adjective"),
        ("ψυχή", "noun"),
        ("παραβολή", "noun"),
        ("στόμα", "noun"),
        ("σοφία", "noun"),
        ("τέκνον", "noun"),
        ("ὑγίεια", "noun"),
        ("δοῦλος", "noun"),
        ("ἡγέομαι", "verb"),
        ("ὕμνος", "noun"),
        ('Αἰλαμίτης', 'noun'),
        ('Λακωνικός', 'noun'),
        ('Ἑλληνικός', 'adjective'),
        ('πόλις', 'noun'),
        ('σωτήριος', 'adjective'),
        ('γλύμμα', 'noun'),
        ('καταλείπω', 'verb'),
        ('ἔρημος', 'adjective'),
        ('λαός', 'noun'),
        ('ἐπιζητέω', 'verb'),
        ('διάπτωσις', 'noun'),
        ('πολυάνδριον', 'noun'),
        ('μέτοικος', 'noun'),
        ('οὐαί', 'interjection'),
        ('σπείρω', 'verb'),
        ('αιλάμ', 'noun'),
        ('αὐλή', 'noun'),
        ('αὐτός', 'pronoun'),
        ('βασίλισσα', 'noun'),
        ('γίνομαι', 'verb'),
        ('δύναμις', 'noun'),
        ('λαλέω', 'verb'),
        ('λόγος', 'noun'),
        ('μαλακία', 'noun'),
        ('παρά', 'preposition'),
        ('πατάσσω', 'verb'),
        ('περί', 'preposition'),
        ('προφήτης', 'noun'),
        ('προφητεύω', 'verb'),
        ('πρός', 'preposition'),
        ('τέταρτος', 'adjective'),
        ('τετράπους', 'adjective'),
        ('ἀβροχία', 'noun'),
        ('ἀλλόφυλος', 'adjective'),
        ('ἀνίστημι', 'verb'),
        ('ἀρχή', 'noun'),
        ('ἄμμος', 'noun'),
        ('ἐκ', 'preposition'),
        ('ἐν', 'preposition'),
        ('ἐνιαυτός', 'noun'),
        ('ἐντέλλομαι', 'verb'),
        ('ἐπί', 'preposition'),
        ('ἔθνος', 'noun'),
        ('ἱερεύς', 'noun'),
        ('ὅραμα', 'noun'),
        ('ὅρασις', 'noun'),
        ('ὅς', 'pronoun'),
        ('ῥῆμα', 'noun'),
        ('ταχέως', 'adverb'),
        ('μέγας', 'adjective'),
        ('εὐλογέω', 'verb'),
        ('πῶς', 'particle'),
        ('κοπιάω', 'verb'),
        ('ἡνίκα', 'conjunction'),
        ('ῥύομαι', 'verb'),
        ('θέλημα', 'noun'),
        ('οἰκουμένη', 'noun'),
        ('θρόνος', 'noun'),
        ('βωμός', 'noun'),
        ('ἀκούω', 'verb'),
        ('ὅτε', 'conjunction'),
        ('γράφω', 'verb'),
        ('ᾠδή', 'noun'),
        ('ἐγώ', 'pronoun'),
        ('κατακάρπως', 'adverb'),
        ('ἐπιτιμάω', 'verb'),
        ('ἀνατολή', 'noun'),
        ('κρίμα', 'noun'),
        ('κάλλος', 'noun'),
        ('σχοίνισμα', 'noun'),
        ('Κυπριάρχης', 'noun'),
        ('Μαρδοχαϊκός', 'adjective'),
        ('Περσικός', 'adjective'),
        ('δυνάστης', 'noun'),
        ('καθαρισμός', 'noun'),
        ('νομάς', 'noun'),
        ('πεντηκοστή', 'noun'),
        ('ἐπιφανής', 'adjective'),
        ('Ἑλληνισμός', 'noun'),
        ('ἰδού', 'interjection'),
        ('αἴρω', 'verb'),
        ('αἷμα', 'noun'),
        ('βλέπω', 'verb'),
        ('βλασφημέω', 'verb'),
        ('βροντή', 'noun'),
        ('δέω', 'verb'),
        ('διανοίγω', 'verb'),
        ('διδάσκαλος', 'noun'),
        ('δῶρον', 'noun'),
        ('εἰ', 'conjunction'),
        ('ζηλωτής', 'noun'),
        ('θεάομαι', 'verb'),
        ('θνῄσκω', 'verb'),
        ('καύσων', 'noun'),
        ('κεραμεύς', 'noun'),
        ('κρανίον', 'noun'),
        ('λιθόστρωτος', 'adjective'),
        ('μακάριος', 'adjective'),
        ('μισέω', 'verb'),
        ('οὐδέ', 'conjunction'),
        ('οὐδέποτε', 'adjective'),
        ('οὐδείς', 'adjective'),
        ('οὐκέτι', 'particle'),
        ('πληρόω', 'verb'),
        ('πρίν', 'preposition'),
        ('προάγω', 'verb'),
        ('πρῶτος', 'adjective'),
        ('πόθεν', 'adverb'),
        ('πᾶς', 'adjective'),
        ('σήμερον', 'adverb'),
        ('σύ', 'pronoun'),
        ('τιμάω', 'verb'),
        ('τόπος', 'noun'),
        ('φάντασμα', 'noun'),
        ('ἀγαπάω', 'verb'),
        ('ἀγρός', 'noun'),
        ('ἀνήρ', 'noun'),
        ('ἀνασείω', 'verb'),
        ('ἄλλος', 'adjective'),
        ('ἄξιος', 'adjective'),
        ('ἄρτος', 'noun'),
        ('ἐγείρω', 'verb'),
        ('ἐλαία', 'noun'),
        ('ἐλαιών', 'noun'),
        ('ἐλεύθερος', 'adjective'),
        ('ἐντρέπω', 'verb'),
        ('ἐπισκέπτομαι', 'verb'),
        ('ἐχθές', 'noun'),
        ('ἔτι', 'adverb'),
        ('ἕξ', 'numeral'),
        ('Ἑλληνιστί', 'adverb'),
        ('ἡλικία', 'noun'),
        ('ἴδε', 'interjection'),
        ('ὄμβρος', 'noun'),
        ('ὄρος', 'noun'),
        ('ὅπου', 'conjunction'),
        ('ὑπάγω', 'verb'),
        ('ὕψιστος', 'adjective'),
        ('Ῥωμαϊστί', 'adverb'),
    }
)
ALLOWED_MID_VERSE_CAP_NON_PROPER_TOKENS = frozenset(
    {
        "Acts.1.19:19",
        "Acts.2.13:5",
        "Acts.3.2:21",
        "Acts.3.10:13",
        "Acts.3.10:14",
        "Acts.5.12:20",
        "Acts.7.36:12",
        "Acts.7.36:13",
        "Acts.9.11:12",
        "Acts.11.3:2",
        "Acts.13.34:14",
        "Acts.14.11:11",
        "Acts.16.11:11",
        "Acts.23.5:13",
        "Acts.25.8:4",
        "Acts.27.8:9",
        "Acts.27.8:10",
        "Acts.28.15:15",
        "Acts.28.25:12",
        "Rom.8.36:3",
        "Rom.9.17:7",
        "1Cor.14.16:13",
        "1Cor.14.25:17",
        "1Cor.15.32:14",
        "2Cor.1.17:19",
        "2Cor.1.18:13",
        "2Cor.1.19:21",
        "2Cor.1.19:25",
        "2Cor.1.20:7",
        "2Cor.1.20:13",
        "2Cor.6.16:18",
        "Gal.2.14:23",
        "Gal.3.8:16",
        "Gal.3.10:12",
        "Eph.4.9:2",
        "Heb.7.11:6",
        "Heb.8.13:3",
        "Heb.10.8:3",
        "Heb.11.29:3",
        "Heb.11.29:4",
        "Jas.5.12:21",
        "1John.2.4:3",
        "Rev.3.14:11",
        "Rev.3.17:3",
        "Rev.6.8:14",
        "Rev.8.11:7",
        "Rev.12.9:12",
        "Rev.18.7:18",
        "Rev.19.4:22",
        "Rev.20.2:10",
    }
)
EXPECTED_BOOKS = [
    ("Gen", "gen.json", 50, 1532, 32789),
    ("Exo", "exo.json", 40, 1164, 24823),
    ("Lev", "lev.json", 27, 859, 19134),
    ("Num", "num.json", 36, 1288, 25052),
    ("Deut", "deut.json", 34, 958, 22842),
    ("Josh", "josh.json", 24, 643, 14848),
    ("Judg", "judg.json", 21, 618, 15601),
    ("Ruth", "ruth.json", 4, 85, 2084),
    ("1Sam", "1sam.json", 31, 771, 20093),
    ("2Sam", "2sam.json", 24, 693, 17958),
    ("1Kgs", "1kgs.json", 22, 754, 20801),
    ("2Kgs", "2kgs.json", 25, 719, 18766),
    ("1Chr", "1chr.json", 29, 931, 16336),
    ("2Chr", "2chr.json", 36, 820, 21461),
    ("Ezra", "ezra.json", 10, 280, 5558),
    ("Neh", "neh.json", 13, 389, 7679),
    ("Tob", "tob.json", 14, 245, 5470),
    ("Jdt", "jdt.json", 16, 339, 9158),
    ("Esth", "esth.json", 10, 164, 5807),
    ("Job", "job.json", 42, 1068, 13538),
    ("Ps", "ps.json", 150, 2527, 34654),
    ("Prov", "prov.json", 30, 875, 11098),
    ("Eccl", "eccl.json", 12, 222, 4531),
    ("Song", "song.json", 8, 117, 2013),
    ("Wis", "wis.json", 19, 436, 6926),
    ("Sir", "sir.json", 51, 1358, 18624),
    ("Isa", "isa.json", 66, 1289, 27064),
    ("Jer", "jer.json", 52, 1296, 28840),
    ("Lam", "lam.json", 5, 153, 2497),
    ("Bar", "bar.json", 6, 213, 3895),
    ("Ezek", "ezek.json", 48, 1265, 29334),
    ("Dan", "dan.json", 14, 526, 12333),
    ("Hos", "hos.json", 14, 197, 3922),
    ("Joel", "joel.json", 4, 73, 1578),
    ("Amos", "amos.json", 9, 146, 3195),
    ("Obad", "obad.json", 1, 21, 460),
    ("Jonah", "jonah.json", 4, 48, 1083),
    ("Mic", "mic.json", 7, 105, 2339),
    ("Nah", "nah.json", 3, 47, 931),
    ("Hab", "hab.json", 3, 56, 1087),
    ("Zeph", "zeph.json", 3, 53, 1225),
    ("Hag", "hag.json", 2, 38, 947),
    ("Zech", "zech.json", 14, 211, 4942),
    ("Mal", "mal.json", 3, 55, 1409),
    ("1Macc", "1macc.json", 16, 924, 18393),
    ("2Macc", "2macc.json", 15, 555, 11979),
    ("Matt", "matt.json", 28, 1068, 18329),
    ("Mark", "mark.json", 16, 673, 11286),
    ("Luke", "luke.json", 24, 1149, 19446),
    ("John", "john.json", 21, 878, 15625),
    ("Acts", "acts.json", 28, 1002, 18412),
    ("Rom", "rom.json", 16, 430, 7055),
    ("1Cor", "1cor.json", 16, 437, 6812),
    ("2Cor", "2cor.json", 13, 256, 4473),
    ("Gal", "gal.json", 6, 149, 2226),
    ("Eph", "eph.json", 6, 155, 2416),
    ("Phil", "phil.json", 4, 104, 1626),
    ("Col", "col.json", 4, 95, 1580),
    ("1Thess", "1thess.json", 5, 89, 1473),
    ("2Thess", "2thess.json", 3, 47, 820),
    ("1Tim", "1tim.json", 6, 113, 1591),
    ("2Tim", "2tim.json", 4, 83, 1235),
    ("Titus", "titus.json", 3, 46, 659),
    ("Phlm", "phlm.json", 1, 25, 334),
    ("Heb", "heb.json", 13, 303, 4935),
    ("Jas", "jas.json", 5, 108, 1739),
    ("1Pet", "1pet.json", 5, 105, 1678),
    ("2Pet", "2pet.json", 3, 61, 1098),
    ("1John", "1john.json", 5, 105, 2137),
    ("2John", "2john.json", 1, 13, 245),
    ("3John", "3john.json", 1, 15, 219),
    ("Jude", "jude.json", 1, 25, 459),
    ("Rev", "rev.json", 22, 405, 9833),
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
        self.assertEqual(catalog["version"], "0.1.18-poc")
        self.assertEqual(catalog["totals"]["books"], 73)
        self.assertEqual(catalog["totals"]["verses"], 35065)
        self.assertEqual(catalog["totals"]["tokens"], 692838)
        self.assertEqual(catalog["totals"]["glossStubs"], 0)

        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))
        used_gloss_ids = set()
        total_tokens = 0

        for idx_book, (osis, filename, exp_ch, exp_vs, exp_tok) in enumerate(EXPECTED_BOOKS):
            self.assertEqual(catalog["books"][idx_book]["osis"], osis)
            self.assertEqual(catalog["books"][idx_book]["chapters"], exp_ch)
            self.assertEqual(catalog["books"][idx_book]["verses"], exp_vs)

            pack = json.loads(gzip.decompress((ASSETS_DATA / f"books/{osis}.json.gz").read_bytes()).decode("utf-8"))
            grc_dir = "vendor/sblgnt_macula" if osis in NT_BOOKS else "vendor/grcbrent"
            en_dir = "vendor/drbo" if osis in NT_BOOKS else "vendor/englxxup"
            grc_src = json.loads((REPO / grc_dir / filename).read_text(encoding="utf-8"))
            en_src = json.loads((REPO / en_dir / filename).read_text(encoding="utf-8"))

            self.assertEqual(len(pack["verses"]), exp_vs)
            self.assertEqual(len(pack["chapters"]), exp_ch)
            if osis == "Prov":
                self.assertEqual([c["chapter"] for c in pack["chapters"]], list(range(1, 30)) + [31])
            else:
                self.assertEqual([c["chapter"] for c in pack["chapters"]], list(range(1, exp_ch + 1)))
            if osis == "Sir":
                self.assertIn("ΠΟΛΛΩΝ", pack["verses"][0]["greek"])
                self.assertIn("ΠΑΣΑ σοφία", pack["verses"][0]["greek"])
            if osis == "Bar":
                self.assertEqual(exp_ch, 6)
                bar6_1 = [v for v in pack["verses"] if v["id"] == "Bar.6.1"]
                self.assertEqual(len(bar6_1), 1, "Baruch must include ch. 6 (Letter of Jeremiah) per Catholic canon")
                self.assertIn("ἐπιστολῆς", bar6_1[0]["greek"])
            if osis == "Dan":
                self.assertEqual(exp_ch, 14)
                dan3_25 = [v for v in pack["verses"] if v["id"] == "Dan.3.25"]
                dan3_52 = [v for v in pack["verses"] if v["id"] == "Dan.3.52"]
                dan3_72 = [v for v in pack["verses"] if v["id"] == "Dan.3.72"]
                dan13_1 = [v for v in pack["verses"] if v["id"] == "Dan.13.1"]
                dan14_1 = [v for v in pack["verses"] if v["id"] == "Dan.14.1"]
                self.assertEqual(len(dan3_25), 1, "Daniel ch. 3 must include Prayer of Azariah")
                self.assertIn("Ἀζαρίας", dan3_25[0]["greek"])
                self.assertEqual(len(dan3_52), 1, "Daniel ch. 3 must include Song of the Three")
                self.assertIn("Εὐλογητὸς", dan3_52[0]["greek"])
                self.assertEqual(len(dan3_72), 1, "Daniel 3:72 must include merged 3:72a-b")
                self.assertIn("ψύχος", dan3_72[0]["greek"])
                self.assertIn("πάχναι", dan3_72[0]["greek"])
                self.assertEqual(len(dan13_1), 1, "Daniel must include ch. 13 (Susanna) per Catholic canon")
                self.assertIn("Ἰωακείμ", dan13_1[0]["greek"])
                self.assertEqual(len(dan14_1), 1, "Daniel must include ch. 14 (Bel and the Dragon) per Catholic canon")
                self.assertIn("Ἀστυάγης", dan14_1[0]["greek"])
            if osis == "Ps":
                self.assertEqual(exp_ch, 150)
                self.assertEqual(max(int(r["chapter"]) for r in grc_src), 150)
                self.assertEqual(max(int(r["chapter"]) for r in en_src), 150)
                self.assertFalse(any(v["id"].startswith("Ps.151.") for v in pack["verses"]), "Psalm 151 must be excluded")

            grc_src = sorted(grc_src, key=lambda r: (int(r["chapter"]), int(r["verse"])))
            en_src = sorted(en_src, key=lambda r: (int(r["chapter"]), int(r["verse"])))
            self.assertEqual(len(grc_src), exp_vs)
            self.assertEqual(len(en_src), exp_vs)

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

        self.assertEqual(total_tokens, 692838)
        self.assertEqual(len(glosses), catalog["totals"]["glosses"])
        self.assertEqual(set(glosses.keys()), used_gloss_ids, "Unused glosses found in shipped glosses.json.gz")

        readme_text = README_PATH.read_text(encoding="utf-8")
        m_gl = README_GLOSSES_RE.search(readme_text)
        self.assertIsNotNone(m_gl, "README.md must state shipped gloss count")
        readme_glosses = int(m_gl.group(1).replace(",", ""))
        self.assertEqual(
            readme_glosses,
            len(glosses),
            f"README.md gloss count ({readme_glosses}) != shipped gloss count ({len(glosses)})",
        )

    def test_no_duplicate_lemmas_and_curated_gloss_guards(self):
        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))
        by_lemma_pos: dict[tuple[str, str], str] = {}
        by_lemma: dict[str, dict] = {}
        for gid, g in glosses.items():
            key = (g["lemma"], g["pos"])
            self.assertNotIn(key, by_lemma_pos, f"Duplicate (lemma, pos) {key}: {by_lemma_pos.get(key)} and {gid}")
            by_lemma_pos[key] = gid
            if g["lemma"] in by_lemma:
                self.assertIn(
                    frozenset({gid, by_lemma[g["lemma"]]["id"]}),
                    {frozenset({"tbesg:G3376", "tbesg:G3375"}), frozenset({"tbesg:G8402", "lxx:curated:νομαδεσ"}), frozenset({"dodson:ευοδια", "tbesg:G2136"})},
                    f"Duplicate lemma {g['lemma']!r}: {by_lemma[g['lemma']]['id']} and {gid}",
                )
                self.assertNotEqual(g["pos"], by_lemma[g["lemma"]]["pos"], f"Duplicate lemma {g['lemma']!r} with same POS")
            by_lemma[g["lemma"]] = g
        self.assertEqual(
            {gid: g["pos"] for gid, g in glosses.items() if g["lemma"] == "μήν"},
            {"tbesg:G3376": "noun", "tbesg:G3375": "particle"},
        )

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
            "ἐξομολογέω": "give thanks",
            "ἐφημερία": "course",
            "κήρυγμα": "proclamation",
            "Κῦρος": "cyrus",
            "ἀριήλ": "lion-like",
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
            "σάπφειρος": "sapphire",
            "κέδρος": "cedar",
            "δορκάς": "gazelle",
            "πόντος": "sea",
            "ἀγχιστεύς": "kinsman-redeemer",
            "ἀγχιστεία": "redemption",
            "ἐφώδ": "ephod",
            "Ναζίρ": "nazirite",
            "πόκος": "fleece",
            "αἴνιγμα": "riddle",
            "σιαγών": "jawbone",
            "χριστός": "anointed",
            "χρίω": "anoint",
            "ἀλλόφυλος": "philistine",
            "κιβωτός": "ark",
            "κέρας": "horn",
            "ἐφούδ": "ephod",
            "σφενδόνη": "sling",
            "ὑπερασπιστής": "shield",
            "σαβαώθ": "hosts",
            "οἶκος": "dynasty",
            "θρόνος": "throne",
            "βασιλεία": "kingdom",
            "ἐξουδενόω": "reject",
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
            ("Gen", "Gen.2.13", 6, "Γεῶν", "Γεῶν", "proper noun", "gihon"),
            ("Gen", "Gen.3.15", 25, "τηρήσει", "τηρέω", "verb", "watch"),
            ("Gen", "Gen.3.15", 29, "τηρήσεις", "τηρέω", "verb", "watch"),
            ("Gen", "Gen.4.4", 17, "ἐπεῖδεν", "ἐφοράω", "verb", "inspect"),
            ("Gen", "Gen.4.15", 14, "παραλύσει", "παραλύω", "verb", "paralyze"),
            ("Gen", "Gen.14.7", 10, "Κάδης", "Κάδης", "proper noun", "kadesh"),
            ("Gen", "Gen.16.12", 22, "κατοικήσει", "κατοικέω", "verb", "dwell"),
            ("Gen", "Gen.17.9", 11, "διατηρήσεις", "διατηρέω", "verb", "keep"),
            ("Gen", "Gen.17.10", 5, "διατηρήσεις", "διατηρέω", "verb", "keep"),
            ("Gen", "Gen.18.19", 3, "συντάξει", "συντάσσω", "verb", "direct"),
            ("Gen", "Gen.18.24", 10, "ἀνήσεις", "ἀνίημι", "verb", "leave"),
            ("Gen", "Gen.22.21", 12, "Σύρων", "Σύρος", "proper noun", "syrian"),
            ("Gen", "Gen.24.16", 6, "ὄψει", "ὄψις", "noun", "appearance"),
            ("Gen", "Gen.24.17", 9, "Πότισόν", "ποτίζω", "verb", "water"),
            ("Gen", "Gen.24.57", 3, "Καλέσωμεν", "καλέω", "verb", "call"),
            ("Gen", "Gen.26.7", 36, "ὄψει", "ὄψις", "noun", "appearance"),
            ("Gen", "Gen.29.17", 3, "Λείας", "Λεία", "proper noun", "leah"),
            ("Gen", "Gen.29.17", 14, "ὄψει", "ὄψις", "noun", "appearance"),
            ("Gen", "Gen.29.29", 6, "Βαλλὰν", "Βαλλά", "proper noun", "bilhah"),
            ("Gen", "Gen.30.4", 3, "Βαλλὰν", "Βαλλά", "proper noun", "bilhah"),
            ("Gen", "Gen.31.50", 1, "ταπεινώσεις", "ταπεινόω", "verb", "humble"),
            ("Gen", "Gen.35.22", 14, "Βαλλὰς", "Βαλλά", "proper noun", "bilhah"),
            ("Gen", "Gen.35.25", 2, "Βαλλᾶς", "Βαλλά", "proper noun", "bilhah"),
            ("Gen", "Gen.36.2", 21, "Ἀνὰ", "Ἀνά", "proper noun", "anah"),
            ("Gen", "Gen.36.10", 9, "Ἀδὰς", "Ἀδά", "proper noun", "adah"),
            ("Gen", "Gen.36.28", 4, "Ὧς", "Ὧς", "proper noun", "uz"),
            ("Gen", "Gen.37.2", 22, "Βαλλᾶς", "Βαλλά", "proper noun", "bilhah"),
            ("Gen", "Gen.38.29", 0, "Ὡς", "ὡς", "adverb", "as"),
            ("Gen", "Gen.39.6", 31, "ὄψει", "ὄψις", "noun", "appearance"),
            ("Gen", "Gen.41.21", 18, "ὄψεις", "ὄψις", "noun", "appearance"),
            ("Gen", "Gen.41.30", 17, "ἀναλώσει", "ἀναλίσκω", "verb", "consume"),
            ("Gen", "Gen.43.2", 4, "καταφαγεῖν", "κατεσθίω", "verb", "devour"),
            ("Gen", "Gen.45.10", 1, "κατοικήσεις", "κατοικέω", "verb", "dwell"),
            ("Gen", "Gen.46.21", 12, "Γηρὰ", "Γηρά", "proper noun", "gera"),
            ("Gen", "Gen.46.21", 21, "Γηρὰ", "Γηρά", "proper noun", "gera"),
            ("Gen", "Gen.46.25", 2, "Βαλλὰς", "Βαλλά", "proper noun", "bilhah"),
            ("Gen", "Gen.47.4", 36, "Κατοικείτωσαν", "κατοικέω", "verb", "dwell"),
            ("Gen", "Gen.49.13", 2, "κατοικήσει", "κατοικέω", "verb", "dwell"),
            ("Exo", "Exo.1.11", 20, "Πειθὼ", "Πειθώ", "proper noun", "pithom"),
            ("Exo", "Exo.1.11", 24, "Ὢν", "Ὤν", "proper noun", "on"),
            ("Exo", "Exo.1.11", 27, "Ἡλιού", "Ἡλιούπολις", "proper noun", "heliopolis"),
            ("Exo", "Exo.3.14", 19, "Ὢν", "εἰμί", "verb", "be"),
            ("Exo", "Exo.6.1", 6, "ὄψει", "ὁράω", "verb", "see"),
            ("Exo", "Exo.7.4", 27, "ἐκδικήσει", "ἐκδίκησις", "noun", "vengeance"),
            ("Exo", "Exo.15.5", 0, "Πόντῳ", "πόντος", "noun", "sea"),
            ("Exo", "Exo.23.11", 6, "ἀνήσεις", "ἀνίημι", "verb", "leave"),
            ("Exo", "Exo.24.10", 19, "σαπφείρου", "σάπφειρος", "noun", "sapphire"),
            ("Exo", "Exo.33.11", 24, "Ναυὴ", "Ναυή", "proper noun", "nun"),
            ("Exo", "Exo.33.23", 6, "ὄψει", "ὁράω", "verb", "see"),
            ("Exo", "Exo.34.13", 11, "ἄλση", "ἄλσος", "noun", "grove"),
            ("Lev", "Lev.13.45", 26, "κεκλήσεται", "καλέω", "verb", "call"),
            ("Lev", "Lev.16.27", 27, "ταὶ", "καί", "conjunction", "and"),
            ("Num", "Num.10.35", 3, "καταπαύσει", "κατάπαυσις", "noun", "rest"),
            ("Num", "Num.11.8", 18, "ἥψουν", "ἕψω", "verb", "boil"),
            ("Num", "Num.12.5", 25, "ἐκλήθησαν", "καλέω", "verb", "call"),
            ("Num", "Num.23.13", 15, "ὄψει", "ὁράω", "verb", "see"),
            ("Num", "Num.23.13", 23, "ὄψει", "ὁράω", "verb", "see"),
            ("Num", "Num.24.6", 16, "κέδροι", "κέδρος", "noun", "cedar"),
            ("Num", "Num.26.37", 19, "Μαλὰ", "Μαλά", "proper noun", "mahlah"),
            ("Num", "Num.26.42", 6, "Βαλὲ", "Βαλέ", "proper noun", "bela"),
            ("Num", "Num.26.44", 4, "Βαλὲ", "Βαλέ", "proper noun", "bela"),
            ("Num", "Num.30.17", 20, "ἐ", "ἐν", "preposition", "in"),
            ("Deut", "Deut.1.1", 26, "Αὐλῶν", "Αὐλών", "proper noun", "aulon"),
            ("Deut", "Deut.1.33", 10, "ὁδηγῶν", "ὁδηγέω", "verb", "guide"),
            ("Deut", "Deut.7.5", 15, "ἄλση", "ἄλσος", "noun", "grove"),
            ("Deut", "Deut.12.3", 12, "ἄλση", "ἄλσος", "noun", "grove"),
            ("Deut", "Deut.12.10", 17, "καταπαύσει", "καταπαύω", "verb", "keep"),
            ("Deut", "Deut.12.22", 3, "δορκὰς", "δορκάς", "noun", "gazelle"),
            ("Deut", "Deut.17.6", 5, "τρισὶ", "τρεῖς", "numeral", "three"),
            ("Deut", "Deut.17.11", 9, "εἴπωσί", "λέγω", "verb", "say"),
            ("Deut", "Deut.18.20", 5, "ἀσεβήσῃ", "ἀσεβέω", "verb", "impiously"),
            ("Deut", "Deut.23.17", 11, "θλίψεις", "θλίβω", "verb", "press"),
            ("Deut", "Deut.28.52", 29, "θλίψει", "θλίβω", "verb", "press"),
            ("Deut", "Deut.28.53", 23, "θλίψει", "θλῖψις", "noun", "pressure"),
            ("Deut", "Deut.28.53", 26, "θλίψει", "θλίβω", "verb", "press"),
            ("Deut", "Deut.28.57", 32, "θλίψει", "θλῖψις", "noun", "pressure"),
            ("Deut", "Deut.28.57", 35, "θλίψει", "θλίβω", "verb", "press"),
            ("Deut", "Deut.31.8", 7, "ἀνήσει", "ἀνίημι", "verb", "leave"),
            ("Deut", "Deut.31.17", 28, "θλίψεις", "θλῖψις", "noun", "pressure"),
            ("Deut", "Deut.32.43", 30, "ἐκδικήσει", "ἐκδικέω", "verb", "avenge"),
            ("Deut", "Deut.32.52", 1, "ὄψει", "ὁράω", "verb", "see"),
            ("Deut", "Deut.34.7", 17, "ἐφθάρησαν", "φθείρω", "verb", "destroy"),
            ("Josh", "Josh.5.12", 28, "Φοινίκων", "Φοῖνιξ", "proper noun", "phoenician"),
            ("Josh", "Josh.3.8", 24, "Ἰορδάνῃ", "Ἰορδάνης", "proper noun", "jordan"),
            ("Josh", "Josh.4.1", 8, "Ἰορδανην", "Ἰορδάνης", "proper noun", "jordan"),
            ("Josh", "Josh.4.5", 11, "Ἰροδάνου", "Ἰορδάνης", "proper noun", "jordan"),
            ("Josh", "Josh.4.7", 2, "δηλώσεις", "δηλόω", "verb", "make clear"),
            ("Josh", "Josh.6.2", 5, "ἰδον", "ἰδού", "interjection", "behold"),
            ("Josh", "Josh.6.26", 29, "ἐπιστήσει", "ἐφίστημι", "verb", "set"),
            ("Josh", "Josh.8.22", 9, "ἐκενήθησαν", "γίνομαι", "verb", "be"),
            ("Josh", "Josh.10.41", 1, "Κάδης", "Κάδης", "proper noun", "kadesh"),
            ("Josh", "Josh.17.18", 16, "ἐξολοθρεύ", "ἐξολοθρεύω", "verb", "root out"),
            ("Josh", "Josh.17.18", 17, "σῃς", "ἐξολοθρεύω", "verb", "root out"),
            ("Josh", "Josh.15.4", 24, "Λιβός", "λίψ", "noun", "southwest"),
            ("Josh", "Josh.18.4", 18, "δεήσει", "δεῖ", "verb", "necessary"),
            ("Josh", "Josh.18.12", 9, "Ἱορδάνου", "Ἰορδάνης", "proper noun", "jordan"),
            ("Josh", "Josh.24.20", 10, "κακώσει", "κακόω", "verb", "harm"),
            ("Judg", "Judg.3.13", 7, "Ἀμμὼν", "Ἀμμών", "proper noun", "ammon"),
            ("Judg", "Judg.3.15", 14, "Γηρὰ", "Γηρά", "proper noun", "gera"),
            ("Judg", "Judg.17.2", 19, "ὠσί", "οὖς", "noun", "ear"),
            ("Judg", "Judg.19.8", 24, "κλῖναι", "κλίνω", "verb", "bow"),
            ("Judg", "Judg.8.4", 5, "Ἰορδανὴν", "Ἰορδάνης", "proper noun", "jordan"),
            ("Judg", "Judg.20.32", 16, "Φύγωμεν", "φεύγω", "verb", "flee"),
            ("Ruth", "Ruth.2.14", 21, "ὄξει", "ὄξος", "noun", "vinegar"),
            ("Ruth", "Ruth.3.13", 8, "ἀγχιστεύσῃ", "ἀγχιστεύω", "verb", "kinsman-redeemer"),
            ("Ruth", "Ruth.4.11", 29, "Λίαν", "Λεία", "proper noun", "leah"),
            ("1Sam", "1Sam.2.10", 70, "ὑψώσει", "ὑψόω", "verb", "lift up"),
            ("1Sam", "1Sam.2.10", 72, "χριστοῦ", "χριστός", "adjective", "anointed"),
            ("1Sam", "1Sam.2.36", 6, "σον", "σύ", "pronoun", "you"),
            ("1Sam", "1Sam.6.16", 6, "ἑώρων", "ὁράω", "verb", "see"),
            ("1Sam", "1Sam.15.23", 15, "ἐξουδενώσει", "ἐξουδενόω", "verb", "reject"),
            ("1Sam", "1Sam.16.20", 14, "ἐι", "ἐν", "preposition", "in"),
            ("1Sam", "1Sam.22.7", 28, "τάξει", "τάσσω", "verb", "appoint"),
            ("2Sam", "2Sam.3.2", 12, "Ἀμνὼν", "Ἀμνών", "proper noun", "amnon"),
            ("2Sam", "2Sam.7.16", 3, "οἶκος", "οἶκος", "noun", "dynasty"),
            ("2Sam", "2Sam.7.16", 7, "βασιλεία", "βασιλεία", "noun", "kingdom"),
            ("2Sam", "2Sam.7.16", 15, "θρόνος", "θρόνος", "noun", "throne"),
            ("2Sam", "2Sam.15.32", 17, "Χουσὶ", "Χουσί", "proper noun", "hushai"),
            ("2Sam", "2Sam.17.17", 30, "τἰς", "εἰς", "preposition", "into"),
            ("2Sam", "2Sam.22.17", 2, "ὕξ", "ὕψος", "noun", "height"),
            ("2Sam", "2Sam.22.49", 11, "ὑψώσεις", "ὑψόω", "verb", "lift up"),
            ("2Sam", "2Sam.23.33", 3, "Ἀμνὰν", "Ἀμνάν", "proper noun", "ahiam"),
            ("2Sam", "2Sam.23.37", 3, "Ἁδροὶ", "Ἁδροΐ", "proper noun", "hiddai"),
            ("2Kgs", "2Kgs.9.10", 9, "Ἰσζράελ", "Ἰεζραέλ", "proper noun", "iezrael"),
            ("2Kgs", "2Kgs.9.15", 7, "Ἰσζράελ", "Ἰεζραέλ", "proper noun", "iezrael"),
            ("2Kgs", "2Kgs.9.37", 14, "Ἰεζραλ", "Ἰεζραέλ", "proper noun", "iezrael"),
            ("1Chr", "1Chr.21.2", 16, "ἀρὸ", "ἀπό", "preposition", "from"),
            ("1Chr", "1Chr.21.17", 2, "Δαὶδ", "Δαυίδ", "proper noun", "david"),
            ("1Chr", "1Chr.21.17", 5, "Θθεόν", "θεός", "noun", "god"),
            ("1Chr", "1Chr.21.17", 28, "Θθεός", "θεός", "noun", "god"),
            ("1Chr", "1Chr.21.29", 18, "Βαμὰ", "βαμά", "noun", "high place"),
            ("1Sam", "1Sam.9.19", 14, "Βαμὰ", "Βαμά", "proper noun", "bama"),
            ("Ezra", "Ezra.1.2", 2, "Κύρος", "Κῦρος", "proper noun", "cyrus"),
            ("Ezra", "Ezra.5.17", 12, "γάζης", "γάζα", "noun", "treasure"),
            ("Neh", "Neh.1.1", 13, "ἤμηνν", "εἰμί", "verb", "be"),
            ("Neh", "Neh.12.17", 9, "βαλγὰς", "Βαλγάς", "proper noun", "balgas"),
            ("Tob", "Tob.1.2", 14, "κυδίως", "κυρίως", "adverb", "properly"),
            ("Neh", "Neh.6.8", 19, "ψεύδῃ", "ψεύδομαι", "verb", "to lie"),
            ("Tob", "Tob.11.7", 6, "ἀνοίξει", "ἀνοίγω", "verb", "to open"),
            ("Jdt", "Jdt.16.17", 8, "ἐκδικήσει", "ἐκδικέω", "verb", "to avenge"),
            ("Neh", "Neh.7.32", 3, "Ἀῒ", "Ἀΐ", "proper noun", "ai"),
            ("Neh", "Neh.12.22", 11, "Ἰδούα", "Ἰδούα", "proper noun", "jaddua"),
            ("Neh", "Neh.12.23", 2, "Λυεὶ", "Λευί", "proper noun", "levi"),
            ("Jdt", "Jdt.9.12", 0, "Ναὶ", "ναί", "particle", "yes"),
            ("Esth", "Esth.8.17", 28, "Ἰουδάϊζον", "Ἰουδαΐζω", "verb", "to become a jew"),
            ("Tob", "Tob.1.14", 12, "Ῥάγοις", "Ῥάγαι", "proper noun", "rages"),
            ("Tob", "Tob.2.10", 24, "λευκώματα", "λεύκωμα", "noun", "white film"),
            ("Jdt", "Jdt.13.6", 13, "ἀκινάνην", "ἀκινάκης", "noun", "short sword"),
            ("Jdt", "Jdt.16.6", 1, "Παντοκράτωρ", "παντοκράτωρ", "noun", "almighty"),
            ("Esth", "Esth.4.17", 93, "Ἀμάν", "Ἀμάν", "proper noun", "haman"),
            ("Esth", "Esth.9.26", 15, "Φρουραί", "φρουραί", "noun", "purim"),
            ('Job', 'Job.1.20', 3, 'ἔῤῥξε', 'ῥήγνυμι', 'verb', 'to throw violently'),
            ('Job', 'Job.19.17', 7, 'καλακευων', 'κολακεύω', 'verb', 'flatter'),
            ('Job', 'Job.31.26', 5, 'ἐπιθαύσκοντα', 'ἐπιφαύσκω', 'verb', 'shine upon'),
            ('Job', 'Job.34.14', 6, 'σνεῦμα', 'πνεῦμα', 'noun', 'spirit; breath, wind'),
            ('Job', 'Job.34.25', 9, 'ταπεινωθήσοται', 'ταπεινόω', 'verb', 'to humble'),
            ('Job', 'Job.39.4', 6, 'γενγήματι', 'γέννημα', 'noun', 'offspring'),
            ('Job', 'Job.40.25', 7, 'φορβαίεαν', 'φορβειά', 'noun', 'halter'),
            ('Job', 'Job.41.11', 9, 'ἑς', 'ὡς', 'adverb', 'as, when'),
            ('Job', 'Job.42.14', 5, 'Ἡμέραν', 'Ἡμέρα', 'proper noun', 'jemimah (hemera / day)'),
            ('Job', 'Job.42.16', 17, 'Σἴδεν', 'ὁράω', 'verb', 'to see, look upon'),
            ('Job', 'Job.42.7', 16, 'Ἐλὺιφὰς', 'Ἐλιφάς', 'proper noun', 'eliphaz'),
            ('Job', 'Job.42.7', 18, 'Θαιμανὺίτῃ', 'Θαιμανίτης', 'proper noun', 'temanite'),
            ('Job', 'Job.6.18', 2, 'κατελείφηθν', 'καταλείπω', 'verb', 'to leave behind'),
            ('Job', 'Job.6.30', 5, 'μουἄδικον', 'ἄδικος', 'adjective', 'unjust'),
            ('Ps', 'Ps.100.3', 12, 'μοικαρδία', 'καρδία', 'noun', 'heart'),
            ('Ps', 'Ps.104.2', 0, 'Ασατε', 'ᾄδω', 'verb', 'to sing'),
            ('Ps', 'Ps.118.108', 5, 'εὐλόκησον', 'εὐδοκέω', 'verb', 'to delight'),
            ('Ps', 'Ps.118.169', 0, 'Ἐγγυσάτω', 'ἐγγίζω', 'verb', 'to come near'),
            ('Ps', 'Ps.118.73', 3, 'ἔποίησάν', 'ποιέω', 'verb', 'to make, do, create'),
            ('Ps', 'Ps.138.16', 4, 'ἀφθαλμοί', 'ὀφθαλμός', 'noun', 'eye'),
            ('Ps', 'Ps.141.6', 3, 'ἐκέραξα', 'κράζω', 'verb', 'to cry'),
            ('Ps', 'Ps.148.14', 5, 'ὕμονς', 'ὕμνος', 'noun', 'hymn'),
            ('Ps', 'Ps.17.40', 9, 'ἐπανισταένους', 'ἐπανίστημι', 'verb', 'to rebel against'),
            ('Ps', 'Ps.28.1', 12, 'Κρίῳ', 'κύριος', 'noun', 'lord (lxx for the divine name); lord, master'),
            ('Ps', 'Ps.28.8', 4, 'συνσσείσει', 'συσσείω', 'verb', 'shake violently'),
            ('Ps', 'Ps.29.6', 12, 'τοεσπέρας', 'ἑσπέρα', 'noun', 'evening'),
            ('Ps', 'Ps.32.5', 1, 'ἐγεημοσύνην', 'ἐλεημοσύνη', 'noun', 'almsgiving, charity, mercy'),
            ('Ps', 'Ps.33.14', 2, 'γνῶσσάν', 'γλῶσσα', 'noun', 'tongue'),
            ('Ps', 'Ps.34.14', 10, 'σκυθρωπάξων', 'σκυθρωπάζω', 'verb', 'to look downcast'),
            ('Ps', 'Ps.36.13', 6, 'προβλέτει', 'προβλέπω', 'verb', 'to foresee/plan'),
            ('Ps', 'Ps.37.1', 0, 'Φαλμὸς', 'ψαλμός', 'noun', 'psalm'),
            ('Ps', 'Ps.49.9', 12, 'χιυάρους', 'χίμαρος', 'noun', 'male goat; he-goat'),
            ('Ps', 'Ps.58.9', 1, 'δὺ', 'σύ', 'pronoun', 'you'),
            ('Ps', 'Ps.58.9', 6, 'τάντα', 'πᾶς', 'adjective', 'all'),
            ('Ps', 'Ps.60.9', 1, 'ψαγῶ', 'ψάλλω', 'verb', 'to sing praise'),
            ('Ps', 'Ps.73.1', 4, 'ἀπόσω', 'ἀπωθέω', 'verb', 'to thrust away, reject, cast off'),
            ('Ps', 'Ps.77.60', 0, 'Ισραήλ', 'Ἰσραήλ', 'proper noun', 'israel'),
            ('Ps', 'Ps.87.10', 3, 'ἠσθένησαυ', 'ἀσθενέω', 'verb', 'be weak: weak'),
            ('Ps', 'Ps.95.10', 11, 'σἰκουμένην', 'οἰκουμένη', 'noun', 'world'),
            ('Job', 'Job.9.9', 2, 'Πλειάδα', 'Πλειάς', 'proper noun', 'pleiades'),
            ('Job', 'Job.38.31', 3, 'Πλειάδος', 'Πλειάς', 'proper noun', 'pleiades'),
            ('Job', 'Job.42.14', 9, 'Κασίαν', 'Κασία', 'proper noun', 'keziah (cassia)'),
            ('Job', 'Job.42.14', 13, 'Ἀμαλθαίας', 'Ἀμάλθεια', 'proper noun', 'amalthea (horn of plenty)'),
            ('Ps', 'Ps.3.3', 13, 'διάψαλμα', 'διάψαλμα', 'noun', 'selah; musical interlude'),
            ('Ps', 'Ps.104.1', 0, 'Ἀλληλούϊα', 'ἀλληλουϊα', 'noun', 'hallelujah'),
            ('Ps', 'Ps.15.1', 0, 'Στηλογραφία', 'στηλογραφία', 'noun', 'pillar inscription'),
            ('Ps', 'Ps.2.2', 16, 'Χριστοῦ', 'χριστός', 'adjective', 'anointed; anointed one; messiah; christ'),
            ("Job", 'Job.11.5', 9, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ("Job", 'Job.12.14', 9, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ("Job", 'Job.41.6', 4, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ("Job", 'Job.19.4', 0, 'Ναὶ', 'ναί', 'particle', 'yes'),
            ('Job', 'Job.11.1', 2, 'Σωφὰρ', 'Σωφάρ', 'proper noun', 'zophar'),
            ('Job', 'Job.2.11', 28, 'Σωφὰρ', 'Σωφάρ', 'proper noun', 'zophar'),
            ('Job', 'Job.2.11', 29, 'Μιναίων', 'Μιναῖος', 'proper noun', 'minaean (naamathite)'),
            ('Job', 'Job.20.1', 2, 'Σωφὰρ', 'Σωφάρ', 'proper noun', 'zophar'),
            ('Job', 'Job.29.9', 0, 'Ἁδροὶ', 'ἁδρός', 'noun', 'stout'),
            ('Job', 'Job.42.17', 147, 'Σωφὰρ', 'Σωφάρ', 'proper noun', 'zophar'),
            ('Job', 'Job.42.17', 149, 'Μιναίων', 'Μιναῖος', 'proper noun', 'minaean (naamathite)'),
            ('Job', 'Job.42.9', 10, 'Σωφὰρ', 'Σωφάρ', 'proper noun', 'zophar'),
            ('Job', 'Job.6.19', 4, 'Σαβῶν', 'Σαβά', 'proper noun', 'sheba'),
            ('Ps', 'Ps.137.1', 3, 'Ἀγγαίου', 'Ἀγγαίου', 'proper noun', 'haggai'),
            ('Ps', 'Ps.137.1', 5, 'Ζαχαρίου', 'Ζαχαρίου', 'proper noun', 'zechariah'),
            ('Ps', 'Ps.145.1', 1, 'Ἀγγαίου', 'Ἀγγαίου', 'proper noun', 'haggai'),
            ('Ps', 'Ps.145.1', 3, 'Ζαχαρίου', 'Ζαχαρίου', 'proper noun', 'zechariah'),
            ('Ps', 'Ps.146.1', 1, 'Ἀγγαίου', 'Ἀγγαίου', 'proper noun', 'haggai'),
            ('Ps', 'Ps.146.1', 3, 'Ζαχαρίου', 'Ζαχαρίου', 'proper noun', 'zechariah'),
            ('Ps', 'Ps.147.1', 1, 'Ἀγγαίου', 'Ἀγγαίου', 'proper noun', 'haggai'),
            ('Ps', 'Ps.147.1', 3, 'Ζαχαρίου', 'Ζαχαρίου', 'proper noun', 'zechariah'),
            ('Ps', 'Ps.148.1', 1, 'Ἀγγαίου', 'Ἀγγαίου', 'proper noun', 'haggai'),
            ('Ps', 'Ps.148.1', 3, 'Ζαχαρίου', 'Ζαχαρίου', 'proper noun', 'zechariah'),
            ('Ps', 'Ps.71.10', 10, 'Σαβὰ', 'Σαβά', 'proper noun', 'seba'),
            ('Ps', 'Ps.82.10', 14, 'Κεισῶν', 'Κισών', 'proper noun', 'kishon (river/wadi in jezreel)'),
            ('Ps', 'Ps.87.1', 13, 'Αἰμὰν', 'Αἱμάν', 'proper noun', 'heman'),
            ('Ps', 'Ps.88.13', 8, 'Ἑρμὼν', 'Ἐρμών', 'proper noun', 'hermon'),
            ('Ps', 'Ps.88.1', 1, 'Αἰθὰμ', 'Αἰθάν', 'proper noun', 'ethan'),
            ('Job', 'Job.36.22', 3, 'κραταιώσει', 'κραταιόω', 'verb', 'strengthen'),
            ('Job', 'Job.37.18', 0, 'Στερεώσεις', 'στερεόω', 'verb', 'strengthen'),
            ('Ps', 'Ps.5.12', 13, 'κατασκηνώσεις', 'κατασκηνόω', 'verb', 'dwell'),
            ('Ps', 'Ps.7.13', 6, 'στιλβώσει', 'στιλβόω', 'verb', 'brighten'),
            ('Ps', 'Ps.9.31', 0, 'ταπεινώσει', 'ταπεινόω', 'verb', 'humble'),
            ('Ps', 'Ps.54.20', 4, 'ταπεινώσει', 'ταπεινόω', 'verb', 'humble'),
            ('Ps', 'Ps.71.4', 14, 'ταπεινώσει', 'ταπεινόω', 'verb', 'humble'),
            ('Ps', 'Ps.36.10', 9, 'ζητήσεις', 'ζητέω', 'verb', 'seek'),
            ('Ps', 'Ps.58.9', 5, 'ἐξουδενώσεις', 'ἐξουδενόω', 'verb', 'despise'),
            ('Ps', 'Ps.72.20', 11, 'ἐξουδενώσεις', 'ἐξουδενόω', 'verb', 'despise'),
            ('Ps', 'Ps.118.9', 2, 'κατορθώσει', 'κατορθόω', 'verb', 'set upright'),
            ('Job', 'Job.2.9', 38, 'ὠδῖνες', 'ὠδίν', 'noun', 'labor'),
            ('Job', 'Job.21.17', 13, 'ὠδῖνες', 'ὠδίν', 'noun', 'labor'),
            ('Ps', 'Ps.17.5', 2, 'ὠδῖνες', 'ὠδίν', 'noun', 'labor'),
            ('Ps', 'Ps.47.7', 4, 'ὠδῖνες', 'ὠδίν', 'noun', 'labor'),
            ('Job', 'Job.39.22', 0, 'Συναντῶν', 'συναντάω', 'verb', 'meet'),
            ('Ps', 'Ps.43.8', 0, 'Ἔσωσας', 'σῴζω', 'verb', 'save'),
            ('Ps', 'Ps.29.4', 7, 'ἔσωσάς', 'σῴζω', 'verb', 'save'),
            ('Sir', 'Sir.51.12', 0, 'Ἔσωσας', 'σῴζω', 'verb', 'save'),
            ('Sir', 'Sir.28.10', 25, 'στερέωσιν', 'στερέωσις', 'noun', 'firmness'),
            ('Ps', 'Ps.114.3', 2, 'ὠδῖνες', 'ὠδίν', 'noun', 'labor'),
            ('Exo', 'Exo.15.14', 4, 'ὠδῖνες', 'ὠδίν', 'noun', 'labor'),
            ('1Sam', '1Sam.4.19', 36, 'ὠδῖνες', 'ὠδίν', 'noun', 'labor'),
            ('1Chr', '1Chr.19.16', 20, 'Σωφὰρ', 'Σωφάρ', 'proper noun', 'shophach'),
            ('Ps', 'Ps.86.4', 1, 'Ῥαὰβ', 'Ῥαάβ', 'proper noun', 'egypt'),
            ('Ps', 'Ps.118.50', 5, 'ταπεινώσει', 'ταπείνωσις', 'noun', 'lowliness'),
            ('Ps', 'Ps.118.92', 14, 'ταπεινώσει', 'ταπείνωσις', 'noun', 'lowliness'),
            ('Ps', 'Ps.135.23', 3, 'ταπεινώσει', 'ταπείνωσις', 'noun', 'lowliness'),
            ('Gen', 'Gen.36.23', 10, 'Σωφὰρ', 'Σωφάρ', 'proper noun', 'shepho'),
            ('Eccl', 'Eccl.10.19', 14, 'ταπεινώσει', 'ταπεινόω', 'verb', 'to humble'),
            ('Eccl', 'Eccl.10.4', 13, 'καταπαύσει', 'καταπαύω', 'verb', 'to keep from'),
            ('Eccl', 'Eccl.11.8', 0, 'Ὅτ', 'ὅτι', 'conjunction', 'that'),
            ('Eccl', 'Eccl.2.4', 1, 'ποίημἀ', 'ποίημα', 'noun', 'workmanship'),
            ('Eccl', 'Eccl.9.11', 40, 'συνατήσεται', 'συναντάω', 'verb', 'to meet'),
            ('Prov', 'Prov.1.24', 1, 'ἐκάλουνμ', 'καλέω', 'verb', 'to call'),
            ('Prov', 'Prov.11.24', 7, 'εἰσὶδέ', 'εἰμί', 'verb', 'be'),
            ('Prov', 'Prov.11.30', 4, 'δένδρὅν', 'δένδρον', 'noun', 'tree'),
            ('Prov', 'Prov.12.3', 1, 'κατορθώσει', 'κατορθόω', 'verb', 'to set upright'),
            ('Prov', 'Prov.14.6', 0, 'Ζητήσεις', 'ζητέω', 'verb', 'to seek'),
            ('Prov', 'Prov.2.4', 8, 'θησευροὺς', 'θησαυρός', 'noun', 'treasure'),
            ('Prov', 'Prov.2.9', 6, 'κατορθώσεις', 'κατορθόω', 'verb', 'to set upright'),
            ('Prov', 'Prov.25.23', 1, 'Βορέας', 'Βορρᾶς', 'noun', 'north'),
            ('Prov', 'Prov.25.5', 6, 'κατορθώσει', 'κατορθόω', 'verb', 'to set upright'),
            ('Prov', 'Prov.26.1', 12, 'ἄφρουι', 'ἄφρων', 'adjective', 'foolish'),
            ('Prov', 'Prov.27.14', 3, 'θίλον', 'φίλος', 'adjective', 'friendly/friend'),
            ('Prov', 'Prov.29.16', 3, 'πολλαὶγίνονται', 'πολύς', 'adjective', 'much'),
            ('Prov', 'Prov.3.1', 1, 'ἐμῶννομίμων', 'νόμιμος', 'adjective', 'ordinance'),
            ('Prov', 'Prov.31.21', 17, 'εἰαί', 'εἰμί', 'verb', 'be'),
            ('Prov', 'Prov.6.21', 8, 'ἐλκλοίωσαι', 'ἐγκλοιόω', 'verb', 'to bind with a cord'),
            ('Prov', 'Prov.6.31', 12, 'ἑσυτόν', 'ἑαυτοῦ', 'pronoun', 'themself'),
            ('Prov', 'Prov.7.2', 4, 'βιώσεις', 'βιόω', 'verb', 'to live'),
            ('Sir', 'Sir.1.30', 22, 'καταβελεῖ', 'καταβάλλω', 'verb', 'to lay/throw down'),
            ('Sir', 'Sir.11.28', 8, 'αὐτῶυ', 'αὐτός', 'pronoun', 'he'),
            ('Sir', 'Sir.11.34', 8, 'ἀπαλλοτριώσει', 'ἀπαλλοτριόω', 'verb', 'to alienate'),
            ('Sir', 'Sir.12.18', 12, 'ἀλλοιώσει', 'ἀλλοιόω', 'verb', 'to change'),
            ('Sir', 'Sir.12.18', 2, 'κεφαλὴναὐτοῦ', 'κεφαλή', 'noun', 'head'),
            ('Sir', 'Sir.12.3', 4, 'ἐνελεχίζοντι', 'ἐνδελεχίζω', 'verb', 'to continue continually'),
            ('Sir', 'Sir.13.6', 4, 'ἀποπλανήσει', 'ἀποπλανάω', 'verb', 'to mislead'),
            ('Sir', 'Sir.18.31', 1, 'χορηγήσεῃς', 'χορηγέω', 'verb', 'to provide'),
            ('Sir', 'Sir.2.15', 11, 'συντηπήσουσι', 'συντηρέω', 'verb', 'to preserve'),
            ('Sir', 'Sir.2.17', 9, 'παπεινώσουσι', 'ταπεινόω', 'verb', 'to humble'),
            ('Sir', 'Sir.22.5', 9, 'ἀμιμασθήσεται', 'ἀτιμάζω', 'verb', 'to dishonor'),
            ('Sir', 'Sir.24.25', 3, 'Φεισὼν', 'Φισῶν', 'proper noun', 'phison'),
            ('Sir', 'Sir.24.27', 6, 'Γηὼν', 'Γεῶν', 'proper noun', 'gihon (second river of eden)'),
            ('Sir', 'Sir.25.25', 6, 'πωνηρᾷ', 'πονηρός', 'adjective', 'evil'),
            ('Sir', 'Sir.29.5', 12, 'ταπεινώσει', 'ταπεινόω', 'verb', 'to humble'),
            ('Sir', 'Sir.29.5', 18, 'παρελκύσει', 'παρέλκω', 'verb', 'to prolong'),
            ('Sir', 'Sir.30.13', 6, 'ἐναὐτῷ', 'ἐν', 'preposition', 'in'),
            ('Sir', 'Sir.30.40', 24, 'ζητήσεις', 'ζητέω', 'verb', 'to seek'),
            ('Sir', 'Sir.31.19', 8, 'ἐγ', 'ἐν', 'preposition', 'in'),
            ('Sir', 'Sir.31.24', 9, 'δεστότης', 'δεσπότης', 'noun', 'master'),
            ('Sir', 'Sir.31.3', 6, 'πρωσώπου', 'πρόσωπον', 'noun', 'face'),
            ('Sir', 'Sir.34.21', 6, 'μεσοπωρῶν', 'μεσοπορέω', 'verb', 'to walk midway'),
            ('Sir', 'Sir.34.24', 11, 'ἐκριβής', 'ἀκριβής', 'noun', 'exact'),
            ('Sir', 'Sir.34.29', 6, 'ὀρεθισμῷ', 'ἐρεθισμός', 'noun', 'aggravation'),
            ('Sir', 'Sir.38.21', 12, 'κακώσεις', 'κακόω', 'verb', 'to harm'),
            ('Sir', 'Sir.39.18', 10, 'ἐλαττώσει', 'ἐλαττόω', 'verb', 'to make less'),
            ('Sir', 'Sir.40.25', 7, 'ἀπφότερα', 'ἀμφότεροι', 'adjective', 'both'),
            ('Sir', 'Sir.45.1', 12, 'ἐγαπημένον', 'ἀγαπάω', 'verb', 'to love'),
            ('Sir', 'Sir.48.5', 4, 'θυνάτου', 'θάνατος', 'noun', 'death'),
            ('Sir', 'Sir.5.3', 10, 'ἐκδικήσει', 'ἐκδικέω', 'verb', 'to avenge'),
            ('Sir', 'Sir.5.6', 22, 'καταπαύσει', 'καταπαύω', 'verb', 'to keep from'),
            ('Song', 'Song.1.13', 6, 'ἀυαμέσου', 'ἀνάμεσον', 'preposition', 'in the midst of'),
            ('Song', 'Song.1.9', 4, 'ἅρμασε', 'ἅρμα', 'noun', 'chariot'),
            ('Song', 'Song.4.3', 3, 'κόκκικον', 'κόκκινος', 'adjective', 'scarlet'),
            ('Song', 'Song.4.5', 7, 'δορκάδος', 'δορκάς', 'noun', 'gazelle'),
            ('Song', 'Song.4.8', 17, 'Ἑρμὼν', 'Ἐρμών', 'proper noun', 'hermon'),
            ('Song', 'Song.5.15', 11, 'Λίβανος', 'Λίβανος', 'proper noun', 'lebanon (mountain range)'),
            ('Song', 'Song.5.3', 5, 'ἐνδύοσμαι', 'ἐνδύω', 'verb', 'to put on'),
            ('Song', 'Song.7.13', 11, 'ἤνθησν', 'ἀνθέω', 'verb', 'blossom'),
            ('Song', 'Song.7.1', 7, 'ὀφόμεθα', 'ὁράω', 'verb', 'to see'),
            ('Song', 'Song.7.4', 7, 'δορκάδος', 'δορκάς', 'noun', 'gazelle'),
            ('Wis', 'Wis.1.16', 10, 'ἡγησάμεμοι', 'ἡγέομαι', 'verb', 'to govern'),
            ('Wis', 'Wis.11.10', 5, 'νουθεντῶν', 'νουθετέω', 'verb', 'to admonish'),
            ('Wis', 'Wis.13.11', 16, 'τεχνησέμενος', 'τεχνάομαι', 'verb', 'to craft'),
            ('Wis', 'Wis.13.11', 4, 'ὑλοτῦμος', 'ὑλοτόμος', 'noun', 'woodcutter'),
            ('Wis', 'Wis.14.11', 23, 'ποσὶνἀφρόνων', 'πούς', 'noun', 'foot'),
            ('Wis', 'Wis.15.10', 10, 'πηδοῦ', 'πηλός', 'noun', 'clay'),
            ('Wis', 'Wis.15.12', 10, 'πανεγυρισμὸν', 'πανηγυρισμός', 'noun', 'festive gathering'),
            ('Wis', 'Wis.16.1', 9, 'κνωδάλον', 'κνώδαλον', 'noun', 'wild beast'),
            ('Wis', 'Wis.16.24', 21, 'πεποιθότων', 'πείθω', 'verb', 'to persuade'),
            ('Wis', 'Wis.18.8', 0, 'Ὧς', 'ὡς', 'adverb', 'as'),
            ('Wis', 'Wis.2.23', 14, 'ἀτόν', 'αὐτός', 'pronoun', 'he'),
            ('Wis', 'Wis.5.10', 2, 'δειρχομενη', 'διέρχομαι', 'verb', 'to pass through'),
            ('Wis', 'Wis.5.23', 10, 'ἐρημώσει', 'ἐρημόω', 'verb', 'to lay waste'),
            ('Eccl', 'Eccl.2.22', 11, 'προαιρέσει', 'προαίρεσις', 'noun', 'resolve'),
            ('Eccl', 'Eccl.4.6', 3, 'ἀναπαύσεως', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Eccl', 'Eccl.9.17', 3, 'ἀναπαύσει', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Prov', 'Prov.12.13', 18, 'συναντῶν', 'συναντάω', 'verb', 'to meet'),
            ('Prov', 'Prov.12.13', 21, 'ἐκθλίψει', 'ἐκθλίβω', 'verb', 'to squeeze out'),
            ('Prov', 'Prov.13.12', 9, 'ἄγοντος', 'ἄγω', 'verb', 'to bring'),
            ('Prov', 'Prov.23.31', 15, 'ὑπέρου', 'ὕπερον', 'noun', 'pestle'),
            ('Prov', 'Prov.24.58', 2, 'πιόντες', 'πίνω', 'verb', 'to drink'),
            ('Prov', 'Prov.27.16', 0, 'Βορέας', 'Βορρᾶς', 'noun', 'north'),
            ('Prov', 'Prov.7.15', 6, 'ποθοῦσα', 'ποθέω', 'verb', 'feel absence'),
            ('Sir', 'Sir.1.12', 2, 'τέρψει', 'τέρπω', 'verb', 'delight'),
            ('Sir', 'Sir.13.12', 10, 'κακώσεως', 'κάκωσις', 'noun', 'oppression'),
            ('Sir', 'Sir.15.5', 11, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ('Sir', 'Sir.16.26', 10, 'ποιήσεως', 'ποίησις', 'noun', 'making'),
            ('Sir', 'Sir.17.27', 11, 'ἀνθομολόγησιν', 'ἀνθομολόγησις', 'noun', 'confession'),
            ('Sir', 'Sir.20.15', 6, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ('Sir', 'Sir.20.21', 8, 'ἀναπαύσει', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Sir', 'Sir.21.28', 8, 'παροικήσει', 'παροίκησις', 'noun', 'sojourning'),
            ('Sir', 'Sir.22.3', 3, 'γεννήσει', 'γέννησις', 'noun', 'birth'),
            ('Sir', 'Sir.24.2', 5, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ('Sir', 'Sir.24.31', 6, 'μεθύσω', 'μεθύσκω', 'verb', 'to get drunk'),
            ('Sir', 'Sir.26.12', 20, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ('Sir', 'Sir.26.13', 2, 'τέρψει', 'τέρπω', 'verb', 'delight'),
            ('Sir', 'Sir.29.12', 12, 'κακώσεως', 'κάκωσις', 'noun', 'oppression'),
            ('Sir', 'Sir.29.24', 10, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ('Sir', 'Sir.34.2', 7, 'ἐκνήψει', 'ἐκνήφω', 'verb', 'to wake up'),
            ('Sir', 'Sir.34.3', 8, 'ἀναπαύσει', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Sir', 'Sir.34.31', 24, 'ἀπαιτήσει', 'ἀπαίτησις', 'noun', 'exaction'),
            ('Sir', 'Sir.34.4', 8, 'ἀναπαύσει', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Sir', 'Sir.34.4', 9, 'ἐπιδεὴς', 'ἐπιδεής', 'adjective', 'needy'),
            ('Sir', 'Sir.38.23', 1, 'ἀναπαύσει', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Sir', 'Sir.39.15', 8, 'αἰνέσει', 'αἴνεσις', 'noun', 'praise'),
            ('Sir', 'Sir.39.15', 20, 'ἐξομολογήσει', 'ἐξομολόγησις', 'noun', 'acknowledgment'),
            ('Sir', 'Sir.39.5', 15, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'to open'),
            ('Sir', 'Sir.40.28', 2, 'ἐπαιτήσεως', 'ἐπαίτησις', 'noun', 'begging'),
            ('Sir', 'Sir.40.5', 17, 'ἀναπαύσεως', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Sir', 'Sir.40.6', 4, 'ἀναπαύσει', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Sir', 'Sir.41.21', 12, 'κατανοήσεως', 'κατανόησις', 'noun', 'consideration'),
            ('Sir', 'Sir.43.12', 3, 'κυκλώσει', 'κύκλωσις', 'noun', 'encircling'),
            ('Sir', 'Sir.43.8', 0, 'Μὴν', 'μήν', 'noun', 'month'),
            ('Sir', 'Sir.45.11', 9, 'δέσει', 'δέσις', 'noun', 'binding'),
            ('Sir', 'Sir.48.11', 7, 'ἀγαπήσει', 'ἀγάπησις', 'noun', 'affection'),
            ('Sir', 'Sir.48.13', 7, 'κοιμήσει', 'κοίμησις', 'noun', 'sleep'),
            ('Sir', 'Sir.50.21', 3, 'προσκυνήσει', 'προσκύνησις', 'noun', 'worship'),
            ('Sir', 'Sir.51.11', 8, 'ἐξομολογήσει', 'ἐξομολόγησις', 'noun', 'acknowledgment'),
            ('Sir', 'Sir.51.19', 8, 'ποιήσει', 'ποίησις', 'noun', 'making'),
            ('Sir', 'Sir.51.29', 12, 'αἰνέσει', 'αἴνεσις', 'noun', 'praise'),
            ('Wis', 'Wis.16.2', 3, 'εὐεργετήσας', 'εὐεργετέω', 'verb', 'to do good'),
            ('Wis', 'Wis.2.2', 22, 'κινήσει', 'κίνησις', 'noun', 'motion'),
            ('Wis', 'Wis.4.7', 6, 'ἀναπαύσει', 'ἀνάπαυσις', 'noun', 'rest'),
            ('Wis', 'Wis.8.17', 5, 'φροντίσας', 'φροντίζω', 'verb', 'be careful'),
            ('Exo', 'Exo.7.15', 13, 'συναντῶν', 'συναντάω', 'verb', 'meet'),
            ('Isa', 'Isa.3.17', 1, 'ταπεινώσει', 'ταπεινόω', 'verb', 'humble'),
            ('Isa', 'Isa.11.13', 12, 'ζηλώσει', 'ζηλόω', 'verb', 'be eager'),
            ('Isa', 'Isa.11.13', 17, 'θλίψει', 'θλίβω', 'verb', 'press'),
            ('Isa', 'Isa.11.15', 1, 'ἐρημώσει', 'ἐρημόω', 'verb', 'lay waste'),
            ('Isa', 'Isa.22.22', 25, 'ἀνοίξει', 'ἀνοίγω', 'verb', 'open'),
            ('Isa', 'Isa.24.1', 6, 'ἐρημώσει', 'ἐρημόω', 'verb', 'lay waste'),
            ('Isa', 'Isa.25.11', 13, 'ταπεινώσει', 'ταπεινόω', 'verb', 'humble'),
            ('Isa', 'Isa.25.12', 7, 'ταπεινώσει', 'ταπεινόω', 'verb', 'humble'),
            ('Isa', 'Isa.41.12', 0, 'Ζητήσεις', 'ζητέω', 'verb', 'seek'),
            ('Isa', 'Isa.58.7', 25, 'ὑπερόψει', 'ὑπεροράω', 'verb', 'to neglect'),
            ('Jer', 'Jer.5.9', 12, 'ἐκδικήσει', 'ἐκδικέω', 'verb', 'avenge'),
            ('Jer', 'Jer.5.29', 13, 'ἐκδικήσει', 'ἐκδικέω', 'verb', 'avenge'),
            ('Jer', 'Jer.9.8', 12, 'ἐκδικήσει', 'ἐκδικέω', 'verb', 'avenge'),
            ('Jer', 'Jer.10.23', 13, 'κατορθώσει', 'κατορθόω', 'verb', 'to set upright'),
            ('Jer', 'Jer.34.4', 1, 'συντάξεις', 'συντάσσω', 'verb', 'to direct'),
            ('Jer', 'Jer.51.35', 2, 'ζητήσεις', 'ζητέω', 'verb', 'seek'),
            ('Isa', 'Isa.53.4', 21, 'κακώσει', 'κάκωσις', 'noun', 'oppression'),
            ('Jer', 'Jer.4.12', 1, 'πληρώσεως', 'πλήρωσις', 'noun', 'a filling'),
            ('Jer', 'Jer.5.24', 22, 'πληρώσεως', 'πλήρωσις', 'noun', 'a filling'),
            ('Jer', 'Jer.8.5', 12, 'προαιρέσει', 'προαίρεσις', 'noun', 'a resolve'),
            ('Jer', 'Jer.11.14', 14, 'δεήσει', 'δέησις', 'noun', 'petition'),
            ('Jer', 'Jer.11.14', 29, 'κακώσεως', 'κάκωσις', 'noun', 'oppression'),
            ('Jer', 'Jer.28.2', 19, 'κακώσεως', 'κάκωσις', 'noun', 'oppression'),
            ('Jer', 'Jer.32.28', 19, 'πιόντες', 'πίνω', 'verb', 'drink'),
            ('Isa', 'Isa.22.3', 7, 'ἁλόντες', 'ἁλίσκομαι', 'verb', 'captured'),
            ('Isa', 'Isa.40.11', 15, 'ἐχούσας', 'ἔχω', 'verb', 'have'),
            ('Jer', 'Jer.28.39', 8, 'μεθύσω', 'μεθύσκω', 'verb', 'to get drunk'),
            ('Jer', 'Jer.38.14', 2, 'μεθύσω', 'μεθύσκω', 'verb', 'to get drunk'),
            ('Isa', 'Isa.66.23', 2, 'μὴν', 'μήν', 'noun', 'month'),
            ('Isa', 'Isa.66.23', 4, 'μηνὸς', 'μήν', 'noun', 'month'),
            ('Bar', 'Bar.1.2', 8, 'μηνὸς', 'μήν', 'noun', 'month'),
            ('Bar', 'Bar.2.29', 7, 'μὴν', 'μήν', 'particle', 'certainly'),
            ('Isa', 'Isa.28.8', 0, 'Ἀρὰ', 'ἀρά', 'noun', 'curse'),
            ('Isa', 'Isa.32.2', 17, 'Σειὼν', 'Σιών', 'proper noun', 'sion'),
            ('Isa', 'Isa.36.2', 7, 'Λάχης', 'Λαχίς', 'proper noun', 'lachis'),
            ('Isa', 'Isa.39.2', 4, 'Ἐξεκίας', 'Ἑζεκίας', 'proper noun', 'hezekiah'),
            ('Isa', 'Isa.45.15', 11, 'σωρήρ', 'σωτήρ', 'noun', 'savior'),
            ('Jer', 'Jer.2.18', 11, 'Γηῶν', 'Γηών', 'proper noun', 'gihon'),
            ('Jer', 'Jer.26.19', 8, 'Μέμφις', 'Μέμφις', 'proper noun', 'memphis'),
            ('Lam', 'Lam.1.1', 0, 'ΑΛΕΦ', 'ἄλεφ', 'noun', 'aleph'),
            ('Lam', 'Lam.1.5', 0, 'Η', 'ἥ', 'noun', 'he'),
            ('Lam', 'Lam.1.14', 0, 'ΝΟΥΝ', 'νοῦν', 'noun', 'nun'),
            ('Bar', 'Bar.6.70', 0, 'Ὥσοερ', 'ὥσπερ', 'conjunction', 'just as'),
            ('Bar', 'Bar.6.55', 15, 'ἱερεῖν', 'ἱερεύς', 'noun', 'priest'),
            ('Bar', 'Bar.6.73', 1, 'οὖ', 'οὖν', 'conjunction', 'therefore'),
            ('Ezek', 'Ezek.4.7', 13, 'στερεώσεις', 'στερεόω', 'verb', 'to strengthen'),
            ('Ezek', 'Ezek.16.51', 18, 'ἐδικαίωσας', 'δικαιόω', 'verb', 'to justify'),
            ('Ezek', 'Ezek.16.52', 20, 'ἐδικαίωσας', 'δικαιόω', 'verb', 'to justify'),
            ('Ezek', 'Ezek.17.16', 11, 'βασιλεύσας', 'βασιλεύω', 'verb', 'to reign'),
            ('Ezek', 'Ezek.23.29', 4, 'ἑν', 'ἐν', 'preposition', 'in'),
            ('Ezek', 'Ezek.23.29', 5, 'μίσει', 'μῖσος', 'noun', 'hatred'),
            ('Ezek', 'Ezek.26.21', 5, 'ὑπάρξεις', 'ὑπάρχω', 'verb', 'be already'),
            ('Ezek', 'Ezek.27.9', 2, 'Βιβλίων', 'Βύβλος', 'proper noun', 'byblos'),
            ('Ezek', 'Ezek.28.19', 15, 'ὑπάρξεις', 'ὑπάρχω', 'verb', 'be already'),
            ('Ezek', 'Ezek.31.15', 28, 'Λίβανος', 'Λίβανος', 'proper noun', 'lebanon'),
            ('Ezek', 'Ezek.32.15', 11, 'πληρώσει', 'πλήρωσις', 'noun', 'a filling'),
            ('Ezek', 'Ezek.44.13', 30, 'πλανήσει', 'πλάνησις', 'noun', 'a delusion'),
            ('Ezek', 'Ezek.48.11', 17, 'πλανήσει', 'πλάνησις', 'noun', 'a delusion'),
            ('Dan', 'Dan.1.4', 10, 'ὄψει', 'ὄψις', 'noun', 'appearance'),
            ('Dan', 'Dan.5.2', 6, 'γεύσει', 'γεῦσις', 'noun', 'tasting'),
            ('Dan', 'Dan.7.15', 6, 'ἕξει', 'ἕξις', 'noun', 'habit/practice'),
            ('Dan', 'Dan.7.24', 22, 'ταπεινώσει', 'ταπεινόω', 'verb', 'to humble'),
            ('Dan', 'Dan.9.26', 34, 'τάξει', 'τάσσω', 'verb', 'to appoint'),
            ('Dan', 'Dan.10.3', 19, 'πληρώσεως', 'πλήρωσις', 'noun', 'a filling'),
            ('Dan', 'Dan.11.13', 27, 'ὑπάρξει', 'ὕπαρξις', 'noun', 'property'),
            ('Dan', 'Dan.11.17', 1, 'τάξει', 'τάσσω', 'verb', 'to appoint'),
            ('Dan', 'Dan.11.18', 12, 'καταπαύσει', 'καταπαύω', 'verb', 'to keep from'),
            ('Dan', 'Dan.11.28', 7, 'ὑπάρξει', 'ὕπαρξις', 'noun', 'property'),
            ('Dan', 'Dan.14.11', 19, 'κεράσας', 'κεράννυμι', 'verb', 'to mix'),
            ('Hos', 'Hos.1.1', 8, 'Βεηρεὶ', 'Βεηρεί', 'proper noun', 'beeri'),
            ('Hos', 'Hos.3.4', 18, 'θυσιαστηρ', 'θυσιαστήριον', 'noun', 'altar'),
            ('Hos', 'Hos.3.4', 19, 'ίου', 'θυσιαστήριον', 'noun', 'altar'),
            ('Hos', 'Hos.4.15', 17, 'Ὦν', 'Ὤν', 'proper noun', 'on'),
            ('Hos', 'Hos.5.1', 24, 'Σκοπιᾷ', 'Σκοπιά', 'proper noun', 'scopia'),
            ('Hos', 'Hos.8.13', 17, 'ἐκδικήσει', 'ἐκδικέω', 'verb', 'avenge'),
            ('Hos', 'Hos.9.6', 10, 'Μέμφις', 'Μέμφις', 'proper noun', 'memphis'),
            ('Hos', 'Hos.9.9', 9, 'ἐκδικήσει', 'ἐκδικέω', 'verb', 'avenge'),
            ('Hos', 'Hos.10.1', 1, 'εὐκηματοῦσα', 'εὐκληματέω', 'verb', 'vine'),
            ('Hos', 'Hos.10.14', 14, 'ἄρχεν', 'ἄρχων', 'noun', 'ruler'),
            ('Hos', 'Hos.14.6', 15, 'Λίβανος', 'Λίβανος', 'proper noun', 'lebanon'),
            ('Joel', 'Joel.1.16', 5, 'ἐξωλθρεύθη', 'ἐξολεθρεύω', 'verb', 'destroy'),
            ('Joel', 'Joel.2.7', 1, 'μαχηταὶ', 'μαχητής', 'noun', 'warrior'),
            ('Amos', 'Amos.2.4', 14, 'ἀποστραφήσουμαι', 'ἀποστρέφω', 'verb', 'turn'),
            ('Amos', 'Amos.4.9', 3, 'πυρώσει', 'πύρωσις', 'noun', 'burn'),
            ('Amos', 'Amos.6.3', 10, 'ψευδῶν', 'ψευδής', 'adjective', 'false'),
            ('Amos', 'Amos.6.6', 8, 'μῦρα', 'μύρον', 'noun', 'ointment'),
            ('Amos', 'Amos.6.11', 16, 'ῥάγμασιν', 'ῥάγμα', 'noun', 'rent'),
            ('Amos', 'Amos.8.3', 20, 'σιωπήν', 'σιωπή', 'noun', 'silence'),
            ('Amos', 'Amos.8.5', 4, 'μὴν', 'μήν', 'noun', 'month'),
            ('Amos', 'Amos.8.10', 10, 'ᾠδὰς', 'ᾠδή', 'noun', 'song'),
            ('Amos', 'Amos.9.7', 25, 'Σύρους', 'Σύρος', 'proper noun', 'syrian'),
            ('Obad', 'Obad.1.1', 1, 'Ὀβδίου', 'Ὀβδίας', 'proper noun', 'obadiah'),
            ('Obad', 'Obad.1.12', 2, 'ἐπίδῃς', 'ἐφοράω', 'verb', 'inspect'),
            ('Obad', 'Obad.1.20', 24, 'ναγέβ', 'ναγέβ', 'noun', 'negev'),
            ('Jonah', 'Jonah.1.1', 5, 'Ἰωνᾶν', 'Ἰωνᾶς', 'proper noun', 'jonah'),
            ('Jonah', 'Jonah.1.5', 32, 'κοίλην', 'κοῖλος', 'adjective', 'hollow'),
            ('Jonah', 'Jonah.2.1', 7, 'Ἰωνᾶν', 'Ἰωνᾶς', 'proper noun', 'jonah'),
            ('Mic', 'Mic.1.1', 8, 'Μωρασθεὶ', 'Μωρασθεί', 'proper noun', 'moresheth'),
            ('Mic', 'Mic.4.10', 15, 'κατασκηνώσεις', 'κατασκηνόω', 'verb', 'dwell'),
            ('Mic', 'Mic.6.15', 7, 'πιέσεις', 'πιέζω', 'verb', 'press'),
            ('Mic', 'Mic.7.2', 21, 'ἐκθλιβῇ', 'ἐκθλιβή', 'noun', 'affliction'),
            ('Mic', 'Mic.7.10', 10, 'ροῦ', 'ποῦ', 'adverb', 'where'),
            ('Mic', 'Mic.7.19', 4, 'καταδύσει', 'καταδύω', 'verb', 'sink'),
            ('Isa', 'Isa.1.14', 17, 'ἀνήσω', 'ἀνίημι', 'verb', 'let go'),
            ('Isa', 'Isa.2.9', 9, 'ἀνήσω', 'ἀνίημι', 'verb', 'let go'),
            ('Isa', 'Isa.5.6', 1, 'ἀνήσω', 'ἀνίημι', 'verb', 'let go'),
            ('Isa', 'Isa.46.4', 15, 'ἀνήσω', 'ἀνίημι', 'verb', 'let go'),
            ('Isa', 'Isa.62.1', 8, 'ἀνήσω', 'ἀνίημι', 'verb', 'let go'),
            ('Jer', 'Jer.15.6', 17, 'ἀνήσω', 'ἀνίημι', 'verb', 'let go'),
            ('Jer', 'Jer.27.7', 11, 'ἀνῶμεν', 'ἀνίημι', 'verb', 'let go'),
            ('Isa', 'Isa.3.8', 1, 'ἀνεῖται', 'ἀνίημι', 'verb', 'let go'),
            ('Isa', 'Isa.33.14', 0, 'Ἀπέστησαν', 'ἀφίστημι', 'verb', 'to leave'),
            ('Isa', 'Isa.59.14', 1, 'ἀπεστήσαμεν', 'ἀφίστημι', 'verb', 'to leave'),
            ('Jer', 'Jer.3.14', 2, 'ἀφεστηκότες', 'ἀφίστημι', 'verb', 'to leave'),
            ('Jer', 'Jer.17.13', 8, 'ἀφεστηκότες', 'ἀφίστημι', 'verb', 'to leave'),
            ('Jer', 'Jer.16.5', 18, 'ἀφέστακα', 'ἀφίστημι', 'verb', 'to leave'),
            ('Isa', 'Isa.37.4', 25, 'δεηθήσῃ', 'δέομαι', 'verb', 'to pray'),
            ('Jer', 'Jer.33.19', 15, 'ἐδεήθησαν', 'δέομαι', 'verb', 'to pray'),
            ('Bar', 'Bar.2.8', 2, 'ἐδεήθημεν', 'δέομαι', 'verb', 'to pray'),
            ('Isa', 'Isa.49.22', 20, 'ἄξουσι', 'ἄγω', 'verb', 'to bring'),
            ('Isa', 'Isa.66.20', 1, 'ἄξουσι', 'ἄγω', 'verb', 'to bring'),
            ('Jer', 'Jer.20.5', 25, 'ἄξουσιν', 'ἄγω', 'verb', 'to bring'),
            ('Isa', 'Isa.1.5', 2, 'πληγῆτε', 'πλήσσω', 'verb', 'to strike'),
            ('Jer', 'Jer.22.3', 24, 'ἀσεβεῖτε', 'ἀσεβέω', 'verb', 'be ungodly'),
            ('Bar', 'Bar.5.2', 8, 'ἐπίθου', 'ἐπιτίθημι', 'verb', 'lay on'),
            ('Isa', 'Isa.63.17', 1, 'ἐπλάνησας', 'πλανάω', 'verb', 'lead astray'),
            ('Isa', 'Isa.40.12', 14, 'δρακί', 'δράξ', 'noun', 'handful'),
            ('Jer', 'Jer.27.8', 13, 'δράκοντες', 'δράκων', 'noun', 'dragon'),
            ('Lam', 'Lam.4.3', 3, 'δράκοντες', 'δράκων', 'noun', 'dragon'),
            ('Exo', 'Exo.7.12', 8, 'δράκοντες', 'δράκων', 'noun', 'dragon'),
            ('Esth', 'Esth.1.1', 77, 'δράκοντες', 'δράκων', 'noun', 'dragon'),
            ('Esth', 'Esth.10.3', 80, 'δράκοντες', 'δράκων', 'noun', 'dragon'),
            ('Ps', 'Ps.148.7', 6, 'δράκοντες', 'δράκων', 'noun', 'dragon'),
            ('Isa', 'Isa.16.6', 8, 'ἐξῇρα', 'ἐξαίρω', 'verb', 'to expel'),
            ('Isa', 'Isa.38.9', 6, 'ἘΜΑΛΑΚΙΣΘΗ', 'μαλακίζομαι', 'verb', 'be infirm'),
            ('Isa', 'Isa.38.15', 1, 'ἀφείλατό', 'ἀφαιρέω', 'verb', 'to remove'),
            ('Isa', 'Isa.50.7', 15, 'στερεὰν', 'στερεός', 'adjective', 'strong'),
            ('Isa', 'Isa.51.1', 13, 'στερεὰν', 'στερεός', 'adjective', 'strong'),
            ('Exo', 'Exo.38.14', 0, 'στερεὰν', 'στερεός', 'adjective', 'strong'),
            ('Isa', 'Isa.50.8', 3, 'δικαιώσας', 'δικαιόω', 'verb', 'to justify'),
            ('Jer', 'Jer.8.15', 0, 'Συνήχθημεν', 'συνάγω', 'verb', 'to assemble'),
            ('Jer', 'Jer.16.18', 2, 'διπλὰς', 'διπλοῦς', 'adjective', 'double'),
            ('Jer', 'Jer.27.24', 8, 'ἁλώσῃ', 'ἁλίσκομαι', 'verb', 'captured'),
            ('Jer', 'Jer.30.17', 2, 'ἈΜΜΩΝ', 'Ἀμμών', 'proper noun', 'ammon'),
            ('Jer', 'Jer.31.9', 6, 'ἁφθήσεται', 'ἅπτω', 'verb', 'to touch'),
            ('Jer', 'Jer.52.7', 42, 'ἄραβα', 'Ἄραβα', 'proper noun', 'arabah'),
            ('Lam', 'Lam.2.7', 1, 'Ἀπώσατο', 'ἀπωθέω', 'verb', 'reject'),
            ('Isa', 'Isa.29.15', 8, 'Κυπίυο', 'κύριος', 'noun', 'lord'),
            ('Isa', 'Isa.10.17', 5, 'Ἰσρὴλ', 'Ἰσραήλ', 'proper noun', 'israel'),
            ('Isa', 'Isa.9.16', 20, 'πάντε', 'πᾶς', 'adjective', 'all'),
            ('Isa', 'Isa.59.5', 15, 'οὔριον', 'οὔριος', 'adjective', 'addled egg'),
            ('Ezek', 'Ezek.10.2', 22, 'δράκας', 'δράξ', 'noun', 'handful'),
            ('Ezek', 'Ezek.13.19', 8, 'δρακὸς', 'δράξ', 'noun', 'handful'),
            ('Lev', 'Lev.2.2', 14, 'δράκα', 'δράξ', 'noun', 'handful'),
            ('Lev', 'Lev.5.12', 14, 'δράκα', 'δράξ', 'noun', 'handful'),
            ('Eccl', 'Eccl.4.6', 2, 'δρακὸς', 'δράξ', 'noun', 'handful'),
            ('Dan', 'Dan.6.12', 11, 'δεόμενον', 'δέομαι', 'verb', 'pray'),
            ('Job', 'Job.8.5', 6, 'δεόμενος', 'δέομαι', 'verb', 'pray'),
            ('Sir', 'Sir.4.5', 1, 'δεομένου', 'δέομαι', 'verb', 'pray'),
            ('Wis', 'Wis.16.25', 15, 'δεομένων', 'δέομαι', 'verb', 'pray'),
            ('Hos', 'Hos.12.5', 8, 'ἐδεήθησάν', 'δέομαι', 'verb', 'pray'),
            ('Amos', 'Amos.2.9', 2, 'ἐξῇρα', 'ἐξαίρω', 'verb', 'expel'),
            ("Nah", "Nah.1.1", 4, "Ναοὺμ", "Ναούμ", "proper noun", "nahum"),
            ("Nah", "Nah.1.9", 9, "ἐκδικήσει", "ἐκδικέω", "verb", "avenge"),
            ("Nah", "Nah.2.1", 29, "παλαίωσιν", "παλαίωσις", "noun", "decay"),
            ("Nah", "Nah.3.11", 8, "ζητήσεις", "ζητέω", "verb", "seek"),
            ("Hab", "Hab.1.8", 3, "παρδάλεις", "πάρδαλις", "noun", "leopard"),
            ("Hab", "Hab.1.12", 17, "τέταχας", "τάσσω", "verb", "appoint"),
            ("Hab", "Hab.3.1", 1, "ἈΜΒΑΚΟΥΜ", "Ἀμβακούμ", "proper noun", "habakkuk"),
            ("Hab", "Hab.3.2", 12, "ἐξέστην", "ἐξίστημι", "verb", "amaze"),
            ("Hab", "Hab.3.19", 6, "τάξει", "τάσσω", "verb", "appoint"),
            ("Zeph", "Zeph.1.2", 0, "Ἐκλείψει", "ἐκλείπω", "verb", "fail"),
            ("Zeph", "Zeph.3.5", 27, "ἀπαιτήσει", "ἀπαίτησις", "noun", "exaction"),
            ("Zeph", "Zeph.3.8", 19, "εἰσδέκασθαι", "εἰσδέχομαι", "verb", "receive"),
            ("Zeph", "Zeph.3.17", 19, "ἀγαπήσει", "ἀγάπησις", "noun", "affection"),
            ("Zeph", "Zeph.3.17", 26, "τέρψει", "τέρψις", "noun", "delight"),
            ("Hag", "Hag.1.1", 10, "μηνὶ", "μήν", "noun", "month"),
            ("Hag", "Hag.1.1", 15, "μηνὸς", "μήν", "noun", "month"),
            ("Hag", "Hag.2.7", 13, "πλήσω", "πίμπλημι", "verb", "fill"),
            ("Zech", "Zech.1.7", 10, "μὴν", "μήν", "noun", "month"),
            ("Zech", "Zech.2.12", 23, "κόρης", "κόρη", "noun", "pupil"),
            ("Zech", "Zech.3.2", 10, "διάβολε", "διάβολος", "adjective", "devil"),
            ("Zech", "Zech.11.1", 2, "Λίβανος", "Λίβανος", "proper noun", "lebanon"),
            ("Zech", "Zech.14.10", 8, "Γαβὲ", "Γαβέ", "proper noun", "geba"),
            ("Zech", "Zech.10.3", 26, "τάξει", "τάσσω", "verb", "appoint"),
            ("Zech", "Zech.12.4", 17, "παραφρονήσει", "παραφρόνησις", "noun", "madness"),
            ("Zech", "Zech.13.6", 15, "ἐπλήγην", "πλήσσω", "verb", "strike"),
            ("Mal", "Mal.1.9", 9, "δεήθητε", "δέομαι", "verb", "pray"),
            ("Lam", "Lam.3.4", 0, "ἐπαλαίωσε", "παλαιόω", "verb", "make old"),
            ("Isa", "Isa.65.22", 33, "παλαιώσουσιν", "παλαιόω", "verb", "make old"),
            ("Job", "Job.32.15", 4, "ἐπαλαίωσαν", "παλαιόω", "verb", "make old"),
            ("Dan", "Dan.7.25", 10, "παλαιώσει", "παλαιόω", "verb", "make old"),
            ("Hos", "Hos.4.6", 11, "ἀπώσω", "ἀπωθέω", "verb", "reject"),
            ("Hos", "Hos.4.6", 13, "ἀπώσομαί", "ἀπωθέω", "verb", "reject"),
            ("Hos", "Hos.9.17", 0, "Ἀπώσεται", "ἀπωθέω", "verb", "reject"),
            ("Mic", "Mic.2.6", 9, "ἀπώσεται", "ἀπωθέω", "verb", "reject"),
            ("Ezek", "Ezek.5.6", 23, "ἀπώσαντο", "ἀπωθέω", "verb", "reject"),
            ("Ezek", "Ezek.20.13", 22, "ἀπώσαντο", "ἀπωθέω", "verb", "reject"),
            ("Ezek", "Ezek.20.16", 5, "ἀπώσαντο", "ἀπωθέω", "verb", "reject"),
            ("Ezek", "Ezek.20.24", 11, "ἀπώσαντο", "ἀπωθέω", "verb", "reject"),
            ("Ezek", "Ezek.5.11", 19, "ἀπώσομαί", "ἀπωθέω", "verb", "reject"),
            ("Ezek", "Ezek.11.16", 6, "ἀπώσομαι", "ἀπωθέω", "verb", "reject"),
            ("Ezek", "Ezek.2.2", 12, "ἔστησέ", "ἵστημι", "verb", "stand"),
            ("Ezek", "Ezek.3.24", 6, "ἔστησέ", "ἵστημι", "verb", "stand"),
            ("Dan", "Dan.8.18", 18, "ἔστησέ", "ἵστημι", "verb", "stand"),
            ("Dan", "Dan.3.12", 32, "ἔστησας", "ἵστημι", "verb", "stand"),
            ("Dan", "Dan.3.18", 17, "ἔστησας", "ἵστημι", "verb", "stand"),
            ("Ezek", "Ezek.39.18", 0, "Κρέα", "κρέας", "noun", "flesh"),
            ("Ezek", "Ezek.36.33", 2, "ἀδωναῒ", "Ἀδωναΐ", "proper noun", "adonai"),
            ("Ezek", "Ezek.36.37", 2, "ἀδωναῒ", "Ἀδωναΐ", "proper noun", "adonai"),
            ("Ezek", "Ezek.20.23", 0, "Ἐξῇρα", "ἐξαίρω", "verb", "expel"),
            ("Amos", "Amos.1.3", 23, "ἐχούσας", "ἔχω", "verb", "have"),
            ("Amos", "Amos.1.13", 22, "ἐχούσας", "ἔχω", "verb", "have"),
            ("Hos", "Hos.4.2", 0, "Ἀρὰ", "ἀρά", "noun", "curse"),
            ("Zech", "Zech.5.3", 6, "ἀρὰ", "ἀρά", "noun", "curse"),
            ("Ezek", "Ezek.28.13", 11, "πᾶντα", "πᾶς", "adjective", "all"),
            ("Ezek", "Ezek.28.14", 8, "ἔθηκά", "τίθημι", "verb", "place"),
            ("Ezek", "Ezek.40.10", 17, "τρισί", "τρεῖς", "numeral", "three"),
            ("Dan", "Dan.3.3", 7, "τύραννοι", "τύραννος", "noun", "ruler"),
            ("Hab", "Hab.1.10", 6, "τύραννοι", "τύραννος", "noun", "ruler"),
            ("Nah", "Nah.1.14", 25, "ταχεῖς", "ταχύς", "adjective", "quick"),
            ("Zeph", "Zeph.1.14", 8, "ταχεῖα", "ταχύς", "adjective", "quick"),
            ("Jer", "Jer.31.16", 7, "ταχεῖα", "ταχύς", "adjective", "quick"),
            ("1Sam", "1Sam.12.22", 2, "ἀπώσεται", "ἀπωθέω", "verb", "reject"),
            ("Lam", "Lam.3.31", 5, "ἀπώσεται", "ἀπωθέω", "verb", "reject"),
            ("Lam", "Lam.5.22", 2, "ἀπώσω", "ἀπωθέω", "verb", "reject"),
            ("Ps", "Ps.42.2", 8, "ἀπώσω", "ἀπωθέω", "verb", "reject"),
            ("Ps", "Ps.43.10", 2, "ἀπώσω", "ἀπωθέω", "verb", "reject"),
            ("Ps", "Ps.59.3", 2, "ἀπώσω", "ἀπωθέω", "verb", "reject"),
            ("Ps", "Ps.88.39", 2, "ἀπώσω", "ἀπωθέω", "verb", "reject"),
            ("Ps", "Ps.76.8", 4, "ἀπώσεται", "ἀπωθέω", "verb", "reject"),
            ("Ps", "Ps.93.14", 2, "ἀπώσεται", "ἀπωθέω", "verb", "reject"),
            ("Ps", "Ps.94.4", 2, "ἀπώσεται", "ἀπωθέω", "verb", "reject"),
            ("Isa", "Isa.37.19", 20, "ἀπώσαντο", "ἀπωθέω", "verb", "reject"),
            ("Jer", "Jer.6.19", 24, "ἀπώσαντο", "ἀπωθέω", "verb", "reject"),
            ("Gen", "Gen.21.29", 14, "ἔστησας", "ἵστημι", "verb", "stand"),
            ("Neh", "Neh.6.7", 4, "ἔστησας", "ἵστημι", "verb", "stand"),
            ("Neh", "Neh.9.8", 34, "ἔστησας", "ἵστημι", "verb", "stand"),
            ("Ps", "Ps.30.9", 7, "ἔστησας", "ἵστημι", "verb", "stand"),
            ("Bar", "Bar.2.24", 11, "ἔστησας", "ἵστημι", "verb", "stand"),
            ("2Kgs", "2Kgs.8.12", 41, "ἐχούσας", "ἔχω", "verb", "have"),
            ("2Kgs", "2Kgs.15.16", 28, "ἐχούσας", "ἔχω", "verb", "have"),
            ("Bar", "Bar.1.20", 8, "ἀρὰ", "ἀρά", "noun", "curse"),
            ("Gen", "Gen.26.28", 13, "ἀρὰ", "ἀρά", "noun", "curse"),
            ("Isa", "Isa.24.6", 1, "ἀρὰ", "ἀρά", "noun", "curse"),
            ("Prov", "Prov.26.2", 6, "ἀρὰ", "ἀρά", "noun", "curse"),
            ("Esth", "Esth.9.3", 7, "τύραννοι", "τύραννος", "noun", "ruler"),
            ("Prov", "Prov.8.16", 5, "τύραννοι", "τύραννος", "noun", "ruler"),
            ("Sir", "Sir.11.5", 1, "τύραννοι", "τύραννος", "noun", "ruler"),
            ("Wis", "Wis.6.9", 4, "τύραννοι", "τύραννος", "noun", "ruler"),
            ("Wis", "Wis.6.21", 7, "τύραννοι", "τύραννος", "noun", "ruler"),
            ("Wis", "Wis.8.15", 3, "τύραννοι", "τύραννος", "noun", "ruler"),
            ("1Macc", "1Macc.4.52", 14, "μὴν", "μήν", "noun", "month"),
            ("1Macc", "1Macc.16.14", 38, "μὴν", "μήν", "noun", "month"),
            ("1Macc", "1Macc.6.34", 7, "μόρων", "μόρον", "noun", "mulberry"),
            ("1Macc", "1Macc.8.8", 7, "Αυδίαν", "Λυδία", "proper noun", "lydia"),
            ("1Macc", "1Macc.8.17", 17, "Ῥώμην", "Ῥώμη", "proper noun", "rome"),
            ("1Macc", "1Macc.9.69", 1, "ὠργίσθηθυμῷ", "ὀργίζω", "verb", "anger"),
            ("1Macc", "1Macc.10.33", 2, "φυχὴν", "ψυχή", "noun", "soul"),
            ("1Macc", "1Macc.11.7", 11, "Ἐλευθέρου", "Ἐλεύθερος", "proper noun", "eleutherus"),
            ("1Macc", "1Macc.11.34", 12, "Ἀφαίρεμα", "Ἀφαίρεμα", "proper noun", "aphairema"),
            ("1Macc", "1Macc.12.11", 26, "δέον", "δεῖ", "verb", "necessary"),
            ("1Macc", "1Macc.12.38", 7, "Σεφήλᾳ", "Σεφήλα", "proper noun", "shephelah"),
            ("1Macc", "1Macc.13.21", 13, "προὺς", "πρός", "preposition", "to"),
            ("1Macc", "1Macc.13.27", 19, "ξεστῷ", "ξεστός", "adjective", "polished"),
            ("1Macc", "1Macc.15.10", 23, "τσὺς", "ὁ", "article", "the"),
            ("1Macc", "1Macc.15.11", 10, "Δωρᾶ", "Δωρά", "proper noun", "dor"),
            ("1Macc", "1Macc.15.23", 11, "Δῆλον", "Δῆλος", "proper noun", "delos"),
            ("2Macc", "2Macc.2.9", 11, "τελειώσεως", "τελείωσις", "noun", "perfection"),
            ("2Macc", "2Macc.3.39", 18, "κακώσει", "κάκωσις", "noun", "oppression"),
            ("2Macc", "2Macc.6.12", 25, "εὖναι", "εἰμί", "verb", "be"),
            ("2Macc", "2Macc.7.1", 7, "μητρὸν", "μήτηρ", "noun", "mother"),
            ("2Macc", "2Macc.7.23", 30, "αὐτοῦνόμους", "νόμος", "noun", "law"),
            ("2Macc", "2Macc.8.9", 22, "Ἰουδαίως", "Ἰουδαῖος", "proper noun", "jew"),
            ("2Macc", "2Macc.8.13", 1, "δει", "δειλανδρέω", "verb", "coward"),
            ("2Macc", "2Macc.8.13", 2, "λανδροῦντες", "δειλανδρέω", "verb", "coward"),
            ("2Macc", "2Macc.8.33", 25, "ἐκομίσαντομισθόν", "κομίζω", "verb", "repaid"),
            ("2Macc", "2Macc.9.28", 18, "μόρῳ", "μόρος", "noun", "death"),
            ("2Macc", "2Macc.10.12", 4, "Μάκρων", "Μάκρων", "proper noun", "macron"),
            ("2Macc", "2Macc.12.17", 9, "Χάρακα", "Χάραξ", "proper noun", "charax"),
            ("2Macc", "2Macc.15.38", 7, "συντάξει", "σύνταξις", "noun", "a rate"),
            ("2Macc", "2Macc.15.39", 36, "συντάξει", "σύνταξις", "noun", "a rate"),
            ("1Macc", "1Macc.1.4", 11, "τυράννων", "τύραννος", "noun", "ruler"),
            ("1Macc", "1Macc.11.29", 12, "ἐχούσας", "ἔχω", "verb", "have"),
            ("2Macc", "2Macc.4.25", 14, "ὠμοῦ", "ὠμός", "adjective", "cruel"),
            ("2Macc", "2Macc.5.8", 11, "τύραννον", "τύραννος", "noun", "ruler"),
            ("2Macc", "2Macc.6.21", 11, "παλαιῶν", "παλαιός", "adjective", "old"),
            ("2Macc", "2Macc.7.27", 5, "ὠμὸν", "ὠμός", "adjective", "cruel"),
            ("2Macc", "2Macc.7.27", 6, "τύραννον", "τύραννος", "noun", "ruler"),
            ("1Kgs", "1Kgs.1.10", 8, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("1Macc", "1Macc.1.10", 6, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.1.10", 9, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.1.16", 5, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.1.20", 2, "Ἀντιόχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.1.41", 4, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.2.37", 16, "ἀκρίτως", "ἀκρίτως", "adverb", "without trial"),
            ("1Macc", "1Macc.3.10", 2, "Ἀπολλώνιος", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("1Macc", "1Macc.3.12", 8, "Ἀπολλωνίου", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("1Macc", "1Macc.3.27", 3, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.3.29", 11, "φορολόγοι", "φορολόγος", "noun", "tribute-gatherer"),
            ("1Macc", "1Macc.3.33", 2, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.3.38", 11, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("1Macc", "1Macc.3.58", 8, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("1Macc", "1Macc.4.7", 8, "κυκλοῦσαν", "κυκλόω", "verb", "surround"),
            ("1Macc", "1Macc.6.1", 3, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.6.10", 18, "συμπέπτωκα", "συμπίπτω", "verb", "be downcast"),
            ("1Macc", "1Macc.6.15", 14, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.6.16", 3, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.6.17", 10, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.6.20", 8, "πεντηκοστοῦ", "πεντηκοστός", "adjective", "fiftieth"),
            ("1Macc", "1Macc.6.40", 1, "ἐξετάθη", "ἐκτείνω", "verb", "stretch out"),
            ("1Macc", "1Macc.6.55", 9, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.6.55", 13, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.7.1", 3, "πεντηκοστοῦ", "πεντηκοστός", "adjective", "fiftieth"),
            ("1Macc", "1Macc.7.2", 13, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.8.6", 1, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.9.3", 9, "πεντηκοστοῦ", "πεντηκοστός", "adjective", "fiftieth"),
            ("1Macc", "1Macc.10.1", 10, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.10.69", 3, "Ἀπολλώνιον", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("1Macc", "1Macc.10.74", 6, "Ἀπολλωνίου", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("1Macc", "1Macc.10.75", 12, "Ἀπολλωνίου", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("1Macc", "1Macc.10.77", 2, "Ἀπολλώνιος", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("1Macc", "1Macc.10.79", 2, "Ἀπολλώνιος", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("1Macc", "1Macc.11.23", 18, "κινδύνῳ", "κίνδυνος", "noun", "danger"),
            ("1Macc", "1Macc.11.35", 13, "τελῶν", "τέλος", "noun", "goal"),
            ("1Macc", "1Macc.11.37", 19, "ἐπισήμῳ", "ἐπίσημος", "adjective", "notable"),
            ("1Macc", "1Macc.11.39", 26, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.11.44", 5, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("1Macc", "1Macc.11.54", 6, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.11.57", 2, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.12.16", 3, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.12.39", 14, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.13.31", 6, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.13.37", 6, "βαΐνην", "βάϊνος", "adjective", "of palm"),
            ("1Macc", "1Macc.13.42", 18, "στρατηγοῦ", "στρατηγός", "noun", "officer/magistrate"),
            ("1Macc", "1Macc.14.22", 13, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.14.29", 24, "κινδύνῳ", "κίνδυνος", "noun", "danger"),
            ("1Macc", "1Macc.14.48", 18, "ἐπισήμῳ", "ἐπίσημος", "adjective", "notable"),
            ("1Macc", "1Macc.15.1", 3, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.15.2", 7, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.15.9", 19, "φανερὰν", "φανερός", "adjective", "clear"),
            ("1Macc", "1Macc.15.10", 7, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.15.10", 19, "δυνάσεις", "δύναμις", "noun", "strength"),
            ("1Macc", "1Macc.15.11", 3, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.15.13", 2, "Ἀντιοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.15.25", 0, "Αντιόχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("1Macc", "1Macc.15.33", 25, "ἀκρίτως", "ἀκρίτως", "adverb", "without trial"),
            ("2Chr", "2Chr.23.20", 6, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("2Chr", "2Chr.25.5", 37, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("2Chr", "2Chr.25.6", 6, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("2Kgs", "2Kgs.24.14", 10, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("2Macc", "2Macc.1.14", 10, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.1.15", 21, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.1.20", 8, "ἀποσταλεὶς", "ἀποστέλλω", "verb", "send"),
            ("2Macc", "2Macc.2.20", 4, "Ἀντιοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.3.5", 8, "Ἀπολλώνιον", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("2Macc", "2Macc.3.6", 15, "διαφόρων", "διάφορον", "noun", "money"),
            ("2Macc", "2Macc.3.7", 3, "Ἀπολλώνιος", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("2Macc", "2Macc.3.8", 6, "παρείαν", "πορεία", "noun", "journey"),
            ("2Macc", "2Macc.4.4", 8, "Ἀπολλώνιον", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("2Macc", "2Macc.4.7", 9, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.4.21", 4, "Ἀπολλωνίου", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("2Macc", "2Macc.4.21", 15, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.4.37", 3, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.5.1", 9, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.5.3", 24, "κόσμων", "κόσμος", "noun", "world"),
            ("2Macc", "2Macc.5.5", 8, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.5.17", 5, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.5.21", 2, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.5.23", 15, "ἀπεχθῆ", "ἀπεχθής", "adjective", "hostile"),
            ("2Macc", "2Macc.5.24", 4, "Ἀπολλώνιον", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("2Macc", "2Macc.6.28", 5, "καταλελοιπὼς", "καταλείπω", "verb", "leave behind"),
            ("2Macc", "2Macc.7.14", 1, "γεννόμενος", "γίνομαι", "verb", "become"),
            ("2Macc", "2Macc.7.24", 2, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.9.1", 6, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.9.2", 16, "πληθῶν", "πλῆθος", "noun", "multitude"),
            ("2Macc", "2Macc.9.2", 28, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.9.8", 28, "φανερὰν", "φανερός", "adjective", "clear"),
            ("2Macc", "2Macc.9.19", 15, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.9.25", 21, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.9.27", 9, "προαιρέσει", "προαίρεσις", "noun", "a resolve"),
            ("2Macc", "2Macc.9.29", 13, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.10.8", 3, "κοινοῦ", "κοινός", "adjective", "common: unsanctified"),
            ("2Macc", "2Macc.10.9", 4, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.10.10", 6, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.10.13", 23, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.10.28", 9, "ἔγγυον", "ἔγγυος", "adjective", "guarantor"),
            ("2Macc", "2Macc.10.36", 18, "βλασφήμους", "βλάσφημος", "adjective", "blasphemous"),
            ("2Macc", "2Macc.10.38", 6, "ἐξομολογήσεων", "ἐξομολόγησις", "noun", "acknowledgment"),
            ("2Macc", "2Macc.11.22", 8, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.11.27", 11, "Ἀντίοχος", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.12.2", 7, "Ἀπολλώνιος", "Ἀπολλώνιος", "proper noun", "apollonius"),
            ("2Macc", "2Macc.12.2", 25, "εὐσταθεῖς", "εὐσταθής", "adjective", "stable"),
            ("2Macc", "2Macc.12.9", 14, "αὐγὰς", "αὐγή", "noun", "daybreak"),
            ("2Macc", "2Macc.12.11", 18, "Νομάδες", "νομάς", "adjective", "nomadic"),
            ("2Macc", "2Macc.13.1", 13, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.13.3", 11, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.13.4", 9, "Ἀντιόχου", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.14.2", 4, "Ἀντίοχον", "Ἀντίοχος", "proper noun", "antiochus"),
            ("2Macc", "2Macc.14.18", 18, "ἀγῶσιν", "ἀγών", "noun", "fight"),
            ("2Macc", "2Macc.14.40", 6, "συμφοράν", "συμφορά", "noun", "calamity"),
            ("2Macc", "2Macc.14.41", 2, "πληθῶν", "πλῆθος", "noun", "multitude"),
            ("2Macc", "2Macc.15.18", 17, "ἀγὼν", "ἀγών", "noun", "fight"),
            ("2Macc", "2Macc.15.21", 5, "πληθῶν", "πλῆθος", "noun", "multitude"),
            ("2Macc", "2Macc.15.33", 15, "ἐπίχειρα", "ἐπίχειρον", "noun", "forearm"),
            ("2Macc", "2Macc.15.36", 4, "κοινοῦ", "κοινός", "adjective", "common: unsanctified"),
            ("2Sam", "2Sam.2.7", 10, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Bar", "Bar.1.9", 16, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Exo", "Exo.17.9", 8, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Exo", "Exo.18.21", 9, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Exo", "Exo.18.25", 4, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Jer", "Jer.48.16", 21, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Jer", "Jer.50.6", 1, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Josh", "Josh.6.2", 19, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Josh", "Josh.8.3", 19, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Nah", "Nah.2.4", 6, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("Sir", "Sir.29.18", 11, "δυνατοὺς", "δυνατός", "adjective", "able"),
            ("1Macc", "1Macc.13.47", 1, "συνελύθη", "συλλύω", "verb", "appease"),
            ("2Macc", "2Macc.11.14", 2, "συλλύσεσθαι", "συλλύω", "verb", "appease"),
            ("2Macc", "2Macc.13.23", 22, "συνελύθη", "συλλύω", "verb", "appease"),
            ("2Macc", "2Macc.4.9", 26, "Ἀντιοχεῖς", "Ἀντιοχεύς", "proper noun", "antiochian"),
            ("2Macc", "2Macc.4.19", 7, "Ἀντιοχεῖς", "Ἀντιοχεύς", "proper noun", "antiochian"),
            ("1Macc", "1Macc.12.48", 8, "Πτολεμαεῖς", "Πτολεμαεύς", "proper noun", "citizen of ptolemais"),
            ("2Macc", "2Macc.13.25", 8, "Πτολεμαεῖς", "Πτολεμαεύς", "proper noun", "citizen of ptolemais"),
            ("Matt", "Matt.1.1", 3, "χριστοῦ", "χριστός", "adjective", "anointed"),
            ("Matt", "Matt.2.23", 15, "Ναζωραῖος", "Ναζωραῖος", "proper noun", "nazorean"),
            ("Matt", "Matt.3.7", 4, "Φαρισαίων", "Φαρισαῖος", "proper noun", "pharisee"),
            ("Matt", "Matt.3.7", 6, "Σαδδουκαίων", "Σαδδουκαῖος", "proper noun", "sadducee"),
            ("Matt", "Matt.6.11", 4, "ἐπιούσιον", "ἐπιούσιος", "adjective", "supersubstantial"),
            ("Matt", "Matt.16.18", 7, "Πέτρος", "Πέτρος", "proper noun", "peter"),
            ("Matt", "Matt.17.20", 6, "ὀλιγοπιστίαν", "ὀλιγοπιστία", "noun", "little faith"),
            ("Matt", "Matt.22.16", 8, "Ἡρῳδιανῶν", "Ἡρῳδιανοί", "proper noun", "herodians"),
            ("Matt", "Matt.27.46", 12, "ἠλὶ", "ἠλί", "interjection", "my god"),
            ("Mark", "Mark.1.24", 6, "Ναζαρηνέ", "Ναζαρηνός", "proper noun", "nazarene"),
            ("Mark", "Mark.7.11", 11, "Κορβᾶν", "Κορβᾶν", "noun", "corban"),
            ("Mark", "Mark.12.14", 32, "Καίσαρι", "Καῖσαρ", "proper noun", "caesar"),
            ("Mark", "Mark.15.1", 22, "Πιλάτῳ", "Πιλᾶτος", "proper noun", "pilate"),
            ("Luke", "Luke.1.28", 6, "κεχαριτωμένη", "χαριτόω", "verb", "grace"),
            ("Luke", "Luke.10.33", 0, "Σαμαρίτης", "Σαμαρίτης", "proper noun", "samaritan"),
            ("Luke", "Luke.11.3", 4, "ἐπιούσιον", "ἐπιούσιος", "adjective", "supersubstantial"),
            ("Luke", "Luke.13.1", 11, "Γαλιλαίων", "Γαλιλαῖος", "proper noun", "galilean"),
            ("Luke", "Luke.18.25", 6, "βελόνης", "βελόνη", "noun", "needle"),
            ("John", "John.1.1", 4, "λόγος", "λόγος", "noun", "word"),
            ("John", "John.4.9", 16, "Σαμαρίτιδος", "Σαμαρῖτις", "proper noun", "samaritan woman"),
            ("John", "John.11.48", 11, "Ῥωμαῖοι", "Ῥωμαῖος", "proper noun", "roman"),
            ("John", "John.14.16", 6, "παράκλητον", "παράκλητος", "noun", "advocate"),
            ("John", "John.18.33", 20, "Ἰουδαίων", "Ἰουδαῖος", "proper noun", "jew, judean"),
            ('Matt', 'Matt.5.32', 20, 'ἀπολελυμένην', 'ἀπολύω', 'verb', 'release'),
            ('Luke', 'Luke.16.18', 12, 'ἀπολελυμένην', 'ἀπολύω', 'verb', 'release'),
            ('John', 'John.3.22', 11, 'Ἰουδαίαν', 'Ἰουδαία', 'proper noun', 'judea'),
            ('John', 'John.4.30', 5, 'ἤρχοντο', 'ἔρχομαι', 'verb', 'come'),
            ('John', 'John.6.17', 4, 'ἤρχοντο', 'ἔρχομαι', 'verb', 'come'),
            ('John', 'John.8.2', 11, 'ἤρχετο', 'ἔρχομαι', 'verb', 'come'),
            ('Matt', 'Matt.27.32', 4, 'Κυρηναῖον', 'Κυρηναῖος', 'proper noun', 'cyrenian'),
            ('Mark', 'Mark.15.21', 5, 'Κυρηναῖον', 'Κυρηναῖος', 'proper noun', 'cyrenian'),
            ('Luke', 'Luke.23.26', 7, 'Κυρηναῖον', 'Κυρηναῖος', 'proper noun', 'cyrenian'),
            ('Matt', 'Matt.2.9', 21, 'οὗ', 'οὗ', 'adverb', 'where'),
            ('Luke', 'Luke.4.16', 4, 'οὗ', 'οὗ', 'adverb', 'where'),
            ('Acts', 'Acts.6.5', 10, 'Στέφανον', 'Στέφανος', 'proper noun', 'stephen'),
            ('Acts', 'Acts.14.23', 0, 'χειροτονήσαντες', 'χειροτονέω', 'verb', 'to appoint; ordain'),
            ('Acts', 'Acts.19.28', 11, 'Ἐφεσίων', 'Ἐφέσιος', 'proper noun', 'ephesian'),
            ('Acts', 'Acts.19.39', 3, 'περαιτέρω', 'περαιτέρω', 'adverb', 'further; beyond'),
            ('Rom', 'Rom.5.1', 0, 'Δικαιωθέντες', 'δικαιόω', 'verb', 'to justify'),
            ('Rom', 'Rom.16.9', 8, 'Στάχυν', 'Στάχυς', 'proper noun', 'stachys'),
            ('1Cor', '1Cor.1.11', 9, 'Χλόης', 'Χλόη', 'proper noun', 'chloe'),
            ('1Cor', '1Cor.14.16', 17, 'εὐχαριστίᾳ', 'εὐχαριστία', 'noun', 'thankfulness'),
            ('2Cor', '2Cor.13.13', 13, 'κοινωνία', 'κοινωνία', 'noun', 'participation'),
            ('Gal', 'Gal.1.14', 18, 'παραδόσεων', 'παράδοσις', 'noun', 'tradition'),
            ('Eph', 'Eph.5.32', 1, 'μυστήριον', 'μυστήριον', 'noun', 'mystery'),
            ('Phil', 'Phil.1.1', 17, 'ἐπισκόποις', 'ἐπίσκοπος', 'noun', 'overseer; bishop'),
            ('Phil', 'Phil.1.1', 19, 'διακόνοις', 'διάκονος', 'noun', 'servant'),
            ('Phil', 'Phil.4.3', 16, 'Κλήμεντος', 'Κλήμης', 'proper noun', 'clement'),
            ('Col', 'Col.1.2', 2, 'Κολοσσαῖς', 'Κολοσσαί', 'proper noun', 'colossae'),
            ('Col', 'Col.2.8', 15, 'παράδοσιν', 'παράδοσις', 'noun', 'tradition'),
            ('Acts', 'Acts.4.36', 14, 'Κύπριος', 'Κύπριος', 'proper noun', 'cypriot'),
            ('Acts', 'Acts.21.16', 15, 'Κυπρίῳ', 'Κύπριος', 'proper noun', 'cypriot'),
            ('Acts', 'Acts.16.9', 8, 'Μακεδών', 'Μακεδών', 'proper noun', 'macedonian'),
            ('2Cor', '2Cor.9.4', 6, 'Μακεδόνες', 'Μακεδών', 'proper noun', 'macedonian'),
            ('Acts', 'Acts.12.20', 3, 'Τυρίοις', 'Τύριος', 'proper noun', 'tyrian'),
            ('Acts', 'Acts.1.21', 0, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.3.21', 1, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.4.12', 22, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.5.29', 8, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.8.24', 5, 'Δεήθητε', 'δέομαι', 'verb', 'pray'),
            ('Acts', 'Acts.9.6', 13, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.9.16', 5, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.10.2', 16, 'δεόμενος', 'δέομαι', 'verb', 'pray'),
            ('Acts', 'Acts.14.22', 14, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.15.5', 12, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.16.30', 8, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.19.21', 25, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.19.36', 4, 'δέον', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.20.35', 6, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.23.11', 20, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.25.10', 12, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.25.24', 30, 'δεῖν', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.26.9', 11, 'δεῖν', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.27.24', 6, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Acts', 'Acts.27.26', 4, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Rom', 'Rom.1.10', 5, 'δεόμενος', 'δέομαι', 'verb', 'pray'),
            ('Rom', 'Rom.8.26', 14, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Rom', 'Rom.12.3', 17, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1Cor', '1Cor.8.2', 8, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1Cor', '1Cor.11.19', 0, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1Cor', '1Cor.15.25', 0, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1Cor', '1Cor.15.53', 0, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('2Cor', '2Cor.5.10', 5, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('2Cor', '2Cor.5.20', 10, 'δεόμεθα', 'δέομαι', 'verb', 'pray'),
            ('2Cor', '2Cor.11.30', 2, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('2Cor', '2Cor.12.1', 1, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Eph', 'Eph.6.20', 10, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Col', 'Col.4.4', 4, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Col', 'Col.4.6', 10, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Gal', 'Gal.4.3', 8, 'στοιχεῖα', 'στοιχεῖον', 'noun', 'principle'),
            ('2Cor', '2Cor.9.10', 19, 'γενήματα', 'γένημα', 'noun', 'produce'),
            ('Acts', 'Acts.27.12', 18, 'Φοίνικα', 'Φοῖνιξ', 'proper noun', 'phoenix'),
            ('Acts', 'Acts.20.28', 21, 'περιεποιήσατο', 'περιποιέομαι', 'verb', 'acquire'),
            ('1Thess', '1Thess.4.1', 17, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('2Thess', '2Thess.2.15', 7, 'παραδόσεις', 'παράδοσις', 'noun', 'tradition'),
            ('2Thess', '2Thess.3.7', 4, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1Tim', '1Tim.3.2', 0, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1Tim', '1Tim.3.2', 3, 'ἐπίσκοπον', 'ἐπίσκοπος', 'noun', 'bishop'),
            ('1Tim', '1Tim.3.7', 0, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1Tim', '1Tim.3.15', 6, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1Tim', '1Tim.5.13', 20, 'δέοντα', 'δεῖ', 'verb', 'necessary'),
            ('2Tim', '2Tim.2.6', 3, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('2Tim', '2Tim.2.24', 4, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('2Tim', '2Tim.4.13', 7, 'Κάρπῳ', 'Κάρπος', 'proper noun', 'carpus'),
            ('Titus', 'Titus.1.7', 0, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Titus', 'Titus.1.7', 3, 'ἐπίσκοπον', 'ἐπίσκοπος', 'noun', 'bishop'),
            ('Titus', 'Titus.1.11', 1, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Titus', 'Titus.1.11', 10, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Titus', 'Titus.3.13', 0, 'Ζηνᾶν', 'Ζηνᾶς', 'proper noun', 'zenas'),
            ('Phlm', 'Phlm.1.1', 8, 'Φιλήμονι', 'Φιλήμων', 'proper noun', 'philemon'),
            ('Heb', 'Heb.2.1', 2, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Heb', 'Heb.2.6', 2, 'πού', 'πού', 'adverb', 'somewhere'),
            ('Heb', 'Heb.5.6', 13, 'Μελχισέδεκ', 'Μελχισεδέκ', 'proper noun', 'melchizedek'),
            ('Heb', 'Heb.11.6', 7, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Jas', 'Jas.2.24', 4, 'δικαιοῦται', 'δικαιόω', 'verb', 'justify'),
            ('1Pet', '1Pet.1.6', 6, 'δέον', 'δεῖ', 'verb', 'necessary'),
            ('1Pet', '1Pet.5.1', 0, 'Πρεσβυτέρους', 'πρεσβύτερος', 'noun', 'presbyter'),
            ('2Pet', '2Pet.2.4', 11, 'ταρταρώσας', 'ταρταρόω', 'verb', 'tartarus'),
            ('2Pet', '2Pet.2.17', 5, 'ὁμίχλαι', 'ὁμίχλη', 'noun', 'mist'),
            ('2Pet', '2Pet.3.11', 5, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('1John', '1John.2.2', 2, 'ἱλασμός', 'ἱλασμός', 'noun', 'propitiation'),
            ('2John', '2John.1.1', 1, 'πρεσβύτερος', 'πρεσβύτερος', 'noun', 'presbyter'),
            ('3John', '3John.1.2', 5, 'εὐοδοῦσθαι', 'εὐοδόομαι', 'verb', 'prosper'),
            ('3John', '3John.1.2', 9, 'εὐοδοῦταί', 'εὐοδόομαι', 'verb', 'prosper'),
            ('Jude', 'Jude.1.11', 19, 'Κόρε', 'Κορέ', 'proper noun', 'korah'),
            ('Rev', 'Rev.1.1', 13, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Rev', 'Rev.1.8', 3, 'Ἄλφα', 'Ἄλφα', 'proper noun', 'alpha'),
            ('Rev', 'Rev.1.8', 6, 'Ὦ', 'Ὦ', 'proper noun', 'omega'),
            ('Rev', 'Rev.1.11', 15, 'Σμύρναν', 'Σμύρνα', 'proper noun', 'smyrna'),
            ('Rev', 'Rev.2.6', 8, 'Νικολαϊτῶν', 'Νικολαΐτης', 'proper noun', 'nicolaitan'),
            ('Rev', 'Rev.3.7', 17, 'κλεῖν', 'κλείς', 'noun', 'key'),
            ('Rev', 'Rev.4.1', 29, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Rev', 'Rev.10.11', 3, 'Δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Rev', 'Rev.11.5', 24, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Rev', 'Rev.17.10', 15, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Rev', 'Rev.20.3', 25, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Rev', 'Rev.22.6', 27, 'δεῖ', 'δεῖ', 'verb', 'necessary'),
            ('Heb', 'Heb.1.1', 0, 'Πολυμερῶς', 'πολυμερῶς', 'adverb', 'sundry'),
            ('Heb', 'Heb.12.1', 14, 'εὐπερίστατον', 'εὐπερίστατος', 'adjective', 'besetting'),
            ('Titus', 'Titus.2.7', 10, 'ἀφθορίαν', 'ἀφθορία', 'noun', 'incorruption'),
            ('1Pet', '1Pet.1.3', 16, 'ἀναγεννήσας', 'ἀναγεννάω', 'verb', 'regenerate'),
            ('1Pet', '1Pet.1.23', 0, 'ἀναγεγεννημένοι', 'ἀναγεννάω', 'verb', 'regenerate'),
            ('3John', '3John.1.4', 0, 'μειζοτέραν', 'μειζότερος', 'adjective', 'greater'),
            ('2Thess', '2Thess.3.6', 16, 'ἀτάκτως', 'ἀτάκτως', 'adverb', 'disorderly'),
            ('2Thess', '2Thess.3.11', 6, 'ἀτάκτως', 'ἀτάκτως', 'adverb', 'disorderly'),
            ('1Tim', '1Tim.4.7', 4, 'γραώδεις', 'γραώδης', 'adjective', 'old-womanish'),
            ('1Tim', '1Tim.2.9', 14, 'πλέγμασιν', 'πλέγμα', 'noun', 'plaited'),
            ('1Thess', '1Thess.5.23', 8, 'ὁλοτελεῖς', 'ὁλοτελής', 'adjective', 'entire'),
            ('Rev', 'Rev.4.6', 6, 'ὑαλίνη', 'ὑάλινος', 'adjective', 'glassy'),
            ('1Tim', '1Tim.3.3', 6, 'ἄμαχον', 'ἄμαχος', 'adjective', 'peaceable'),
            ('Titus', 'Titus.3.2', 2, 'ἀμάχους', 'ἄμαχος', 'adjective', 'peaceable'),
        ]
        for osis, vid, idx, exp_grc, exp_lemma, exp_pos, exp_prim_sub in verse_token_pins:
            word = books[osis][vid]["words"][idx]
            self.assertEqual(word["grc"], exp_grc, f"Unexpected token at {vid}:{idx}: {word}")
            self.assertEqual(word["lemma"], exp_lemma, f"Wrong lemma at {vid}:{idx}: {word}")
            self.assertEqual(word["pos"], exp_pos, f"Wrong POS at {vid}:{idx}: {word}")
            self.assertIn(exp_prim_sub, glosses[word["glossId"]]["primary"].lower())

        luke_17_37 = books["Luke"]["Luke.17.37"]
        self.assertTrue(
            luke_17_37["english"]["text"].startswith("They answering, say to him: Where, Lord? Who said to them:")
        )
        self.assertEqual(luke_17_37["words"][0]["grc"], "καὶ")
        self.assertTrue(books["Acts"]["Acts.7.56"]["english"]["text"].startswith("And he said: Behold, I see the heavens opened"))
        self.assertTrue(books["Acts"]["Acts.7.60"]["english"]["text"].startswith("And falling on his knees, he cried with a loud voice"))
        self.assertTrue(books["Acts"]["Acts.8.1"]["english"]["text"].startswith("And Saul was consenting to his death. And at that time"))
        self.assertEqual(books["Acts"]["Acts.14.7"]["english"]["text"], "and were there preaching the gospel.")
        self.assertEqual(books["Acts"]["Acts.14.28"]["english"]["text"], "And they abode no small time with the disciples.")
        self.assertTrue(books["2Cor"]["2Cor.1.24"]["english"]["text"].startswith("not because we exercise dominion over your faith:"))
        self.assertTrue(books["2Cor"]["2Cor.13.13"]["english"]["text"].startswith("The grace of our Lord Jesus Christ, and the charity of God"))
        self.assertTrue(books["1Thess"]["1Thess.4.12"]["english"]["text"].startswith("and that you walk honestly towards them that are without"))
        self.assertEqual(books["1Thess"]["1Thess.4.18"]["english"]["text"], "Wherefore, comfort ye one another with these words.")
        self.assertEqual(books["2Thess"]["2Thess.2.11"]["english"]["text"], "Therefore God shall send them the operation of error, to believe lying:")
        self.assertEqual(books["2Thess"]["2Thess.2.17"]["english"]["text"], "Exhort your hearts, and confirm you in every good work and word.")
        self.assertEqual(books["2Tim"]["2Tim.4.9"]["english"]["text"], "Make haste to come to me quickly.")
        self.assertTrue(books["2Tim"]["2Tim.4.10"]["english"]["text"].startswith("For Demas hath left me, loving this world"))
        self.assertTrue(books["Jas"]["Jas.4.12"]["english"]["text"].endswith("But who art thou that judgest thy neighbour?"))
        self.assertTrue(books["Jas"]["Jas.4.14"]["english"]["text"].startswith("Whereas you know not what shall be on the morrow. For what is your life?"))
        self.assertEqual(books["3John"]["3John.1.15"]["english"]["text"], "Peace be to thee. Our friends salute thee. Salute the friends by name.")
        self.assertTrue(books["Rev"]["Rev.20.8"]["english"]["text"].startswith("and shall go forth, and seduce the nations"))
        self.assertTrue(books["Rev"]["Rev.20.9"]["english"]["text"].startswith("And they came upon the breadth of the earth"))
        self.assertTrue(books["Rev"]["Rev.20.10"]["english"]["text"].startswith("and the devil, who seduced them, was cast into the pool of fire"))
        self.assertEqual(glosses["tbesg:G4181"]["primary"], 'in many parts, at sundry times')
        self.assertEqual(glosses["tbesg:G2139"]["primary"], 'easily besetting, closely surrounding')
        self.assertEqual(glosses["tbesg:G0090"]["primary"], 'incorruption, integrity')
        self.assertEqual(glosses["tbesg:G0313"]["primary"], 'to beget again, regenerate')
        self.assertEqual(glosses["tbesg:G3186"]["primary"], 'greater')
        self.assertEqual(glosses["tbesg:G0814"]["primary"], 'disorderly, out of order')
        self.assertEqual(glosses["tbesg:G1126"]["primary"], 'old-womanish, like old wives’ tales')
        self.assertEqual(glosses["tbesg:G4117"]["primary"], 'braid, plaited hair')
        self.assertEqual(glosses["tbesg:G3651"]["primary"], 'complete, whole, entire')
        self.assertEqual(glosses["tbesg:G5193"]["primary"], 'glassy, of glass')
        self.assertEqual(glosses["tbesg:G0269"]["primary"], 'peaceable')

        by_lemma = {g["lemma"]: g for g in glosses.values()}
        self.assertEqual(by_lemma["ἕνεκεν"]["pos"], "preposition")
        self.assertEqual(by_lemma["ἐντεῦθεν"]["pos"], "adverb")
        self.assertNotEqual(by_lemma["ὡς"]["pos"], "preposition")
        self.assertEqual(by_lemma["ὡς"]["pos"], "adverb")
        self.assertEqual(glosses["tbesg:G0763"]["primary"], "ungodliness")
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

        lex = json.loads((REPO / "vendor/lexicon/lexicon.json").read_text(encoding="utf-8"))
        for surf, entry in lex["token_analyses"].items():
            if not is_capitalized(surf):
                self.assertNotEqual(
                    entry["pos"],
                    "proper noun",
                    f"Lowercase token_analyses key {surf!r} tagged proper noun",
                )

        for osis, verses in books.items():
            for vid, verse in verses.items():
                for idx, w in enumerate(verse["words"]):
                    override_key = f"{vid}:{idx}"
                    if not is_capitalized(w["grc"]) and (override_key, w["grc"]) not in SOURCE_LOWERCASE_PROPER_OVERRIDES:
                        self.assertNotEqual(
                            w["pos"],
                            "proper noun",
                            f"Lowercase token {w['grc']!r} in {override_key} tagged proper noun",
                        )
                    sp = strip_diacritics(w["grc"])
                    if sp.endswith(("ειν", "σθαι")) and w["pos"] != "proper noun" and w["lemma"] not in NON_VERB_EIN_LEMMAS:
                        self.assertEqual(w["pos"], "verb", f"Infinitive-like token {w['grc']} in {vid} tagged {w['pos']!r}")

    def test_mid_verse_capitalized_non_proper_noun_guard(self):
        books = {osis: load_book_verses(osis) for osis, *_ in BOOKS}
        unexpected = []
        for osis, verses in books.items():
            for vid, verse in verses.items():
                greek_text = verse["greek"]
                matches = list(GREEK_TOKEN_RE.finditer(greek_text))
                self.assertEqual(len(matches), len(verse["words"]), f"Token/match count mismatch in {vid}")
                for idx, (match, word) in enumerate(zip(matches, verse["words"])):
                    if idx == 0 or not is_capitalized(word["grc"]) or word["pos"] == "proper noun":
                        continue
                    between = greek_text[matches[idx - 1].end() : match.start()]
                    if "." in between or ";" in between or "·" in between:
                        continue
                    if (
                        (word["lemma"], word["pos"]) not in ALLOWED_MID_VERSE_CAP_NON_PROPER
                        and f"{vid}:{idx}" not in ALLOWED_MID_VERSE_CAP_NON_PROPER_TOKENS
                    ):
                        unexpected.append(f"{vid}:{idx} {word['grc']} -> {word['lemma']} ({word['pos']})")
        self.assertEqual(
            unexpected,
            [],
            f"Unexpected mid-verse capitalized non-proper tokens ({len(unexpected)}): {unexpected[:20]}",
        )

    def test_nt_dei_deomai_not_lemmatized_as_deo(self):
        books = {osis: load_book_verses(osis) for osis, *_ in BOOKS}
        dei_surfaces = {"δει", "δειν", "δεον", "δεοντα"}
        deomai_surfaces = {
            "δεομαι",
            "δεομεθα",
            "δεονται",
            "δεομενος",
            "δεομενη",
            "δεομενον",
            "δεομενοι",
            "δεομενας",
            "δεομενου",
            "δεομενω",
            "δεομενων",
            "δεομενοις",
            "δεηθητε",
            "δεηθητι",
            "δεηθηναι",
            "δεηθεις",
            "δεηθεντες",
            "δεηθεντων",
            "εδεομην",
            "εδεετο",
            "εδειτο",
            "εδεοντο",
            "εδεηθη",
            "εδεηθην",
            "εδεηθημεν",
            "εδεηθησαν",
        }
        checked = 0
        bad = []
        for osis, verses in books.items():
            if osis not in NT_BOOKS or osis in {"Matt", "Mark", "Luke", "John"}:
                continue
            for vid, verse in verses.items():
                for idx, word in enumerate(verse["words"]):
                    key = strip_diacritics(word["grc"])
                    if key in dei_surfaces or key in deomai_surfaces:
                        checked += 1
                        if word["lemma"] == "δέω":
                            bad.append(f"{vid}:{idx} {word['grc']} -> {word['lemma']}")
        self.assertGreater(checked, 0)
        self.assertEqual(bad, [], f"δεῖ/δέομαι forms lemmatized as δέω ({len(bad)}): {bad}")

    def test_proper_noun_verb_ending_guard(self):
        books = {osis: load_book_verses(osis) for osis, *_ in BOOKS}
        suspects = []
        for osis, verses in books.items():
            for vid, verse in verses.items():
                for idx, word in enumerate(verse["words"]):
                    if not word["glossId"].startswith("lxx:proper:"):
                        continue
                    if word["lemma"] in ALLOWED_PROPER_VERB_ENDING_LEMMAS:
                        continue
                    plain = strip_diacritics(word["grc"])
                    for suffix in VERB_ENDING_PROPER_GUARD_SUFFIXES:
                        if plain.endswith(suffix) and len(plain) > len(suffix) + 1:
                            suspects.append(f"{vid}:{idx} {word['grc']} ({word['glossId']}, -{suffix})")
                            break
        self.assertEqual(
            suspects,
            [],
            f"Capitalized verb-like token fell into lxx:proper:* ({len(suspects)}): {suspects[:20]}",
        )

    def test_zero_html_and_javascript_in_glosses(self):
        glosses = json.loads(gzip.decompress((ASSETS_DATA / "glosses.json.gz").read_bytes()).decode("utf-8"))
        for gid, g in glosses.items():
            self.assertTrue(g["definition"].strip(), f"Blank definition after HTML strip for {gid}")
            for field in (g["primary"], g["definition"], *g["senses"]):
                self.assertIsNone(
                    HTML_TAG_RE.search(field),
                    f"Raw HTML tag found in gloss {gid}: {field[:120]!r}",
                )
                self.assertNotIn(
                    "javascript:",
                    field.lower(),
                    f"javascript: URI found in gloss {gid}: {field[:120]!r}",
                )
        for gid in ("tbesg:G6220", "tbesg:G8103", "tbesg:G9104"):
            self.assertIn(gid, glosses)
            self.assertTrue(glosses[gid]["definition"].strip())

    def test_verse_override_requires_non_empty_surface(self):
        with tempfile.TemporaryDirectory() as tmp:
            scratch_repo = Path(tmp) / "repo"
            shutil.copytree(REPO / "vendor", scratch_repo / "vendor")
            lex_path = scratch_repo / "vendor/lexicon/lexicon.json"
            lex = json.loads(lex_path.read_text(encoding="utf-8"))
            first_key = next(iter(lex["verse_overrides"]))
            del lex["verse_overrides"][first_key]["surface"]
            lex_path.write_text(json.dumps(lex, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError):
                build_pack(scratch_repo, Path(tmp) / "out")

    def test_zero_cyrillic_and_zero_invisible_format_chars_in_assets_and_vendor(self):
        raw_cat = (ASSETS_DATA / "catalog.json").read_text(encoding="utf-8")
        self.assertIsNone(INVISIBLE_FORMAT_RE.search(raw_cat), "Invisible format char found in catalog.json")
        self.assertIsNone(CYRILLIC_RE.search(raw_cat), "Cyrillic character found in catalog.json")
        for rel in [f"books/{osis}.json.gz" for osis, *_ in BOOKS] + ["glosses.json.gz"]:
            raw = gzip.decompress((ASSETS_DATA / rel).read_bytes()).decode("utf-8")
            self.assertIsNone(INVISIBLE_FORMAT_RE.search(raw), f"Invisible format char found in {rel}")
            self.assertIsNone(CYRILLIC_RE.search(raw), f"Cyrillic character found in {rel}")
        for vendor_json in sorted((REPO / "vendor").rglob("*.json")):
            raw = vendor_json.read_text(encoding="utf-8")
            self.assertIsNone(
                INVISIBLE_FORMAT_RE.search(raw),
                f"Invisible format char found in {vendor_json.relative_to(REPO)}",
            )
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
        self.assertTrue(any(l.startswith("vendor/sblgnt_macula/") for l in scanned_labels))
        self.assertTrue(any(l.startswith("vendor/drbo/") for l in scanned_labels))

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

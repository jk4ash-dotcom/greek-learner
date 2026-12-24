# Greek Learner (POC)

Offline-first Android app for reading the 73-book Catholic Bible in Koine Greek (LXX OT + SBLGNT NT) with word-level polytonic Greek glosses and English companions.

## Current Scope (`0.1.14-poc`)
- Curated pack: Full Pentateuch + Historical Books (Joshua–Esther) + Full Wisdom Books (Job–Sirach) — Genesis (50 ch, 1,532 verses, 32,789 tokens) + Exodus (40 ch, 1,164 verses, 24,823 tokens) + Leviticus (27 ch, 859 verses, 19,134 tokens) + Numbers (36 ch, 1,288 verses, 25,052 tokens) + Deuteronomy (34 ch, 958 verses, 22,842 tokens) + Joshua (24 ch, 643 verses, 14,848 tokens) + Judges (21 ch, 618 verses, 15,601 tokens) + Ruth (4 ch, 85 verses, 2,084 tokens) + 1 Samuel (31 ch, 771 verses, 20,093 tokens) + 2 Samuel (24 ch, 693 verses, 17,958 tokens) + 1 Kings (22 ch, 754 verses, 20,801 tokens) + 2 Kings (25 ch, 719 verses, 18,766 tokens) + 1 Chronicles (29 ch, 931 verses, 16,336 tokens) + 2 Chronicles (36 ch, 820 verses, 21,461 tokens) + Ezra (10 ch, 280 verses, 5,558 tokens) + Nehemiah (13 ch, 389 verses, 7,679 tokens) + Tobit (14 ch, 245 verses, 5,470 tokens) + Judith (16 ch, 339 verses, 9,158 tokens) + Esther (10 ch, 164 verses, 5,807 tokens) + Job (42 ch, 1,068 verses, 13,538 tokens) + Psalms 1–150 (150 ch, 2,527 verses, 34,654 tokens; Catholic 150-Psalm canon, Psalm 151 excluded) + Proverbs (30 ch [LXX 1–29, 31], 875 verses, 11,098 tokens) + Ecclesiastes (12 ch, 222 verses, 4,531 tokens) + Song of Songs (8 ch, 117 verses, 2,013 tokens) + Wisdom (19 ch, 436 verses, 6,926 tokens) + Sirach (51 ch, 1,358 verses, 18,624 tokens; includes Sirach Prologue in Sir 1:1), Isaiah (66 ch / 1,289 v / 27,064 tok), Jeremiah (52 ch / 1,296 v / 28,840 tok; 3 lettered sub-verses merged), Lamentations (5 ch / 153 v / 2,497 tok), Baruch (6 ch / 213 v / 3,895 tok; incl. Letter of Jeremiah as ch. 6 per Catholic canon), Ezekiel (48 ch / 1,265 v / 29,334 tok), Daniel (14 ch / 526 v / 12,333 tok; all 14 Catholic chapters: Theodotion ch. 1–12 incl. Prayer of Azariah & Song of the Three in ch. 3 with 2 lettered sub-verses `3:72a–b` merged, Susanna ch. 13, Bel & the Dragon ch. 14), Hosea (14 ch / 197 v / 3,922 tok), Joel (4 ch / 73 v / 1,578 tok), Amos (9 ch / 146 v / 3,195 tok), Obadiah (1 ch / 21 v / 460 tok), Jonah (4 ch / 48 v / 1,083 tok), Micah (7 ch / 105 v / 2,339 tok), Nahum (3 ch / 47 v / 931 tok), Habakkuk (3 ch / 56 v / 1,087 tok), Zephaniah (3 ch / 53 v / 1,225 tok), Haggai (2 ch / 38 v / 947 tok), Zechariah (14 ch / 211 v / 4,942 tok), Malachi (3 ch / 55 v / 1,409 tok; LXX 3-chapter division where Mal 3:19–24 corresponds to Vulgate/Douay-Rheims Mal 4:1–6) — **44 books, 1,036 chapters, 25,647 verses, 524,725 tokens, 12,297 glosses, 0 stubs** from `grcbrent` + `englxxup`.
- Canonical 73-book Catholic `BookTitles` and 3-way `MT <-> LXX <-> Vulgate` verse map (`vendor/verse_map_mt_lxx_vulgate.json`).
- Strictly offline: zero `INTERNET` permission, `allowBackup="false"`, no telemetry or network initializers.

## Verification
```bash
python3 tools/pipeline/build_greek_pack.py
python3 -m unittest discover -s tools/pipeline -p "test_*.py"
python3 tools/check_no_key_material.py .
./gradlew testDebugUnitTest testReleaseUnitTest lintRelease
```

# Greek Learner (POC)

Offline-first Android app for reading the 73-book Catholic Bible in Koine Greek (LXX OT + SBLGNT NT) with word-level polytonic Greek glosses and English companions.

## Current Scope (`0.1.5-poc`)
- Curated pack: Full Pentateuch + Historical Books (Joshua–2 Samuel) — Genesis (50 ch, 1,532 verses, 32,789 tokens) + Exodus (40 ch, 1,164 verses, 24,823 tokens) + Leviticus (27 ch, 859 verses, 19,134 tokens) + Numbers (36 ch, 1,288 verses, 25,052 tokens) + Deuteronomy (34 ch, 958 verses, 22,842 tokens) + Joshua (24 ch, 643 verses, 14,848 tokens) + Judges (21 ch, 618 verses, 15,601 tokens) + Ruth (4 ch, 85 verses, 2,084 tokens) + 1 Samuel (31 ch, 771 verses, 20,093 tokens) + 2 Samuel (24 ch, 693 verses, 17,958 tokens) — **10 books, 291 chapters, 8,611 verses, 195,224 tokens, 6,146 glosses, 0 stubs** from `grcbrent` + `englxxup`.
- Canonical 73-book Catholic `BookTitles` and 3-way `MT <-> LXX <-> Vulgate` verse map (`vendor/verse_map_mt_lxx_vulgate.json`).
- Strictly offline: zero `INTERNET` permission, `allowBackup="false"`, no telemetry or network initializers.

## Verification
```bash
python3 tools/pipeline/build_greek_pack.py
python3 -m unittest discover -s tools/pipeline -p "test_*.py"
python3 tools/check_no_key_material.py .
./gradlew testDebugUnitTest testReleaseUnitTest lintRelease
```

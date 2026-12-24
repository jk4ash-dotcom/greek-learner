# Greek Learner (POC)

Offline-first Android app for reading the 73-book Catholic Bible in Koine Greek (LXX OT + SBLGNT NT) with word-level polytonic Greek glosses and English companions.

## Current Scope (`0.1.1-poc`)
- Curated pack: Full Genesis chapters 1–50 (50 chapters, 1,532 verses, 32,789 tokens, 2,170 glosses, 0 stubs) from `grcbrent` + `englxxup`.
- Canonical 73-book Catholic `BookTitles` and 3-way `MT <-> LXX <-> Vulgate` verse map (`vendor/verse_map_mt_lxx_vulgate.json`).
- Strictly offline: zero `INTERNET` permission, `allowBackup="false"`, no telemetry or network initializers.

## Verification
```bash
python3 tools/pipeline/build_greek_pack.py
python3 -m unittest discover -s tools/pipeline -p "test_*.py"
python3 tools/check_no_key_material.py .
./gradlew testDebugUnitTest testReleaseUnitTest lintRelease
```

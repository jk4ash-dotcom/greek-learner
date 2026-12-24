# Source pins

Pinned on: **2026-12-23 (America/New_York)**
Licensing policy: **Allowed ONLY PD, CC0 1.0, CC BY 4.0, MIT, ISC.** Zero SA, zero NC, zero CATSS/CCAT, zero MARBLE `@ln` / `@domain`.

## Upstream Sources

| Source | Origin / Repo | Commit / Date | License | Upstream SHA-256 |
|---|---|---|---|---|
| eBible `grcbrent` | `https://ebible.org/Scriptures/grcbrent_usfx.zip` | 2026-12-19 | Public Domain | `275b0ab4b8069c59ae980ccc80f99fd25559d4a8a72d7ca6c2700326f335f042` |
| eBible `englxxup` | `https://ebible.org/Scriptures/englxxup_usfx.zip` | 2026-12-07 | Public Domain | `b4d60bc35a831171cbb3717f9fbf80c01dd4737def6783005f62f9ac2af90c1d` |
| Faithlife `SBLGNT` | `https://github.com/Faithlife/SBLGNT` | `489e9591fcb25c7d13c953247376aec4e3b5f431` | CC BY 4.0 | — |
| Clear-Bible `macula-greek` (stripped, 0 MARBLE) | `https://github.com/Clear-Bible/macula-greek` | `8423afe47b9e8f24b7772e808af45c7159a6fe7e` | CC BY 4.0 | `7f71504fdee8659bdd9f85342e4103d645864c2851b8205915bb298f0c004cc5` |
| STEPBible `TBESG` | `STEPBible.github.io/STEPBible-Data` | Cached 2026-12-23 | CC BY 4.0 | `734a5b64a1152f67604bf09d32f15c0ba537151961752fcf168087b41b4d93ea` |
| Dodson Greek Lexicon | `https://github.com/biblicalhumanities/dodson-greek-lexicon` | `74f70358d4acfaf2f980bf2feb58ab7115cbbcbc` | CC0 1.0 | `39c6cb8053ef0adeffac7bbec1d1bc4f96c69424f8e6668f19b4244d3f234639` |
| Abbott-Smith TEI XML | `https://github.com/translatable-exegetical-tools/Abbott-Smith` | `8c00cb244761aa23659421a8cbbbf7a3b27b7d59` | Public Domain | `99821bee411626b4aa3e674040297b54b267eff86cb4f9b7ef69a8bdb18b6f90` |
| Douay-Rheims Challoner | NT English companion | Public Domain | Public Domain | — |

## Vendored Files in This Repository

| File | SHA-256 | Notes |
|---|---|---|
| `vendor/grcbrent/gen.json` | `9d8e1c5c56b865f547cfe3c25a51d7e2ca8b942e04a22679148d43b3e3d26b7a` | Genesis 1–50 (1,532 verses) |
| `vendor/grcbrent/exo.json` | `7b6c98b159a938da6604181d22da7844fb20c7ff1b2719957eb5b41865d2836a` | Exodus 1–40 (1,164 integer verses; Brenton sub-verses `28:29a`→`28:29` and `35:12a`→`35:12` joined verbatim, 0 tokens dropped) |
| `vendor/grcbrent/lev.json` | `5f80af84ff9f70c9ed497ec67a083cc63d7ec3cf1abb92aab2396c1fd68bacc5` | Leviticus 1–27 (859 verses) |
| `vendor/grcbrent/num.json` | `05975dc9362d4d2e5f2bfc9d895f6ac547dd7177324bc79110c60e16c89073fa` | Numbers 1–36 (1,288 verses; 0 sub-verses) |
| `vendor/grcbrent/deut.json` | `9f3ed53e23174387764326bd0745b975d350c539fb8cd62c6bd284998eea6468` | Deuteronomy 1–34 (958 verses; 0 sub-verses) |
| `vendor/grcbrent/josh.json` | `26ebb99aa73e08442b0997404d7cbe047cfaaf2e8ee4264dec0e7211c1eb80d9` | Joshua 1–24 (643 integer verses; 16 Brenton lettered sub-verses merged deterministically onto base integer verses, 0 tokens dropped) |
| `vendor/grcbrent/judg.json` | `676e75e5c793c59af012bfab79b8178ee3a23d861149ca1a65fc851b91b3011c` | Judges 1–21 (618 verses; 0 sub-verses) |
| `vendor/grcbrent/ruth.json` | `9bdb3db013e887c23cbdfd861f7ca11aa75d5817b44fa08f6a245d5d31ba6cb9` | Ruth 1–4 (85 verses; 0 sub-verses) |
| `vendor/englxxup/gen.json` | `a3f412898f7e20f56cea0870b129bb0df1678f6f912f7baaace192ed2cc2f5fe` | Genesis 1–50 English companion |
| `vendor/englxxup/exo.json` | `52ce022a19634591e463940e2d75f9f06ccbabfcf73e2639780599b6dc08d08a` | Exodus 1–40 English companion (same sub-verse join) |
| `vendor/englxxup/lev.json` | `01e9e378cef20273198b5b12f152374e544c973debf25e94df81ba05aaaeaeb2` | Leviticus 1–27 English companion |
| `vendor/englxxup/num.json` | `ecde67597434ffb192ef24a639c249714491b65b653fc07692b5f45d5e9ac1e3` | Numbers 1–36 English companion |
| `vendor/englxxup/deut.json` | `58be2ecc113097ea8bf099fdcfa6beca73a6be15eca462718969b61ba0c3fd50` | Deuteronomy 1–34 English companion |
| `vendor/englxxup/josh.json` | `71ca37fe92d385e4b0f73d057f65c24e571ef9b8b5b7cbfef7f6a5afffc9e704` | Joshua 1–24 English companion (same 16 sub-verse joins) |
| `vendor/englxxup/judg.json` | `403ad2945e664273beb54f235b51b2a372dc1c36d99ca9ac2628176d7500d718` | Judges 1–21 English companion |
| `vendor/englxxup/ruth.json` | `a69bcfc0a2ee2b16f078c6fc464cc5e1c1d8aa401fcba9e9a6e773a9044f2e93` | Ruth 1–4 English companion |
| `vendor/grcbrent/1sam.json` | `e1009b0a192624b46d8e87e0608005755661456d7ae4a456a7cbf6fc28efc32d` | 1 Samuel 1–31 LXX Greek (1 Brenton sub-verse `30:28a` merged onto `30:28`) |
| `vendor/grcbrent/2sam.json` | `e62684f11eff71bbb3f4b324f2e656b61cf0a72bacdfd99dac907c65bc589df5` | 2 Samuel 1–24 LXX Greek (4 Brenton sub-verses `5:16a`, `23:37a–c` merged onto base verses) |
| `vendor/englxxup/1sam.json` | `779aaa25b62e3edc4fc449863b9de32a1d0006754b59ff0f2085526062894fde` | 1 Samuel 1–31 English companion (matching sub-verse merge) |
| `vendor/englxxup/2sam.json` | `004896cf0ea39c3c6e6b5df49c3642f8cbac6a4fc9959d2c6b7c6d547a9c71f5` | 2 Samuel 1–24 English companion (matching sub-verse merge) |
| `vendor/lexicon/lexicon.json` | `64d7fdb1a09e30df89f3f9eb5075b8aca548e0ab6cc6ef1aa44a83f3ab9ef07a` | Full curated 10-book Gen–2Sam lexicon (19,590 token analyses, 35 verse overrides, 6,136 glosses) |
| `vendor/verse_map_mt_lxx_vulgate.json` | `e70551b60e7da6bb15415df6ede011f51e25ccf557803e215ad621f8c4fa503a` | 3-way MT ↔ LXX ↔ Vulgate verse map (225 entries, 25 books) |

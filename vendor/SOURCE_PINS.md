# Source pins

Pinned on: **2026-12-23 (America/New_York)**
Licensing policy: **Allowed ONLY PD, CC0 1.0, CC BY 4.0, MIT, ISC.** Zero SA, zero NC, zero CATSS/CCAT, zero MARBLE `@ln` / `@domain`.

## Upstream Sources

| Source | Origin / Repo | Commit / Date | License | Upstream SHA-256 |
|---|---|---|---|---|
| eBible `grcbrent` | `https://ebible.org/Scriptures/grcbrent_usfx.zip` | 2026-12-19 | Public Domain | `275b0ab4b8069c59ae980ccc80f99fd25559d4a8a72d7ca6c2700326f335f042` |
| eBible `englxxup` | `https://ebible.org/Scriptures/englxxup_usfx.zip` | 2026-12-07 | Public Domain | `b4d60bc35a831171cbb3717f9fbf80c01dd4737def6783005f62f9ac2af90c1d` |
| eBible `englxxup` (USFM) | `https://ebible.org/Scriptures/englxxup_usfm.zip` | 2026-12-07 | Public Domain | `61d26a7a3034dfaa3c8c44e60fb1a33eb2c6e3bc4a8f99e9e293d4d0c02e0057` |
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
| `vendor/grcbrent/1kgs.json` | `25ae9a8f056d1e87118e010df67e5cb38e1977ba83ec2729f305e6f4fc133abf` | 1 Kings 1–22 Greek text (69 Brenton lettered sub-verses merged) |
| `vendor/englxxup/1kgs.json` | `d01300e8428f6405d2b56515ea357711f2126b99e46d3c48c68f6798872ce8ad` | 1 Kings 1–22 English companion (matching sub-verse merge) |
| `vendor/grcbrent/2kgs.json` | `975eb9a7bb4db07a9d35c38a3440ca9d324143985a873e134df7c0539685e7e4` | 2 Kings 1–25 Greek text (4 Brenton lettered sub-verses merged) |
| `vendor/englxxup/2kgs.json` | `e0c488d5aed7d5f02ba46a301430edf88be7ba9ef74dcaa766a81b286c13403f` | 2 Kings 1–25 English companion (matching sub-verse merge) |
| `vendor/grcbrent/1chr.json` | `9d5417e06f11760cfbd53e370129d0240bec08edb271b8f63b125e21f5ef4249` | 1 Chronicles 1–29 Greek text (0 sub-verses) |
| `vendor/englxxup/1chr.json` | `e7a5bcfe6b805ab864e6999cce2afa65c018b47d71c9e322623971889ade9bad` | 1 Chronicles 1–29 English companion |
| `vendor/grcbrent/2chr.json` | `903d1ad9efa0ee05408ccdd51ab8c16a290eec4c3fc60aa5ca63dcdee20adaaa` | 2 Chronicles 1–36 Greek text (12 Brenton lettered sub-verses merged: 35:19a–d, 36:2a–c, 36:4a, 36:5a–d) |
| `vendor/englxxup/2chr.json` | `c4164f3a88c9e7ecdd883d3471b3e06d67ec98bc4df07d3d9951a93df5695262` | 2 Chronicles 1–36 English companion (matching sub-verse merge) |
| `vendor/grcbrent/ezra.json` | `cd270f4123fb16e1dcc3e6481dc7e62c37a6263cdf5a0b45b568ae1e9aa429b9` | Ezra 1–10 Greek text (0 sub-verses) |
| `vendor/englxxup/ezra.json` | `2a8bdb8ed9ff52a331af1c56eee6aae216253deb3cea43596763e004ea940e19` | Ezra 1–10 English companion |
| `vendor/grcbrent/neh.json` | `48d415c67f96c160341628bb48d79b4a1d62a05a3408ca9ac1d657640d5e2940` | Nehemiah 1–13 Greek text (0 sub-verses) |
| `vendor/englxxup/neh.json` | `11d17cfc08ef01b920df38fc1fe73f3e9b8cd48dca5640b90b05eda24ae1a138` | Nehemiah 1–13 English companion |
| `vendor/grcbrent/tob.json` | `057007866bbed64edfa4496014191424ad3b10906a6e564ece3b9819ade72ba5` | Tobit 1–14 Greek text (0 sub-verses) |
| `vendor/englxxup/tob.json` | `ca5c7e3a26181c87a260793bf2b02e961991534ccbdb9b7f4098e17b2f996c60` | Tobit 1–14 English companion |
| `vendor/grcbrent/jdt.json` | `3cc54080ada53df39ba8f3350915e83784cb0c639012be117e5ee54a2a64a03e` | Judith 1–16 Greek text (0 sub-verses) |
| `vendor/englxxup/jdt.json` | `60848a2ae6a28f506e852d0a079399e7234bd8d11d7b7937a8e581cdde6ce9d6` | Judith 1–16 English companion |
| `vendor/grcbrent/esth.json` | `3e1eb25c4e1a98f7504039ec09e717bc0d5ed73295fe3eb2f811b27503e3ba5e` | Esther 1–10 Greek text (88 Brenton lettered sub-verses merged: Additions A–F) |
| `vendor/englxxup/esth.json` | `1fbcedc8327c87abc049844ed23df70c8276aedd4e55c64b4b76fcebd071a883` | Esther 1–10 English companion (matching Additions A–F sub-verse merge) |
| `vendor/grcbrent/job.json` | `7343be0ccb4eb1554d81a0ca5ffbb0d5ccc32388e6cd18ff4bec7b8bae125fa7` | Job 1–42 Greek text (1,068 integer verses; 14 Brenton lettered sub-verses merged: 2:9a–e, 19:4a, 23:15a, 36:28a–b, 42:17a–e) |
| `vendor/englxxup/job.json` | `a90be559fbd34468d924c1921a2851e96ec1c8f30f59d3618e40977512653ba6` | Job 1–42 English companion (matching 14 sub-verse merge) |
| `vendor/grcbrent/ps.json` | `6075a3660c6855f9b3ad451ea61753fa91af2b5ce6f9f85262dcf3f3012a88f5` | Psalms 1–150 Greek text (2,527 integer verses; 1 sub-verse `144:13a` merged onto `144:13`; LXX/Vulgate numbering; **Catholic 150-Psalm canon strictly enforced — Psalm 151 excluded**) |
| `vendor/englxxup/ps.json` | `24cc731303233c007a9508192b9174f040e2ac462bfa489676a389169c884986` | Psalms 1–150 English companion (matching `144:13a` merge; full Psalm superscriptions as pinned from `englxxup`; the earlier claim that 38 superscriptions were restored from truncated USFX text is withdrawn, and no restoration script is part of this repository; **Psalm 151 excluded**) |
| `vendor/grcbrent/prov.json` | `74025bf2e477887310936c1fe35c2596945223ece4f39194199fcff1eba12bd4` | Proverbs Greek text (30 LXX chapters [1–29, 31], 875 integer verses; 62 Brenton lettered sub-verses merged including MT ch 30 placement in `24:22a–t`) |
| `vendor/englxxup/prov.json` | `a9bc2d52892357ad9434688b8de553be41ca1a842e2aeea90e84e47be51ca92d` | Proverbs English companion (matching 30 LXX chapters and 62 sub-verse merge) |
| `vendor/grcbrent/eccl.json` | `3a7fc37df053c2ffdd51fa98f36d4a45bba2b907815e18df156655eb7fc384b7` | Ecclesiastes 1–12 Greek text (222 verses) |
| `vendor/englxxup/eccl.json` | `15230d35a45eb89dfb11567882c928232fa8f70cfff05ebd41ce31db7ba343d5` | Ecclesiastes 1–12 English companion (222 verses) |
| `vendor/grcbrent/song.json` | `54ff80cf6c116753375de68c2e8c02c7d9650c7025c973069ba41e1208b5b053` | Song of Songs 1–8 Greek text (117 verses) |
| `vendor/englxxup/song.json` | `bd59b1ecae9a890dd0e64fefb27ff460be70a8daa0efe43b477bc0cc7dc4fc2b` | Song of Songs 1–8 English companion (117 verses) |
| `vendor/grcbrent/wis.json` | `5165df69a88553661a6a7278e503776ae164ab888909bae503f4ebc6bf8be238` | Wisdom of Solomon 1–19 Greek text (436 verses) |
| `vendor/englxxup/wis.json` | `c049d6c7e3ca4a12a1b9ec67773e68d5047a2f9b81241db4d54e861fbd14ef02` | Wisdom of Solomon 1–19 English companion (436 verses) |
| `vendor/grcbrent/sir.json` | `fc6fb3ee20932b852476d299c37950370b9f317517789672750831c01c6ff59a` | Sirach 1–51 Greek text (1,358 integer verses; 10 Brenton lettered sub-verses merged: Sirach Prologue `1:1` + `1:1a–1:1g` with opening verse `1:1h` merged into `Sir.1.1`, plus `30:13a–b` merged into `Sir.30.13`) |
| `vendor/englxxup/sir.json` | `6c938c5c39c5af79227c6667482aba4db018fef7b21e3fb5509f9c353be9aaa6` | Sirach 1–51 English companion (matching Sirach Prologue `1:1a–h` and `30:13a–b` merge; 100% Greek↔English parity) |
| `vendor/grcbrent/isa.json` | `baedf2fa66ec536cfa36f8fd4d7e3c0797df9ac52830bc76b97b4d2c41733680` | Isaiah 1–66 Greek text (1,289 verses) |
| `vendor/englxxup/isa.json` | `ec4b71d676ab80cca75f1d9b8c00dee03a9b8a9f6c46687bd890482d99d48dec` | Isaiah 1–66 English companion (1,289 verses) |
| `vendor/grcbrent/jer.json` | `111da5a9a703e2655a7f54687704b92b5db7bcff21530c19bc16dc609200c176` | Jeremiah 1–52 Greek text (1,296 integer verses; 3 Brenton lettered sub-verses merged: `10:9a` into `Jer.10.9` and `23:40a–b` into `Jer.23.40`) |
| `vendor/englxxup/jer.json` | `15f7474986ca552179c2559ddef3294b449db6acc46efb748c7f49b19d0050b3` | Jeremiah 1–52 English companion (matching 3 merged sub-verses; 100% Greek↔English parity) |
| `vendor/grcbrent/lam.json` | `ffaf2c0ae73d5326422dfb290a9e291fbdaf304103e8380c9136a9691d2fd0b9` | Lamentations 1–5 Greek text (153 verses, incl. Hebrew acrostic headings in ch. 1–4) |
| `vendor/englxxup/lam.json` | `e31d4ea2937a471df1e468f24740e8d9667022b927e278e7f04b1f19eae6cc6a` | Lamentations 1–5 English companion (153 verses) |
| `vendor/grcbrent/bar.json` | `3e96766ecd671abd41b41e0cf1011b0139466ee0d1302d77d0ac156fab9df361` | Baruch 1–6 Greek text (213 verses: ch. 1–5 `BAR` [140 v] + ch. 6 Letter of Jeremiah `LJE` [73 v] merged per Catholic/Vulgate canon) |
| `vendor/englxxup/bar.json` | `e5cbe3f9eae784caced7a1d90f91105234337fdbc92c60021c3e4b65a1f8d89a` | Baruch 1–6 English companion (213 verses, matching `BAR` + `LJE` ch. 6 merge; 100% Greek↔English parity) |
| `vendor/lexicon/lexicon.json` | `af13b694166adfdeee5d1bf979a50c363cfd80604e4d4a99b0de8e4e30568211` | Full curated 30-book Gen–Bar lexicon (43,689 token analyses, 399 verse overrides, 11,860 shipped glosses) |
| `vendor/verse_map_mt_lxx_vulgate.json` | `e70551b60e7da6bb15415df6ede011f51e25ccf557803e215ad621f8c4fa503a` | 3-way MT ↔ LXX ↔ Vulgate verse map (225 entries, 25 books) |

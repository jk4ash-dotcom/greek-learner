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
| `vendor/grcbrent/ezek.json` | `ea05f32e76fcde44667734d5d8027a3d03d20af0adc28c74fdb4c2b202ac10fa` | Ezekiel 1–48 Greek text (1,265 verses, 29,334 tokens) |
| `vendor/englxxup/ezek.json` | `2d72fe2902d7617f127f4c80e43a9a28c79283ed476cb3a91bde0fc1e1d99596` | Ezekiel 1–48 English companion (1,265 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/dan.json` | `b9c313236ca1a4f520af99880243bd6d9fb037611606e0323c15061a6305a18e` | Daniel 1–14 Greek text (526 integer verses, 12,333 tokens; all 14 Catholic chapters: `DAG` Theodotion ch. 1–12 incl. Prayer of Azariah & Song of the Three in ch. 3 with 2 lettered sub-verses `3:72a–b` merged into `Dan.3.72`, `SUS` Susanna ch. 13 [64 v], `BEL` Bel & the Dragon ch. 14 [42 v]) |
| `vendor/englxxup/dan.json` | `70bd1c909fa7de9d9235c11e3242a5807fb32b9fc38710c2bab47e73133fbb2b` | Daniel 1–14 English companion (526 integer verses, matching `DAG` + `SUS` + `BEL` 14-chapter Catholic order & `3:72a–b` merge; 100% Greek↔English parity) |
| `vendor/grcbrent/hos.json` | `22cc09b7fd96b3b27a1b8fb376ca205997e65ee960c841b164180e3b2c0fad71` | Hosea 1–14 Greek text (197 verses, 3,922 tokens) |
| `vendor/englxxup/hos.json` | `1c2aa394293f7e390a13132d084937ffddc712eed4d16890bae7a807a8b9e154` | Hosea 1–14 English companion (197 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/joel.json` | `57abe4b56e902551ff6972516d10365c32be29ce1ffd95b7c570f2d298d898bf` | Joel 1–4 (LXX/Catholic numbering) Greek text (73 verses, 1,578 tokens) |
| `vendor/englxxup/joel.json` | `bef5b27551ccf975a1814a600471d4ab5c2b329e960d76a2ae1ef31fa9cbdc99` | Joel 1–4 (LXX/Catholic numbering) English companion (73 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/amos.json` | `1276533b841ae97575c989c0743f805794c2907a8c6cc08d87ce2f56c2df1f80` | Amos 1–9 Greek text (146 verses, 3,195 tokens) |
| `vendor/englxxup/amos.json` | `4a6c2acd50a255cb3309f4af97180fe01c53a1fa669ed99f8811826f3f91eb25` | Amos 1–9 English companion (146 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/obad.json` | `aa2d80591e453c3a9d705136495b48c32dab64009979e32db074f7fab8e4078f` | Obadiah 1 Greek text (21 verses, 460 tokens) |
| `vendor/englxxup/obad.json` | `38b0246d526606b7b9382aa8c3b5e7b81ff47e85dc86c30622c55a3693569cf1` | Obadiah 1 English companion (21 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/jonah.json` | `d9b6ea63cc2a274a0a337b2d81e29820a7b8ab8458472e084b822b7da4daebcc` | Jonah 1–4 Greek text (48 verses, 1,083 tokens) |
| `vendor/englxxup/jonah.json` | `34e81e41fea1ca312926ece7f56a0f26cf6f51cafaadc0c3b6a90615167f7fa5` | Jonah 1–4 English companion (48 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/mic.json` | `4ba50233a3981d69922e0f008db656c7bd009956cc7aa565ce773febd7294cdf` | Micah 1–7 Greek text (105 verses, 2,339 tokens) |
| `vendor/englxxup/mic.json` | `8b0491bc963bffc079965c9868a61bae25c907ab5044ad4e56ba2b5d3959f98c` | Micah 1–7 English companion (105 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/nah.json` | `99f9eff491d167a6c461056f1a1349aef3bf9187f8457f2aaae789d75f2b68b2` | Nahum 1–3 Greek text (47 verses, 931 tokens) |
| `vendor/englxxup/nah.json` | `68dc65c1c6dcf36f6fe410c8e2746b68864201dc47ed36c5423c75fc3aee201f` | Nahum 1–3 English companion (47 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/hab.json` | `79bce95ba0cc9ab163990cf706b3c17968a2cadd0019c1e3e46289e58308def3` | Habakkuk 1–3 Greek text (56 verses, 1,087 tokens) |
| `vendor/englxxup/hab.json` | `142d7853c619a0ce96b0e74c7b3c130c67b13c9458ff49bbc32aee301a1628a5` | Habakkuk 1–3 English companion (56 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/zeph.json` | `bf9de1c516fbe505c72ff86fd36d20f89ec6a8e549bc6594c1f88d185486a878` | Zephaniah 1–3 Greek text (53 verses, 1,225 tokens) |
| `vendor/englxxup/zeph.json` | `16dd8cbab62965438c726731dd9b667617accaf2440c1df3d42818b0eaf475c4` | Zephaniah 1–3 English companion (53 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/hag.json` | `7f02cec3fd73d25c015f9175b59b6e457cfe3be546cdd1f4f0d09752a9e48e02` | Haggai 1–2 Greek text (38 verses, 947 tokens) |
| `vendor/englxxup/hag.json` | `f8006c43aae0c9f96e88785f120bc762aa6a5554e2589499d1ac747c7971c505` | Haggai 1–2 English companion (38 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/zech.json` | `76261d386f0966809a6b4748ef5917cdb06ba6a6ca2a3d71adf2a222eec588c8` | Zechariah 1–14 Greek text (211 verses, 4,942 tokens) |
| `vendor/englxxup/zech.json` | `03c9ee117ff8e1102f1d1d2b7cf79e0d31ba1526d8545f4c8b0d6df0f9117e37` | Zechariah 1–14 English companion (211 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/mal.json` | `80b8223747f59abf574d00d03d2e62379897e54b8b39a94e2d808e76814c4d92` | Malachi 1–3 (LXX 3-chapter division; Mal 3:19–24 = Vulgate/Douay-Rheims Mal 4:1–6) Greek text (55 verses, 1,409 tokens) |
| `vendor/englxxup/mal.json` | `0de860f117778526c29a893636ae7446c83ed550fbfc80a82f66fffce33eab62` | Malachi 1–3 (LXX 3-chapter division; Mal 3:19–24 = Vulgate/Douay-Rheims Mal 4:1–6) English companion (55 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/1macc.json` | `87bbd1545b44bd605183c64221a05f88479d1598965c67c5fdb21e6a081d5d75` | 1 Maccabees 1–16 Greek text (924 verses, 18,393 tokens; 0 lettered sub-verses) |
| `vendor/englxxup/1macc.json` | `6b4d67630f61c3abb072b4168f27be34bfe124b38158a36eaa9168a2bc65ab47` | 1 Maccabees 1–16 English companion (924 verses; 100% Greek↔English parity) |
| `vendor/grcbrent/2macc.json` | `96b41aee98049391cf64ef83ffc883e979adcdf700d0f6886f3471ea75758d0e` | 2 Maccabees 1–15 Greek text (555 verses, 11,979 tokens; 0 lettered sub-verses) |
| `vendor/englxxup/2macc.json` | `dd2ca97db6f76c9dc49b8481809be74fc5b295277d93a3740d324cb9ef81a1b6` | 2 Maccabees 1–15 English companion (555 verses; 100% Greek↔English parity) |
| `vendor/lexicon/lexicon.json` | `8e03fa13a13a0037a1b1c54a8b20460707646f3436deb5d17312cee4f449aa21` | Curated 73-book Complete Catholic Bible lexicon (50,517 OT token analyses, 493 OT verse overrides, 14,636 shipped glosses) |
| `vendor/verse_map_mt_lxx_vulgate.json` | `e70551b60e7da6bb15415df6ede011f51e25ccf557803e215ad621f8c4fa503a` | 3-way MT ↔ LXX ↔ Vulgate verse map (225 entries, 25 books) |

## New Testament Batch 1 — Four Gospels (`0.1.16-poc`, 50/73 Books)
- **Greek text:** `Faithlife/SBLGNT` (CC BY 4.0)
- **Morphology & lemmas:** stripped `Clear-Bible/macula-greek` (CC BY 4.0; `@ln`/`@domain`/MARBLE columns and Macula English glosses strictly stripped; upstream `tokens.tsv` SHA-256 `ecac8ae9512a952c91a23426edf48d4021bd76c58fb296d460c7b2d891e79a94`)
- **English companion:** Douay-Rheims Challoner NT (`drbo.org`, Public Domain), aligned 1-to-1 to SBLGNT verse keys:
  - `Matt 17:14–27`: DR `17:14` split into SBLGNT `17:14–15`; DR `17:15–19` → `17:16–20`; DR `17:20` (Byzantine/Vulgate `17:21`) omitted; DR `17:21–26` → `17:22–27`.
  - `Mark 4:40–41`: DR `4:40` split into SBLGNT `4:40–41`.
  - `Mark 8:39–9:50`: DR `8:39` → SBLGNT `9:1`; DR `9:1–42` → `9:2–43`; DR `9:43` (`9:44`) & `9:45` (`9:46`) omitted; DR `9:44` → `9:45`; DR `9:46–49` → `9:47–50`.
  - `John 6:51–71`: DR `6:51–52` merged into SBLGNT `6:51`; DR `6:53–72` → `6:52–71`.
  - `John 11:56–57`: DR `11:56` split into SBLGNT `11:56–57`.
  - `Luke 17:36–37`: drbo.org DR `17:36` ("They answering, say to him: Where, Lord?") opens SBLGNT `Luke 17:37`; DR `17:36` is prepended to DR `17:37` under SBLGNT `Luke 17:37`.
  - 10 Byzantine/Vulgate verses absent from SBLGNT (`Matt 17:21`, `18:11`, `23:14`; `Mark 7:16`, `9:44`, `9:46`, `11:26`, `15:28`; `Luke 23:17`; `John 5:4`) omitted; `Mark 16:9–20` and `John 7:53–8:11` included.
  - `Mark 16:8`: SBLGNT appends the shorter ending ("Πάντα δὲ τὰ παρηγγελμένα … ἀμήν.", tokens 18–51) in double brackets ⟦ ⟧ inside `Mark 16:8`; the Greek and tokens are kept as printed, and the Douay-Rheims companion for `Mark 16:8` covers only the canonical verse 8 (the shorter ending has no DR text beside it).

| Vendored File | SHA-256 | Notes |
| --- | --- | --- |
| `vendor/sblgnt_macula/matt.json` | `d9dfb7858f2c773dcba45d9c5ae361454810005efa9ba8c97729d1abd2053002` | Matthew 1–28 SBLGNT + stripped Macula morphology (1,068 verses, 18,329 tokens) |
| `vendor/drbo/matt.json` | `9261aff38f4c2b1659f24dd7c7b466aa948972e6a1fb11a65eb9aea8709819a7` | Matthew 1–28 Douay-Rheims Challoner English companion (1,068 verses) |
| `vendor/sblgnt_macula/mark.json` | `dd6469fb2b633803a8401ce04200b879d21ed1e43425ab7a4ef5256c4e92389a` | Mark 1–16 SBLGNT + stripped Macula morphology (673 verses, 11,286 tokens) |
| `vendor/drbo/mark.json` | `457fc8d1e49b361979456cb40b89b3a56b8cf79b41f6181d9e78813c01537dc9` | Mark 1–16 Douay-Rheims Challoner English companion (673 verses) |
| `vendor/sblgnt_macula/luke.json` | `8d12ccdbb0436c6ca4b288f4f63033974ca39924dd0b546cd2f08d14ef82394a` | Luke 1–24 SBLGNT + stripped Macula morphology (1,149 verses, 19,446 tokens) |
| `vendor/drbo/luke.json` | `41f9c6a1aaffb1935865693ae7ce9c019e5dce3f0ffa979cd993364590baef96` | Luke 1–24 Douay-Rheims Challoner English companion (1,149 verses) |
| `vendor/sblgnt_macula/john.json` | `0dd56c4359269dccb01f821f5fc41e0b1eeeae5017e1d24dba39a961addb71e3` | John 1–21 SBLGNT + stripped Macula morphology (878 verses, 15,625 tokens; incl. John 7:53–8:11) |
| `vendor/drbo/john.json` | `1324a74a74240b4b9e96ebf151233d1ba6c67d468d840effeb0442939bcbbc0a` | John 1–21 Douay-Rheims Challoner English companion (878 verses) |

## New Testament Batch 2 — Acts & Pauline Epistles Rom–Col (`0.1.17-poc`, 58/73 Books)
- **Greek text:** `Faithlife/SBLGNT` (CC BY 4.0)
- **Morphology & lemmas:** stripped `Clear-Bible/macula-greek` (CC BY 4.0; `@ln`/`@domain`/MARBLE columns and Macula English glosses strictly stripped; upstream `tokens.tsv` SHA-256 `ecac8ae9512a952c91a23426edf48d4021bd76c58fb296d460c7b2d891e79a94`)
- **English companion:** Douay-Rheims Challoner NT (`drbo.org`, Public Domain), aligned 1-to-1 to SBLGNT verse keys:
  - `Acts 7:55–8:1`: DR `7:55` split into SBLGNT `7:55–56`; DR `7:56–58` → `7:57–59`; DR `7:59` split into SBLGNT `7:60` + opening clause ("And Saul was consenting to his death.") prepended to DR `8:1` under SBLGNT `8:1`.
  - `Acts 14:6–28`: DR `14:6` split into SBLGNT `14:6` + `14:7` ("and were there preaching the gospel."); DR `14:7–27` → `14:8–28`.
  - `2Cor 1:23–24`: DR `1:23` split into SBLGNT `1:23–24`.
  - `2Cor 13:12–13`: already 1-to-1 aligned between SBLGNT and `drbo.org` (both end at `13:13`).
  - `Rom 16:24`: present in SBLGNT and aligned 1-to-1 with DR `16:24`.
  - 7 DR/Vulgate verses absent from SBLGNT (`Acts 8:37`, `15:34`, `24:7`, `28:29`; `Rom 16:25`, `16:26`, `16:27`) omitted.

| Vendored File | SHA-256 | Notes |
| --- | --- | --- |
| `vendor/sblgnt_macula/acts.json` | `a9c6432d050ca4d6fd5ff9973cc4297b67e17cc49de2a3189338c3206ca58154` | Acts 1–28 SBLGNT + stripped Macula morphology (1,002 verses, 18,412 tokens) |
| `vendor/drbo/acts.json` | `dcd0597b6d43508c29695aff8961a7b165e94f328a458c81f798bdb0ea5cbdfe` | Acts 1–28 Douay-Rheims Challoner English companion (1,002 verses) |
| `vendor/sblgnt_macula/rom.json` | `cd2060d52607fab72a46d9a19406562aa1288c80e093da499344114b50926423` | Romans 1–16 SBLGNT + stripped Macula morphology (430 verses, 7,055 tokens) |
| `vendor/drbo/rom.json` | `69d887a0af08b04cf22c93e3d39bd147e4321aa9b4576a5ddc548f45bd1169ef` | Romans 1–16 Douay-Rheims Challoner English companion (430 verses) |
| `vendor/sblgnt_macula/1cor.json` | `eb106d5353e3841174baffcb5571143b255136739149cf4160859467ea92a52e` | 1 Corinthians 1–16 SBLGNT + stripped Macula morphology (437 verses, 6,812 tokens) |
| `vendor/drbo/1cor.json` | `0574bcaeb98fe7e1c80fbaeaf5f41c0e92ac9bbdfe6b6d149e4b09d9cfd329e7` | 1 Corinthians 1–16 Douay-Rheims Challoner English companion (437 verses) |
| `vendor/sblgnt_macula/2cor.json` | `de7efe6e68138c81c2ea2023fb461ce8fbfac6f38d9da348b76879c2c3008109` | 2 Corinthians 1–13 SBLGNT + stripped Macula morphology (256 verses, 4,473 tokens) |
| `vendor/drbo/2cor.json` | `54d991dab35ed5a6d091beae81f351d6359776264b708b194f2b97b03dcfde9f` | 2 Corinthians 1–13 Douay-Rheims Challoner English companion (256 verses) |
| `vendor/sblgnt_macula/gal.json` | `3bec31d48eabba2009bcca404f0b0ae5486f27a34a79600e8c2e7e0e69a49658` | Galatians 1–6 SBLGNT + stripped Macula morphology (149 verses, 2,226 tokens) |
| `vendor/drbo/gal.json` | `1c2ed38001a66688e3604ccbb765d8efea3614b20fa0e3afcd9769ae5a697f1b` | Galatians 1–6 Douay-Rheims Challoner English companion (149 verses) |
| `vendor/sblgnt_macula/eph.json` | `da96e47a50b10c62fdf3af43ca58bd6772f8f5e1f9634f6f7969f4272f23ffcc` | Ephesians 1–6 SBLGNT + stripped Macula morphology (155 verses, 2,416 tokens) |
| `vendor/drbo/eph.json` | `1726176ff66548d4f5b460276519bffedd41f093125042095db81055e9c61f0b` | Ephesians 1–6 Douay-Rheims Challoner English companion (155 verses) |
| `vendor/sblgnt_macula/phil.json` | `dfec985d71700f867513523047ab029859ed5c76c31cb7f919f761b9a717e033` | Philippians 1–4 SBLGNT + stripped Macula morphology (104 verses, 1,626 tokens) |
| `vendor/drbo/phil.json` | `c64cc4bba6d925600a7140ddfadaf728ce8c1d3c97943bb91bf23a9d7cb9d15b` | Philippians 1–4 Douay-Rheims Challoner English companion (104 verses) |
| `vendor/sblgnt_macula/col.json` | `79265606dfc76c980e7810c231b624a3269c202b1583d7631ea559215e594dcf` | Colossians 1–4 SBLGNT + stripped Macula morphology (95 verses, 1,580 tokens) |
| `vendor/drbo/col.json` | `eb99e1b52dffb3bdffe3c8e5bf62329cfc71281d327001d41db9c4cbede44273` | Colossians 1–4 Douay-Rheims Challoner English companion (95 verses) |

## New Testament Batch 3 — Remaining Pauline Epistles, Hebrews, Catholic Epistles & Revelation (`0.1.18-poc`, 73/73 Books — Full Catholic Canon)
- **Greek text:** `Faithlife/SBLGNT` (CC BY 4.0); `Titus 3:13` restores SBLGNT uppercase `Ζηνᾶν` (fixing an upstream `macula-greek` lowercase typo `ζηνᾶν`).
- **Morphology & lemmas:** stripped `Clear-Bible/macula-greek` (CC BY 4.0; `@ln`/`@domain`/MARBLE columns and Macula English glosses strictly stripped; upstream `tokens.tsv` SHA-256 `ecac8ae9512a952c91a23426edf48d4021bd76c58fb296d460c7b2d891e79a94`).
- **English companion:** Douay-Rheims Challoner NT (`drbo.org`, Public Domain), aligned 1-to-1 to SBLGNT verse keys with 0 dropped SBLGNT verses and 0 dropped DR clauses:
  - `1Thess 4:11–18`: DR `4:11` split into SBLGNT `4:11` + `4:12`; DR `4:12–17` → SBLGNT `4:13–18`.
  - `2Thess 2:10–17`: DR `2:10` split into SBLGNT `2:10` + `2:11`; DR `2:11–16` → SBLGNT `2:12–17`.
  - `2Tim 4:8–10`: DR `4:8` trailing clause moved to SBLGNT `4:9`; DR `4:9` + `4:10` combined into SBLGNT `4:10`.
  - `Jas 4:12–15`: DR `4:13` opening moved to SBLGNT `4:12`; DR `4:15` opening moved to SBLGNT `4:14`.
  - `3John 1:14–15`: DR `1:14` split into SBLGNT `1:14` + `1:15`.
  - `Rev 20:7–10`: DR `20:7` split into SBLGNT `20:7` + `20:8`; DR `20:8` + opening of DR `20:9` combined into SBLGNT `20:9`; trailing clause of DR `20:9` + `20:10` combined into SBLGNT `20:10`.
  - `1John 5:7–8`: retains the traditional Clementine Vulgate / Douay-Rheims *Comma Johanneum* in `5:7` and on earth in `5:8`, aligned 1-to-1 to SBLGNT `5:7–8`.
  - `Rev 12:18` / `13:1`: already 1-to-1 aligned on `drbo.org`.

| Vendored File | SHA-256 | Notes |
| --- | --- | --- |
| `vendor/sblgnt_macula/1thess.json` | `2b2a37d12a6063672f782ba0571a4b177afd4a2376245bb4f3fbf1ff3d85cbbf` | 1 Thessalonians 1–5 SBLGNT + stripped Macula morphology (89 verses, 1,473 tokens) |
| `vendor/drbo/1thess.json` | `4e48d17df72e0beb4695a78edfffec017b37e49c5cb7e68211cf5687c550edfc` | 1 Thessalonians 1–5 Douay-Rheims Challoner English companion (89 verses) |
| `vendor/sblgnt_macula/2thess.json` | `f82206b6b0f6d8ddc89bacdb9b3105dbf24bd584542c57a85f0eb0fc4a91bcfb` | 2 Thessalonians 1–3 SBLGNT + stripped Macula morphology (47 verses, 820 tokens) |
| `vendor/drbo/2thess.json` | `e1e85a5326ec0e98343abc2ecafa1d6b240193b588f1d1a2b202a80c8df3537b` | 2 Thessalonians 1–3 Douay-Rheims Challoner English companion (47 verses) |
| `vendor/sblgnt_macula/1tim.json` | `ca8bf4290cd02fa5ced152f7055d6f2479d53ead042799c36a1e1b1ea0bd4b25` | 1 Timothy 1–6 SBLGNT + stripped Macula morphology (113 verses, 1,591 tokens) |
| `vendor/drbo/1tim.json` | `4e88c44fcdf56379a46ad11dbc06810276911193a8bcc74bbefa0661b71c5a1a` | 1 Timothy 1–6 Douay-Rheims Challoner English companion (113 verses) |
| `vendor/sblgnt_macula/2tim.json` | `1ef276408cc02a801c5c0b8fac062fd64e1786a1b045b212cdce99138b5dd451` | 2 Timothy 1–4 SBLGNT + stripped Macula morphology (83 verses, 1,235 tokens) |
| `vendor/drbo/2tim.json` | `48f8a868f3ad6c6f70c9c009b687dd55c391587913fa879ec40ae7eabce1b587` | 2 Timothy 1–4 Douay-Rheims Challoner English companion (83 verses) |
| `vendor/sblgnt_macula/titus.json` | `35877251bc7cb628129a2834fccf4e9dc4a03314681f96cdf5652bc4d2120ab6` | Titus 1–3 SBLGNT + stripped Macula morphology (46 verses, 659 tokens) |
| `vendor/drbo/titus.json` | `ba2edf804b2539b640b0199c942df5abfb5616ce0ac277149944b752b0ef3601` | Titus 1–3 Douay-Rheims Challoner English companion (46 verses) |
| `vendor/sblgnt_macula/phlm.json` | `3762608a87c5816b79997e541db48bca10f58552b9664645abe6f2fef1830d82` | Philemon 1 SBLGNT + stripped Macula morphology (25 verses, 334 tokens) |
| `vendor/drbo/phlm.json` | `6d1365b3b123fd64115941634bcddbad038560313a606f299f19484cbd152b32` | Philemon 1 Douay-Rheims Challoner English companion (25 verses) |
| `vendor/sblgnt_macula/heb.json` | `3768e4ce9fd23f1286588df734c067fc3657bc2e6783a0c36d6c3c102487d836` | Hebrews 1–13 SBLGNT + stripped Macula morphology (303 verses, 4,935 tokens) |
| `vendor/drbo/heb.json` | `20e65e018322908bce1ea65b1de74b7ddcb40e7b6ab48652ec185b9a2f150dad` | Hebrews 1–13 Douay-Rheims Challoner English companion (303 verses) |
| `vendor/sblgnt_macula/jas.json` | `e1b7335978f804a15584bc6705280168576ae667309e649dbb9ec3255c48f184` | James 1–5 SBLGNT + stripped Macula morphology (108 verses, 1,739 tokens) |
| `vendor/drbo/jas.json` | `773704608dae5afa0c3d49ebc32cf8fa62ef90fe8561b2e0dc85d332e729717a` | James 1–5 Douay-Rheims Challoner English companion (108 verses) |
| `vendor/sblgnt_macula/1pet.json` | `4b17ee418bd5a5a49bed88849109da9b0090f7707d23ab1d3e10ba087c056dc3` | 1 Peter 1–5 SBLGNT + stripped Macula morphology (105 verses, 1,678 tokens) |
| `vendor/drbo/1pet.json` | `9fbf295c7268ac2da588d39f5451d60928b553444b16dba9ebbc5fe1d5b1c186` | 1 Peter 1–5 Douay-Rheims Challoner English companion (105 verses) |
| `vendor/sblgnt_macula/2pet.json` | `d2d64420e60907a352c90f32a6bfbc2882b83c301b0d828b9903de9e24b919b9` | 2 Peter 1–3 SBLGNT + stripped Macula morphology (61 verses, 1,098 tokens) |
| `vendor/drbo/2pet.json` | `d8339ee77be71e6ffaaf281b315e670430e0c0b860a678456d56dd132bc6c9e3` | 2 Peter 1–3 Douay-Rheims Challoner English companion (61 verses) |
| `vendor/sblgnt_macula/1john.json` | `1bee1bb8ceb6d1d021d14dac574abe0f4cd14f03e2e77e392e81a3d83c23a4c3` | 1 John 1–5 SBLGNT + stripped Macula morphology (105 verses, 2,137 tokens) |
| `vendor/drbo/1john.json` | `37da1eb93558d1abef8727e005bb0ced26ee1d7f5f28d85b6c5e08c109cbbbd5` | 1 John 1–5 Douay-Rheims Challoner English companion (105 verses) |
| `vendor/sblgnt_macula/2john.json` | `879fcc5977b590aee9975977aaff2fdb6fe364e86c6ccb7e54220a42dde3bbb1` | 2 John 1 SBLGNT + stripped Macula morphology (13 verses, 245 tokens) |
| `vendor/drbo/2john.json` | `ab8184182faded4b9bf5cdd434e1ad53b37b9a2a919e2ec21b163f0dad442a0e` | 2 John 1 Douay-Rheims Challoner English companion (13 verses) |
| `vendor/sblgnt_macula/3john.json` | `0829450213aee12c2d82aee6ef53ffec6b598015876a4c1c3a95e297724ff3d9` | 3 John 1 SBLGNT + stripped Macula morphology (15 verses, 219 tokens) |
| `vendor/drbo/3john.json` | `337eff02bdffa42c4091b09cde5a82b119e7f5761badd1759364db677e3698ad` | 3 John 1 Douay-Rheims Challoner English companion (15 verses) |
| `vendor/sblgnt_macula/jude.json` | `76bb876dfb82cf875eb2beb40405b548708a6c1ed1e2d4ea92396991ed700bde` | Jude 1 SBLGNT + stripped Macula morphology (25 verses, 459 tokens) |
| `vendor/drbo/jude.json` | `8a4dada3a4f44ffa3d27a5ab39763e51fb0029040c9f4130eaa462ae491e3582` | Jude 1 Douay-Rheims Challoner English companion (25 verses) |
| `vendor/sblgnt_macula/rev.json` | `b7b85793685551a789af2971fdcf6068df65c79121cf9b05e93cff6b07160434` | Revelation 1–22 SBLGNT + stripped Macula morphology (405 verses, 9,833 tokens) |
| `vendor/drbo/rev.json` | `cd5ee8d13ae68049bb5ef1df87d0e5157022438ec959b94df0b2b85a58915376` | Revelation 1–22 Douay-Rheims Challoner English companion (405 verses) |

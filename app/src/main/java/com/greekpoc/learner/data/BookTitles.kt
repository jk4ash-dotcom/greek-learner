package com.greekpoc.learner.data

object BookTitles {
    val catholicCanonOrder: List<Pair<String, String>> = listOf(
        "Gen" to "Genesis",
        "Exo" to "Exodus",
        "Lev" to "Leviticus",
        "Num" to "Numbers",
        "Deut" to "Deuteronomy",
        "Josh" to "Joshua",
        "Judg" to "Judges",
        "Ruth" to "Ruth",
        "1Sam" to "1 Samuel",
        "2Sam" to "2 Samuel",
        "1Kgs" to "1 Kings",
        "2Kgs" to "2 Kings",
        "1Chr" to "1 Chronicles",
        "2Chr" to "2 Chronicles",
        "Ezra" to "Ezra",
        "Neh" to "Nehemiah",
        "Tob" to "Tobit",
        "Jdt" to "Judith",
        "Esth" to "Esther",
        "Job" to "Job",
        "Ps" to "Psalms",
        "Prov" to "Proverbs",
        "Eccl" to "Ecclesiastes",
        "Song" to "Song of Songs",
        "Wis" to "Wisdom",
        "Sir" to "Sirach",
        "Isa" to "Isaiah",
        "Jer" to "Jeremiah",
        "Lam" to "Lamentations",
        "Bar" to "Baruch",
        "Ezek" to "Ezekiel",
        "Dan" to "Daniel",
        "Hos" to "Hosea",
        "Joel" to "Joel",
        "Amos" to "Amos",
        "Obad" to "Obadiah",
        "Jonah" to "Jonah",
        "Mic" to "Micah",
        "Nah" to "Nahum",
        "Hab" to "Habakkuk",
        "Zeph" to "Zephaniah",
        "Hag" to "Haggai",
        "Zech" to "Zechariah",
        "Mal" to "Malachi",
        "1Macc" to "1 Maccabees",
        "2Macc" to "2 Maccabees",
        "Matt" to "Matthew",
        "Mark" to "Mark",
        "Luke" to "Luke",
        "John" to "John",
        "Acts" to "Acts",
        "Rom" to "Romans",
        "1Cor" to "1 Corinthians",
        "2Cor" to "2 Corinthians",
        "Gal" to "Galatians",
        "Eph" to "Ephesians",
        "Phil" to "Philippians",
        "Col" to "Colossians",
        "1Thess" to "1 Thessalonians",
        "2Thess" to "2 Thessalonians",
        "1Tim" to "1 Timothy",
        "2Tim" to "2 Timothy",
        "Titus" to "Titus",
        "Phlm" to "Philemon",
        "Heb" to "Hebrews",
        "Jas" to "James",
        "1Pet" to "1 Peter",
        "2Pet" to "2 Peter",
        "1John" to "1 John",
        "2John" to "2 John",
        "3John" to "3 John",
        "Jude" to "Jude",
        "Rev" to "Revelation"
    )

    private val titles: Map<String, String> = catholicCanonOrder.toMap()

    fun allOsisCodes(): List<String> = catholicCanonOrder.map { it.first }

    fun title(osis: String): String = titles[osis] ?: osis

    fun chapterLabel(book: String, chapter: Int): String = "${title(book)} $chapter"

    fun verseLabel(book: String, chapter: Int, verse: Int): String =
        "${title(book)} $chapter:$verse"
}

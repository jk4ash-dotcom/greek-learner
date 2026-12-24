package com.greekpoc.learner.ui

import com.greekpoc.learner.data.CatalogTotals

object AboutCopy {
    const val SECURITY = "Works strictly offline; zero internet permission; allowBackup disabled."

    val SOURCES: List<Pair<String, String>> = listOf(
        "eBible grcbrent (Brenton LXX, 46 OT books)" to "Public Domain",
        "eBible englxxup (Updated Brenton OT English)" to "Public Domain",
        "Faithlife SBLGNT (27 NT books)" to "CC BY 4.0",
        "Clear-Bible/macula-greek (stripped, 0 MARBLE)" to "CC BY 4.0",
        "STEPBible TBESG (Tyndale House / STEPBible.org)" to "CC BY 4.0",
        "Dodson Greek Lexicon" to "CC0 1.0 Universal",
        "Abbott-Smith Manual Greek Lexicon (1922 TEI)" to "Public Domain",
        "Douay-Rheims Challoner (NT English)" to "Public Domain"
    )

    fun totalsLine(totals: CatalogTotals): String =
        "${count(totals.books, "book", "books")} · " +
            "${count(totals.verses, "verse", "verses")} · " +
            count(totals.glosses, "gloss entry", "gloss entries")

    private fun count(n: Int, one: String, many: String): String = "$n ${if (n == 1) one else many}"
}

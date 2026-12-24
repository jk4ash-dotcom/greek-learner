package com.greekpoc.learner

import com.greekpoc.learner.data.BookTitles
import com.greekpoc.learner.data.PackRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.io.FileInputStream

class ShippedCatalogPinTest {
    private fun assetsRoot(): File {
        val candidates = listOf(
            File("src/main/assets"),
            File("app/src/main/assets")
        )
        return candidates.firstOrNull { it.isDirectory }
            ?: error("Could not locate assets directory")
    }

    private fun openShippedRepo(): PackRepository {
        val root = assetsRoot()
        return PackRepository.fromOpener({ rel -> FileInputStream(File(root, rel)) }, Dispatchers.Unconfined)
    }

    @Test
    fun buildConfigMatchesScaffoldPin() {
        assertEquals("com.greekpoc.learner", BuildConfig.APPLICATION_ID)
        assertEquals(19, BuildConfig.VERSION_CODE)
        assertEquals("0.1.18-poc", BuildConfig.VERSION_NAME)
    }

    @Test
    fun catholicCanonHas73UniqueBooks() {
        val books = BookTitles.catholicCanonOrder
        assertEquals(73, books.size)
        assertEquals(73, books.map { it.first }.toSet().size)
        assertTrue(books.all { it.second.isNotBlank() })
        assertEquals("Genesis", BookTitles.title("Gen"))
        assertEquals("Exodus", BookTitles.title("Exo"))
        assertEquals("Leviticus", BookTitles.title("Lev"))
        assertEquals("Numbers", BookTitles.title("Num"))
        assertEquals("Deuteronomy", BookTitles.title("Deut"))
        assertEquals("Joshua", BookTitles.title("Josh"))
        assertEquals("Judges", BookTitles.title("Judg"))
        assertEquals("Ruth", BookTitles.title("Ruth"))
        assertEquals("1 Samuel", BookTitles.title("1Sam"))
        assertEquals("2 Samuel", BookTitles.title("2Sam"))
        assertEquals("1 Kings", BookTitles.title("1Kgs"))
        assertEquals("2 Kings", BookTitles.title("2Kgs"))
        assertEquals("1 Chronicles", BookTitles.title("1Chr"))
        assertEquals("2 Chronicles", BookTitles.title("2Chr"))
        assertEquals("Ezra", BookTitles.title("Ezra"))
        assertEquals("Nehemiah", BookTitles.title("Neh"))
        assertEquals("Tobit", BookTitles.title("Tob"))
        assertEquals("Judith", BookTitles.title("Jdt"))
        assertEquals("Esther", BookTitles.title("Esth"))
        assertEquals("Job", BookTitles.title("Job"))
        assertEquals("Psalms", BookTitles.title("Ps"))
        assertEquals("Proverbs", BookTitles.title("Prov"))
        assertEquals("Ecclesiastes", BookTitles.title("Eccl"))
        assertEquals("Song of Songs", BookTitles.title("Song"))
        assertEquals("Wisdom", BookTitles.title("Wis"))
        assertEquals("Sirach", BookTitles.title("Sir"))
        assertEquals("Isaiah", BookTitles.title("Isa"))
        assertEquals("Jeremiah", BookTitles.title("Jer"))
        assertEquals("Lamentations", BookTitles.title("Lam"))
        assertEquals("Baruch", BookTitles.title("Bar"))
        assertEquals("Ezekiel", BookTitles.title("Ezek"))
        assertEquals("Daniel", BookTitles.title("Dan"))
        assertEquals("Hosea", BookTitles.title("Hos"))
        assertEquals("Joel", BookTitles.title("Joel"))
        assertEquals("Amos", BookTitles.title("Amos"))
        assertEquals("Obadiah", BookTitles.title("Obad"))
        assertEquals("Jonah", BookTitles.title("Jonah"))
        assertEquals("Micah", BookTitles.title("Mic"))
        assertEquals("Nahum", BookTitles.title("Nah"))
        assertEquals("Habakkuk", BookTitles.title("Hab"))
        assertEquals("Zephaniah", BookTitles.title("Zeph"))
        assertEquals("Haggai", BookTitles.title("Hag"))
        assertEquals("Zechariah", BookTitles.title("Zech"))
        assertEquals("Malachi", BookTitles.title("Mal"))
        assertEquals("1 Maccabees", BookTitles.title("1Macc"))
        assertEquals("2 Maccabees", BookTitles.title("2Macc"))
        assertEquals("Matthew", BookTitles.title("Matt"))
        assertEquals("Mark", BookTitles.title("Mark"))
        assertEquals("Luke", BookTitles.title("Luke"))
        assertEquals("John", BookTitles.title("John"))
        assertEquals("Acts", BookTitles.title("Acts"))
        assertEquals("Romans", BookTitles.title("Rom"))
        assertEquals("1 Corinthians", BookTitles.title("1Cor"))
        assertEquals("2 Corinthians", BookTitles.title("2Cor"))
        assertEquals("Galatians", BookTitles.title("Gal"))
        assertEquals("Ephesians", BookTitles.title("Eph"))
        assertEquals("Philippians", BookTitles.title("Phil"))
        assertEquals("Colossians", BookTitles.title("Col"))
        assertEquals("Revelation", BookTitles.title("Rev"))
    }

    @Test
    fun shippedCatalogAndPentateuchBooksHaveZeroStubs() = runBlocking {
        val repo = openShippedRepo()
        assertEquals("0.1.18-poc", repo.metaVersion)
        assertEquals(73, repo.catalog.totals.books)
        assertEquals(35065, repo.catalog.totals.verses)
        assertEquals(692838, repo.catalog.totals.tokens)
        assertEquals(0, repo.catalog.totals.glossStubs)

        val expected = listOf(
            Triple("Gen", 50, 1532),
            Triple("Exo", 40, 1164),
            Triple("Lev", 27, 859),
            Triple("Num", 36, 1288),
            Triple("Deut", 34, 958),
            Triple("Josh", 24, 643),
            Triple("Judg", 21, 618),
            Triple("Ruth", 4, 85),
            Triple("1Sam", 31, 771),
            Triple("2Sam", 24, 693),
            Triple("1Kgs", 22, 754),
            Triple("2Kgs", 25, 719),
            Triple("1Chr", 29, 931),
            Triple("2Chr", 36, 820),
            Triple("Ezra", 10, 280),
            Triple("Neh", 13, 389),
            Triple("Tob", 14, 245),
            Triple("Jdt", 16, 339),
            Triple("Esth", 10, 164),
            Triple("Job", 42, 1068),
            Triple("Ps", 150, 2527),
            Triple("Prov", 30, 875),
            Triple("Eccl", 12, 222),
            Triple("Song", 8, 117),
            Triple("Wis", 19, 436),
            Triple("Sir", 51, 1358),
            Triple("Isa", 66, 1289),
            Triple("Jer", 52, 1296),
            Triple("Lam", 5, 153),
            Triple("Bar", 6, 213),
            Triple("Ezek", 48, 1265),
            Triple("Dan", 14, 526),
            Triple("Hos", 14, 197),
            Triple("Joel", 4, 73),
            Triple("Amos", 9, 146),
            Triple("Obad", 1, 21),
            Triple("Jonah", 4, 48),
            Triple("Mic", 7, 105),
            Triple("Nah", 3, 47),
            Triple("Hab", 3, 56),
            Triple("Zeph", 3, 53),
            Triple("Hag", 2, 38),
            Triple("Zech", 14, 211),
            Triple("Mal", 3, 55),
            Triple("1Macc", 16, 924),
            Triple("2Macc", 15, 555),
            Triple("Matt", 28, 1068),
            Triple("Mark", 16, 673),
            Triple("Luke", 24, 1149),
            Triple("John", 21, 878),
            Triple("Acts", 28, 1002),
            Triple("Rom", 16, 430),
            Triple("1Cor", 16, 437),
            Triple("2Cor", 13, 256),
            Triple("Gal", 6, 149),
            Triple("Eph", 6, 155),
            Triple("Phil", 4, 104),
            Triple("Col", 4, 95),
            Triple("1Thess", 5, 89),
            Triple("2Thess", 3, 47),
            Triple("1Tim", 6, 113),
            Triple("2Tim", 4, 83),
            Triple("Titus", 3, 46),
            Triple("Phlm", 1, 25),
            Triple("Heb", 13, 303),
            Triple("Jas", 5, 108),
            Triple("1Pet", 5, 105),
            Triple("2Pet", 3, 61),
            Triple("1John", 5, 105),
            Triple("2John", 1, 13),
            Triple("3John", 1, 15),
            Triple("Jude", 1, 25),
            Triple("Rev", 22, 405)
        )
        val glosses = repo.ensureGlosses()
        assertEquals(repo.catalog.totals.glosses, glosses.size)

        var tokens = 0
        for ((osis, expChapters, expVerses) in expected) {
            val pack = repo.ensureBook(osis)
            assertEquals(expChapters, pack.chapters.size)
            assertEquals(expVerses, pack.verses.size)
            for (verse in pack.verses) {
                for (word in verse.words) {
                    tokens++
                    val g = repo.glossForToken(word)
                    assertTrue("Missing gloss for ${word.grc} in ${verse.id}", g != null)
                    assertFalse("Stub gloss in ${verse.id}", g!!.id.startsWith("stub:"))
                    assertFalse("Stub source in ${verse.id}", g.source == "stub")
                    assertTrue("Blank primary gloss for ${g.id}", g.primary.isNotBlank())
                }
            }
        }
        assertEquals(692838, tokens)
    }
}

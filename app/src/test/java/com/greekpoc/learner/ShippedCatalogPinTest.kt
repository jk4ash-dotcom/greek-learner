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
        assertEquals(4, BuildConfig.VERSION_CODE)
        assertEquals("0.1.3-poc", BuildConfig.VERSION_NAME)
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
        assertEquals("Sirach", BookTitles.title("Sir"))
        assertEquals("2 Maccabees", BookTitles.title("2Macc"))
        assertEquals("Matthew", BookTitles.title("Matt"))
        assertEquals("Revelation", BookTitles.title("Rev"))
    }

    @Test
    fun shippedCatalogAndPentateuchBooksHaveZeroStubs() = runBlocking {
        val repo = openShippedRepo()
        assertEquals("0.1.3-poc", repo.metaVersion)
        assertEquals(5, repo.catalog.totals.books)
        assertEquals(5801, repo.catalog.totals.verses)
        assertEquals(124640, repo.catalog.totals.tokens)
        assertEquals(0, repo.catalog.totals.glossStubs)

        val expected = listOf(
            Triple("Gen", 50, 1532),
            Triple("Exo", 40, 1164),
            Triple("Lev", 27, 859),
            Triple("Num", 36, 1288),
            Triple("Deut", 34, 958)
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
        assertEquals(124640, tokens)
    }
}

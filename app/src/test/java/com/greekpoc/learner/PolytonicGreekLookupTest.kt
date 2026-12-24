package com.greekpoc.learner

import com.greekpoc.learner.data.GlossDisplay
import com.greekpoc.learner.data.GreekText
import com.greekpoc.learner.data.PackRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.File
import java.io.FileInputStream
import java.text.Normalizer

class PolytonicGreekLookupTest {
    private fun assetsRoot(): File {
        val candidates = listOf(
            File("src/main/assets"),
            File("app/src/main/assets")
        )
        return candidates.firstOrNull { it.isDirectory }
            ?: error("Could not locate assets directory")
    }

    @Test
    fun polytonicGreekTokensPreserveNfcAndResolveGlosses() = runBlocking {
        val root = assetsRoot()
        val repo = PackRepository.fromOpener({ rel -> FileInputStream(File(root, rel)) }, Dispatchers.Unconfined)
        val gen = repo.ensureBook("Gen")
        repo.ensureGlosses()

        for (verse in gen.verses) {
            assertTrue("Verse text not NFC: ${verse.id}", GreekText.isNfc(verse.greek))
            for (tok in verse.words) {
                assertTrue("Surface token not NFC: ${tok.grc}", GreekText.isNfc(tok.grc))
                assertTrue("Lemma not NFC: ${tok.lemma}", GreekText.isNfc(tok.lemma))
                val shown = GlossDisplay.forToken(tok, repo.glossForToken(tok))
                assertNull("Unexpected policyNote for ${tok.grc}", shown.policyNote)
                assertTrue(shown.primary.isNotBlank())
            }
        }

        val nfdQuery = Normalizer.normalize("ἀρχῇ", Normalizer.Form.NFD)
        val hit1 = repo.lookupWordGloss("Gen.1.1", nfdQuery)
        assertNotNull("Expected NFC lookup to resolve NFD polytonic query ἀρχῇ", hit1)
        assertEquals("ἀρχῇ", hit1!!.first.grc)
        assertNotNull(hit1.second)

        val acuteQuery = "Θεός"
        val hit2 = repo.lookupWordGloss("Gen.1.1", acuteQuery)
        assertNotNull("Expected grave-to-acute lookup for Θεός matching Θεὸς", hit2)
        assertEquals("Θεὸς", hit2!!.first.grc)
        assertEquals("θεός", hit2.second?.lemma)
    }

    @Test
    fun assetPathSafetyRejectsTraversalAndDecodesPlainText() {
        assertThrows(IllegalArgumentException::class.java) {
            PackRepository.assetCandidates("../secret.json")
        }
        assertThrows(IllegalArgumentException::class.java) {
            PackRepository.assetCandidates("/etc/passwd")
        }
        val plain = PackRepository.decodePossiblyGzipped(ByteArrayInputStream("ἀρχῇ".toByteArray(Charsets.UTF_8)))
        assertEquals("ἀρχῇ", plain)
    }
}

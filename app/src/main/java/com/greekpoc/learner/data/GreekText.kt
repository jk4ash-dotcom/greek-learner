package com.greekpoc.learner.data

import java.text.Normalizer

object GreekText {
    private val graveToAcute = mapOf(
        'ὰ' to 'ά',
        'ὲ' to 'έ',
        'ὴ' to 'ή',
        'ὶ' to 'ί',
        'ὸ' to 'ό',
        'ὺ' to 'ύ',
        'ὼ' to 'ώ',
        'ἂ' to 'ἄ',
        'ἃ' to 'ἅ',
        'ἒ' to 'ἔ',
        'ἓ' to 'ἕ',
        'ἢ' to 'ἤ',
        'ἣ' to 'ἥ',
        'ἲ' to 'ἴ',
        'ἳ' to 'ἵ',
        'ὂ' to 'ὄ',
        'ὃ' to 'ὅ',
        'ὒ' to 'ὔ',
        'ὓ' to 'ὕ',
        'ὢ' to 'ὤ',
        'ὣ' to 'ὥ',
        'ᾂ' to 'ᾄ',
        'ᾃ' to 'ᾅ',
        'ᾒ' to 'ᾔ',
        'ᾓ' to 'ᾕ',
        'ᾢ' to 'ᾤ',
        'ᾣ' to 'ᾥ'
    )

    fun normalizeNfc(text: String): String =
        if (Normalizer.isNormalized(text, Normalizer.Form.NFC)) text
        else Normalizer.normalize(text, Normalizer.Form.NFC)

    fun isNfc(text: String): Boolean = Normalizer.isNormalized(text, Normalizer.Form.NFC)

    fun normalizeGraveToAcute(text: String): String {
        val nfc = normalizeNfc(text)
        val out = StringBuilder(nfc.length)
        for (ch in nfc) {
            out.append(graveToAcute[ch] ?: ch)
        }
        return normalizeNfc(out.toString())
    }

    fun findToken(verse: Verse, query: String): Token? {
        val targetNfc = normalizeNfc(query)
        verse.words.firstOrNull { normalizeNfc(it.grc) == targetNfc }?.let { return it }
        val targetAcute = normalizeGraveToAcute(targetNfc)
        return verse.words.firstOrNull { normalizeGraveToAcute(it.grc) == targetAcute }
    }
}

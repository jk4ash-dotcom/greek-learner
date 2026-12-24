package com.greekpoc.learner.data

object GlossDisplay {
    data class Shown(
        val surface: String,
        val lemma: String,
        val pos: String,
        val primary: String,
        val senses: List<String>,
        val definition: String?,
        val source: String,
        val strong: String,
        val policyNote: String?
    )

    fun displayTokens(verse: Verse): List<Token> = verse.words

    fun forToken(token: Token, gloss: Gloss?): Shown {
        val surface = GreekText.normalizeNfc(token.grc)
        if (gloss == null) {
            return Shown(
                surface = surface,
                lemma = GreekText.normalizeNfc(token.lemma),
                pos = token.pos,
                primary = "[no gloss]",
                senses = emptyList(),
                definition = null,
                source = "",
                strong = "",
                policyNote = "Gloss unresolved — pending review."
            )
        }
        val stub = gloss.id.startsWith("stub:") || gloss.source == "stub"
        return Shown(
            surface = surface,
            lemma = GreekText.normalizeNfc(gloss.lemma.ifBlank { token.lemma }),
            pos = token.pos.ifBlank { gloss.pos },
            primary = GreekText.normalizeNfc(gloss.primary),
            senses = gloss.senses.map { GreekText.normalizeNfc(it) },
            definition = gloss.definition?.let { GreekText.normalizeNfc(it) },
            source = gloss.source,
            strong = gloss.strong,
            policyNote = if (stub) "Stub — pending review." else null
        )
    }
}

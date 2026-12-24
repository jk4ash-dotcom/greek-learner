package com.greekpoc.learner.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.ArrowBack
import androidx.compose.material3.AssistChip
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import com.greekpoc.learner.data.BookTitles
import com.greekpoc.learner.data.GlossDisplay
import com.greekpoc.learner.data.GreekText
import com.greekpoc.learner.data.PackRepository

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun VerseScreen(
    repo: PackRepository,
    verseId: String,
    onSelectVerse: (String) -> Unit,
    onBack: () -> Unit
) {
    val verse = repo.verse(verseId)
    val chapterVerses = verse?.let { repo.versesInChapter(it.book, it.chapter) } ?: emptyList()
    val currentIndex = chapterVerses.indexOfFirst { it.id == verseId }
    var selectedTokenIndex by remember(verseId) { mutableIntStateOf(0) }
    var showEnglish by remember { mutableStateOf(true) }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        verse?.let { BookTitles.verseLabel(it.book, it.chapter, it.verse) }
                            ?: verseId
                    )
                },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Outlined.ArrowBack, contentDescription = "Back")
                    }
                }
            )
        }
    ) { padding ->
        if (verse == null) {
            Column(Modifier.fillMaxSize().padding(padding).padding(16.dp)) {
                Text("Verse not found: $verseId")
            }
            return@Scaffold
        }

        val tokens = GlossDisplay.displayTokens(verse)
        val activeToken = tokens.getOrNull(selectedTokenIndex)
        val shown = activeToken?.let { GlossDisplay.forToken(it, repo.glossForToken(it)) }

        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Ltr) {
                FlowRow(
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    tokens.forEachIndexed { idx, tok ->
                        FilterChip(
                            selected = idx == selectedTokenIndex,
                            onClick = { selectedTokenIndex = idx },
                            label = {
                                Text(
                                    text = GreekText.normalizeNfc(tok.grc),
                                    style = MaterialTheme.typography.titleMedium
                                )
                            }
                        )
                    }
                }
            }

            if (shown != null) {
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(
                        modifier = Modifier.fillMaxWidth().padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        Text(
                            text = shown.surface,
                            style = MaterialTheme.typography.headlineSmall
                        )
                        Text(
                            text = buildString {
                                append("Lemma: ")
                                append(shown.lemma)
                                if (shown.pos.isNotBlank()) {
                                    append(" · ")
                                    append(shown.pos)
                                }
                                if (shown.strong.isNotBlank()) {
                                    append(" · ")
                                    append(shown.strong)
                                }
                            },
                            style = MaterialTheme.typography.labelLarge,
                            color = MaterialTheme.colorScheme.primary
                        )
                        Text(
                            text = shown.primary,
                            style = MaterialTheme.typography.titleMedium
                        )
                        if (!shown.definition.isNullOrBlank() && shown.definition != shown.primary) {
                            Text(
                                text = shown.definition,
                                style = MaterialTheme.typography.bodyMedium
                            )
                        }
                        if (shown.source.isNotBlank()) {
                            Text(
                                text = shown.source,
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                        shown.policyNote?.let { note ->
                            Text(
                                text = note,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.error
                            )
                        }
                    }
                }
            }

            HorizontalDivider()

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text("English companion", style = MaterialTheme.typography.titleSmall)
                Switch(checked = showEnglish, onCheckedChange = { showEnglish = it })
            }

            if (showEnglish) {
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(
                        modifier = Modifier.fillMaxWidth().padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        Text(text = verse.english.text, style = MaterialTheme.typography.bodyLarge)
                        Text(
                            text = "${verse.english.source} (${verse.english.license})",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                val prev = chapterVerses.getOrNull(currentIndex - 1)
                val next = chapterVerses.getOrNull(currentIndex + 1)
                TextButton(
                    enabled = prev != null,
                    onClick = { prev?.let { onSelectVerse(it.id) } }
                ) {
                    Text("Previous")
                }
                AssistChip(
                    onClick = {},
                    label = { Text("${verse.chapter}:${verse.verse}") }
                )
                TextButton(
                    enabled = next != null,
                    onClick = { next?.let { onSelectVerse(it.id) } }
                ) {
                    Text("Next")
                }
            }
        }
    }
}

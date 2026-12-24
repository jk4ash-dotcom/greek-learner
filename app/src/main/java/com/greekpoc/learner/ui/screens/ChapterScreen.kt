package com.greekpoc.learner.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.ArrowBack
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.greekpoc.learner.data.BookTitles
import com.greekpoc.learner.data.GreekText
import com.greekpoc.learner.data.PackRepository

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ChapterScreen(
    repo: PackRepository,
    book: String,
    chapter: Int,
    onSelectVerse: (String) -> Unit,
    onBack: () -> Unit
) {
    val verses = repo.versesInChapter(book, chapter)
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(BookTitles.chapterLabel(book, chapter)) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Outlined.ArrowBack, contentDescription = "Back")
                    }
                }
            )
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier.fillMaxSize().padding(padding),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            items(verses, key = { it.id }) { verse ->
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { onSelectVerse(verse.id) }
                ) {
                    Column(
                        modifier = Modifier.fillMaxWidth().padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        Text(
                            text = "${verse.chapter}:${verse.verse}",
                            style = MaterialTheme.typography.labelLarge,
                            color = MaterialTheme.colorScheme.primary
                        )
                        Text(
                            text = GreekText.normalizeNfc(verse.greek),
                            style = MaterialTheme.typography.bodyLarge
                        )
                        Text(
                            text = verse.english.text,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        }
    }
}

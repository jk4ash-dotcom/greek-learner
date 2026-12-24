package com.greekpoc.learner.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.greekpoc.learner.BuildConfig
import com.greekpoc.learner.data.PackRepository
import com.greekpoc.learner.ui.AboutCopy

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AboutScreen(
    repo: PackRepository,
    onBack: () -> Unit
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("About Greek Learner") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Outlined.ArrowBack, contentDescription = "Back")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Text(
                text = "Greek Learner ${BuildConfig.VERSION_NAME} (vc${BuildConfig.VERSION_CODE}, ${BuildConfig.GIT_SHA})",
                style = MaterialTheme.typography.titleMedium
            )
            Text(
                text = AboutCopy.totalsLine(repo.catalog.totals),
                style = MaterialTheme.typography.bodyMedium
            )
            Text(
                text = AboutCopy.SECURITY,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.primary
            )
            HorizontalDivider()
            Text("Sources & Licenses", style = MaterialTheme.typography.titleSmall)
            AboutCopy.SOURCES.forEach { (source, license) ->
                Text(
                    text = "• $source — $license",
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }
    }
}

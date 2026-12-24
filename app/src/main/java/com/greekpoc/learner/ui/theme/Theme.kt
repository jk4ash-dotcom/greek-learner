package com.greekpoc.learner.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val LightColors = lightColorScheme(
    primary = AegeanBlue,
    onPrimary = Color.White,
    primaryContainer = AegeanBlueContainer,
    onPrimaryContainer = AegeanBlue,
    secondary = OliveAccent,
    onSecondary = Color.White,
    background = Parchment,
    onBackground = Ink,
    surface = Parchment,
    onSurface = Ink
)

@Composable
fun GreekTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = LightColors,
        content = content
    )
}

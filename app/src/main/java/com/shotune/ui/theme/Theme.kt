package com.shotune.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable

private val LightColors = lightColorScheme(
    primary = Clay,
    onPrimary = Canvas,
    secondary = Moss,
    background = Canvas,
    onBackground = Ink,
    surface = Canvas,
    onSurface = Ink,
    surfaceContainerHigh = Mist,
)

private val DarkColors = darkColorScheme(
    primary = Mist,
    onPrimary = Ink,
    secondary = Canvas,
    background = Ink,
    onBackground = Canvas,
    surface = Ink,
    onSurface = Canvas,
)

@Composable
fun ShotuneTheme(
    content: @Composable () -> Unit,
) {
    MaterialTheme(
        colorScheme = LightColors,
        typography = ShotuneTypography,
        content = content,
    )
}

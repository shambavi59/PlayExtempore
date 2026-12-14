package com.playextempore.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val ObsidianBg = Color(0xFF0C0F14)
val CardDark = Color(0xFF151922)
val CardElevated = Color(0xFF1C222E)
val BorderHairline = Color(0xFF262D3B)

val WarmGold = Color(0xFFE8B86D)
val WarmGoldMuted = Color(0xFF9D7A43)
val EmeraldScore = Color(0xFF22C55E)
val ClarityBlue = Color(0xFF3B82F6)
val VocabPurple = Color(0xFF8B5CF6)
val GrammarAmber = Color(0xFFF59E0B)
val CoralStop = Color(0xFFEF4444)

val TextPrimary = Color(0xFFF3F4F6)
val TextSecondary = Color(0xFF9CA3AF)
val TextMuted = Color(0xFF6B7280)

private val PlayExtemporeDarkScheme = darkColorScheme(
    primary = WarmGold,
    onPrimary = Color(0xFF1A1308),
    primaryContainer = Color(0xFF261F14),
    onPrimaryContainer = WarmGold,
    secondary = ClarityBlue,
    onSecondary = Color.White,
    tertiary = EmeraldScore,
    background = ObsidianBg,
    surface = CardDark,
    surfaceVariant = CardElevated,
    onBackground = TextPrimary,
    onSurface = TextPrimary,
    onSurfaceVariant = TextSecondary,
    outline = BorderHairline,
    error = CoralStop,
)

@Composable
fun PlayExtemporeTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = PlayExtemporeDarkScheme,
        content = content,
    )
}

package com.playextempore.app.ui.screens.home

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.KeyboardArrowRight
import androidx.compose.material.icons.rounded.AutoAwesome
import androidx.compose.material.icons.rounded.Casino
import androidx.compose.material.icons.rounded.Category
import androidx.compose.material.icons.rounded.Inventory2
import androidx.compose.material.icons.rounded.Refresh
import androidx.compose.material.icons.rounded.Tune
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.playextempore.app.data.model.GameMode
import com.playextempore.app.ui.theme.BorderHairline
import com.playextempore.app.ui.theme.CardDark
import com.playextempore.app.ui.theme.CardElevated
import com.playextempore.app.ui.theme.TextMuted
import com.playextempore.app.ui.theme.TextSecondary
import com.playextempore.app.ui.theme.WarmGold

@Composable
fun HomeScreen(
    onOpenSettings: () -> Unit,
    onSelectGameMode: (GameMode) -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 20.dp, vertical = 14.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        // Header Row: Practice + Start a session + single circular Settings icon on top right
        Row(
            modifier = Modifier.fillMaxWidth().padding(bottom = 4.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(
                    text = "Practice",
                    style = MaterialTheme.typography.headlineLarge,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onBackground,
                )
                Text(
                    text = "Start a session",
                    style = MaterialTheme.typography.bodyMedium,
                    color = TextSecondary,
                )
            }

            IconButton(
                onClick = onOpenSettings,
                modifier = Modifier
                    .size(44.dp)
                    .clip(CircleShape)
                    .background(CardDark)
                    .border(1.dp, BorderHairline, CircleShape),
            ) {
                Icon(
                    imageVector = Icons.Rounded.Tune,
                    contentDescription = "Session Settings",
                    tint = MaterialTheme.colorScheme.onBackground,
                )
            }
        }

        // Clean vertical list order: Surprise Me (Random) -> Spin the Wheel -> Roll the Dice -> Mystery Box -> Select Category
        PracticeListCard(
            title = "Surprise Me",
            subtitle = "Instant random topic matched to your level",
            icon = Icons.Rounded.AutoAwesome,
            onClick = { onSelectGameMode(GameMode.SURPRISE) },
        )

        PracticeListCard(
            title = "Spin the Wheel",
            subtitle = "Spin across 6 surprise topic slices",
            icon = Icons.Rounded.Refresh,
            onClick = { onSelectGameMode(GameMode.WHEEL) },
        )

        PracticeListCard(
            title = "Roll the Dice",
            subtitle = "Let the dice decide your prompt",
            icon = Icons.Rounded.Casino,
            onClick = { onSelectGameMode(GameMode.DICE) },
        )

        PracticeListCard(
            title = "Mystery Box",
            subtitle = "Pick one of 3 hidden boxes to unlock",
            icon = Icons.Rounded.Inventory2,
            onClick = { onSelectGameMode(GameMode.MYSTERY_BOX) },
        )

        PracticeListCard(
            title = "Select Category",
            subtitle = "Choose a theme before drawing a topic",
            icon = Icons.Rounded.Category,
            onClick = { onSelectGameMode(GameMode.CATEGORY) },
        )
    }
}

@Composable
private fun PracticeListCard(
    title: String,
    subtitle: String,
    icon: ImageVector,
    onClick: () -> Unit,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(20.dp))
            .background(CardDark)
            .border(1.dp, BorderHairline, RoundedCornerShape(20.dp))
            .clickable(onClick = onClick)
            .padding(horizontal = 18.dp, vertical = 18.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(
            modifier = Modifier
                .size(48.dp)
                .clip(RoundedCornerShape(14.dp))
                .background(CardElevated)
                .border(1.dp, BorderHairline, RoundedCornerShape(14.dp)),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                imageVector = icon,
                contentDescription = null,
                tint = WarmGold,
                modifier = Modifier.size(26.dp),
            )
        }

        Spacer(Modifier.width(16.dp))

        Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text(
                text = title,
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.onSurface,
            )
            Text(
                text = subtitle,
                style = MaterialTheme.typography.bodySmall,
                color = TextSecondary,
            )
        }

        Icon(
            imageVector = Icons.AutoMirrored.Rounded.KeyboardArrowRight,
            contentDescription = null,
            tint = TextMuted,
            modifier = Modifier.size(22.dp),
        )
    }
}

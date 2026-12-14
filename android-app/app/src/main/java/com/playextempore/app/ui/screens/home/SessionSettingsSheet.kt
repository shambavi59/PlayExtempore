package com.playextempore.app.ui.screens.home

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Lock
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.playextempore.app.data.model.Difficulty
import com.playextempore.app.data.model.TopicCategory
import com.playextempore.app.ui.theme.BorderHairline
import com.playextempore.app.ui.theme.CardElevated
import com.playextempore.app.ui.theme.EmeraldScore
import com.playextempore.app.ui.theme.TextMuted
import com.playextempore.app.ui.theme.TextSecondary
import com.playextempore.app.ui.theme.WarmGold
import kotlin.math.roundToInt

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SessionSettingsSheet(
    selectedDifficulty: Difficulty,
    selectedCategory: TopicCategory,
    speakingDurationSec: Int,
    prepTimeSec: Int,
    backendUrl: String,
    isRefreshingTopics: Boolean,
    liveTopicsStatus: String?,
    onSelectDifficulty: (Difficulty) -> Unit,
    onSelectCategory: (TopicCategory) -> Unit,
    onUpdateSpeakingDuration: (Int) -> Unit,
    onUpdatePrepTime: (Int) -> Unit,
    onUpdateBackendUrl: (String) -> Unit,
    onRefreshLiveTopics: () -> Unit,
    onDismiss: () -> Unit,
) {
    val sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)

    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = sheetState,
        containerColor = MaterialTheme.colorScheme.surface,
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp)
                .padding(bottom = 28.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp),
        ) {
            Text(
                text = "Session Settings",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
            )

            // Topic Difficulty
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(
                    text = "TOPIC DIFFICULTY",
                    style = MaterialTheme.typography.labelMedium,
                    color = TextSecondary,
                )
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    Difficulty.entries.forEach { diff ->
                        val selected = diff == selectedDifficulty
                        Box(
                            modifier = Modifier
                                .weight(1f)
                                .clip(RoundedCornerShape(14.dp))
                                .background(if (selected) WarmGold.copy(alpha = 0.16f) else CardElevated)
                                .border(
                                    width = 1.dp,
                                    color = if (selected) WarmGold else BorderHairline,
                                    shape = RoundedCornerShape(14.dp),
                                )
                                .clickable { onSelectDifficulty(diff) }
                                .padding(vertical = 12.dp),
                            contentAlignment = Alignment.Center,
                        ) {
                            Text(
                                text = diff.label,
                                fontWeight = if (selected) FontWeight.Bold else FontWeight.Medium,
                                color = if (selected) WarmGold else MaterialTheme.colorScheme.onSurface,
                            )
                        }
                    }
                }
            }

            // Speaking Duration Slider (30s to 2m = 120s, same sleek smooth bar style)
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        text = "SPEAKING TIME",
                        style = MaterialTheme.typography.labelMedium,
                        color = TextSecondary,
                    )
                    Text(
                        text = formatDurationLabel(speakingDurationSec),
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                        color = WarmGold,
                    )
                }

                SleekTrackSlider(
                    value = speakingDurationSec,
                    minValue = 30,
                    maxAllowed = 120,
                    absoluteMax = 120,
                    step = 5,
                    activeColor = WarmGold,
                    onValueChange = onUpdateSpeakingDuration,
                )

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text("30s min", style = MaterialTheme.typography.labelSmall, color = TextMuted)
                    Text("60s", style = MaterialTheme.typography.labelSmall, color = TextMuted)
                    Text("2m max", style = MaterialTheme.typography.labelSmall, color = TextMuted)
                }
            }

            // Preparation Time Slider (0..90s total bar, capped & disabled past difficulty max)
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        text = "PREPARATION TIME",
                        style = MaterialTheme.typography.labelMedium,
                        color = TextSecondary,
                    )
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            text = "${prepTimeSec}s",
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold,
                            color = EmeraldScore,
                        )
                        Spacer(Modifier.width(8.dp))
                        Row(
                            modifier = Modifier
                                .clip(RoundedCornerShape(8.dp))
                                .background(CardElevated)
                                .padding(horizontal = 8.dp, vertical = 3.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            if (selectedDifficulty != Difficulty.HARD) {
                                Icon(
                                    Icons.Rounded.Lock,
                                    contentDescription = null,
                                    tint = TextSecondary,
                                    modifier = Modifier.size(12.dp),
                                )
                                Spacer(Modifier.width(4.dp))
                            }
                            Text(
                                text = "Max ${selectedDifficulty.maxPrepSec}s (${selectedDifficulty.label})",
                                style = MaterialTheme.typography.labelSmall,
                                color = TextSecondary,
                            )
                        }
                    }
                }

                SleekTrackSlider(
                    value = prepTimeSec,
                    minValue = 0,
                    maxAllowed = selectedDifficulty.maxPrepSec,
                    absoluteMax = 90,
                    step = 5,
                    activeColor = EmeraldScore,
                    onValueChange = onUpdatePrepTime,
                )

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text("0s", style = MaterialTheme.typography.labelSmall, color = TextMuted)
                    Text(
                        "30s (Easy)",
                        style = MaterialTheme.typography.labelSmall,
                        color = if (selectedDifficulty == Difficulty.EASY) EmeraldScore else TextMuted,
                    )
                    Text(
                        "60s (Med)",
                        style = MaterialTheme.typography.labelSmall,
                        color = if (selectedDifficulty == Difficulty.MEDIUM) EmeraldScore else TextMuted,
                    )
                    Text(
                        "90s (Hard)",
                        style = MaterialTheme.typography.labelSmall,
                        color = if (selectedDifficulty == Difficulty.HARD) EmeraldScore else TextMuted,
                    )
                }
            }

            // Category Filter
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(
                    text = "DEFAULT TOPIC CATEGORY",
                    style = MaterialTheme.typography.labelMedium,
                    color = TextSecondary,
                )
                Row(
                    modifier = Modifier.horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    TopicCategory.entries.forEach { cat ->
                        FilterChip(
                            selected = cat == selectedCategory,
                            onClick = { onSelectCategory(cat) },
                            label = { Text(cat.label) },
                            colors = FilterChipDefaults.filterChipColors(
                                selectedContainerColor = WarmGold.copy(alpha = 0.18f),
                                selectedLabelColor = WarmGold,
                            ),
                        )
                    }
                }
            }

            // Backend URL + Live-World Topic Sync
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(
                    text = "BACKEND SERVER URL",
                    style = MaterialTheme.typography.labelMedium,
                    color = TextSecondary,
                )
                androidx.compose.material3.OutlinedTextField(
                    value = backendUrl,
                    onValueChange = onUpdateBackendUrl,
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp),
                )
                androidx.compose.material3.OutlinedButton(
                    onClick = onRefreshLiveTopics,
                    enabled = !isRefreshingTopics,
                    modifier = Modifier.fillMaxWidth().height(44.dp),
                    shape = RoundedCornerShape(12.dp),
                ) {
                    Text(
                        text = if (isRefreshingTopics) "Fetching live-world topics..." else "Fetch Live World Topics into DB",
                        fontWeight = FontWeight.Medium,
                    )
                }
                liveTopicsStatus?.let { status ->
                    Text(
                        text = status,
                        style = MaterialTheme.typography.labelSmall,
                        color = EmeraldScore,
                    )
                }
            }

            Button(
                onClick = onDismiss,
                modifier = Modifier.fillMaxWidth().height(50.dp),
                shape = RoundedCornerShape(14.dp),
            ) {
                Text("Save Settings", fontWeight = FontWeight.Bold)
            }
        }
    }
}

/**
 * Unified sleek, smooth track slider used by both Speaking Time and Preparation Time.
 * Supports disabling any portion of the bar beyond [maxAllowed].
 */
@Composable
private fun SleekTrackSlider(
    value: Int,
    minValue: Int,
    maxAllowed: Int,
    absoluteMax: Int,
    step: Int,
    activeColor: Color,
    onValueChange: (Int) -> Unit,
) {
    val span = (absoluteMax - minValue).coerceAtLeast(1)

    fun mapXToValue(x: Float, width: Float): Int {
        if (width <= 0f) return value
        val fraction = (x / width).coerceIn(0f, 1f)
        val raw = minValue + fraction * span
        val snapped = ((raw / step).roundToInt() * step)
        return snapped.coerceIn(minValue, maxAllowed)
    }

    Box(
        modifier = Modifier
            .fillMaxWidth()
            .height(34.dp)
            .pointerInput(minValue, maxAllowed, absoluteMax) {
                detectTapGestures { offset ->
                    onValueChange(mapXToValue(offset.x, size.width.toFloat()))
                }
            }
            .pointerInput(minValue, maxAllowed, absoluteMax) {
                detectDragGestures { change, _ ->
                    change.consume()
                    onValueChange(mapXToValue(change.position.x, size.width.toFloat()))
                }
            },
        contentAlignment = Alignment.Center,
    ) {
        Canvas(modifier = Modifier.fillMaxWidth().height(26.dp)) {
            val trackHeight = 6.dp.toPx()
            val yTop = (size.height - trackHeight) / 2f
            val allowedFraction = ((maxAllowed - minValue) / span.toFloat()).coerceIn(0f, 1f)
            val activeFraction = ((value.coerceIn(minValue, maxAllowed) - minValue) / span.toFloat()).coerceIn(0f, 1f)
            val allowedWidth = size.width * allowedFraction
            val activeWidth = size.width * activeFraction
            val thumbRadius = 9.dp.toPx()
            val thumbCenterX = activeWidth.coerceIn(thumbRadius, size.width - thumbRadius)

            // Disabled full track zone (for segments past maxAllowed)
            drawRoundRect(
                color = Color(0xFF141820),
                topLeft = Offset(0f, yTop),
                size = Size(size.width, trackHeight),
                cornerRadius = CornerRadius(trackHeight / 2f),
            )

            // Enabled track background
            drawRoundRect(
                color = Color(0xFF2B3445),
                topLeft = Offset(0f, yTop),
                size = Size(allowedWidth.coerceAtLeast(trackHeight), trackHeight),
                cornerRadius = CornerRadius(trackHeight / 2f),
            )

            // Active smooth fill
            drawRoundRect(
                color = activeColor,
                topLeft = Offset(0f, yTop),
                size = Size(activeWidth.coerceAtLeast(trackHeight), trackHeight),
                cornerRadius = CornerRadius(trackHeight / 2f),
            )

            // Cap divider marker if disabled tail exists
            if (maxAllowed < absoluteMax) {
                drawLine(
                    color = TextSecondary,
                    start = Offset(allowedWidth, yTop - 4.dp.toPx()),
                    end = Offset(allowedWidth, yTop + trackHeight + 4.dp.toPx()),
                    strokeWidth = 2.dp.toPx(),
                )
            }

            // Sleek thumb
            drawCircle(
                color = activeColor,
                radius = thumbRadius,
                center = Offset(thumbCenterX, size.height / 2f),
            )
            drawCircle(
                color = Color(0xFF0C0F14),
                radius = 3.5.dp.toPx(),
                center = Offset(thumbCenterX, size.height / 2f),
            )
        }
    }
}

fun formatDurationLabel(seconds: Int): String =
    when {
        seconds == 120 -> "2m 00s"
        seconds >= 60 -> "1m ${String.format("%02d", seconds - 60)}s"
        else -> "${seconds}s"
    }

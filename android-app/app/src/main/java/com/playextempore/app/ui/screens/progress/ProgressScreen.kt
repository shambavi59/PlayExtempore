package com.playextempore.app.ui.screens.progress

import androidx.compose.foundation.Canvas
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
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ShowChart
import androidx.compose.material.icons.rounded.BarChart
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.playextempore.app.data.model.InsightsRange
import com.playextempore.app.data.model.ProgressChartType
import com.playextempore.app.data.model.SessionResultUi
import com.playextempore.app.ui.theme.BorderHairline
import com.playextempore.app.ui.theme.CardDark
import com.playextempore.app.ui.theme.CardElevated
import com.playextempore.app.ui.theme.ClarityBlue
import com.playextempore.app.ui.theme.EmeraldScore
import com.playextempore.app.ui.theme.TextMuted
import com.playextempore.app.ui.theme.TextPrimary
import com.playextempore.app.ui.theme.TextSecondary
import com.playextempore.app.ui.theme.WarmGold

@Composable
fun ProgressScreen(
    history: List<SessionResultUi>,
    selectedRange: InsightsRange,
    chartType: ProgressChartType,
    onSelectRange: (InsightsRange) -> Unit,
    onToggleChartType: () -> Unit,
    onOpenSessionResult: (SessionResultUi) -> Unit,
) {
    val filtered = when (selectedRange) {
        InsightsRange.WEEKLY -> history.takeLast(7)
        InsightsRange.MONTHLY -> history.takeLast(14)
        InsightsRange.ALL -> history
    }

    val avgScore = if (filtered.isEmpty()) 0 else filtered.map { it.overallScore }.average().toInt()
    val bestScore = filtered.maxOfOrNull { it.overallScore } ?: 0

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 20.dp, vertical = 14.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        Text(
            text = "Insights",
            style = MaterialTheme.typography.headlineLarge,
            fontWeight = FontWeight.Bold,
            color = TextPrimary,
        )

        // Weekly | Monthly | All segmented filter pills
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(14.dp))
                .background(CardDark)
                .border(1.dp, BorderHairline, RoundedCornerShape(14.dp))
                .padding(4.dp),
        ) {
            InsightsRange.entries.forEach { range ->
                val active = range == selectedRange
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .clip(RoundedCornerShape(10.dp))
                        .background(if (active) CardElevated else Color.Transparent)
                        .clickable { onSelectRange(range) }
                        .padding(vertical = 8.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        text = range.label,
                        style = MaterialTheme.typography.labelLarge,
                        fontWeight = if (active) FontWeight.SemiBold else FontWeight.Normal,
                        color = if (active) TextPrimary else TextSecondary,
                    )
                }
            }
        }

        // Single Your Progress card with corner Bar/Line switch button
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(20.dp))
                .background(CardDark)
                .border(1.dp, BorderHairline, RoundedCornerShape(20.dp))
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text(
                        text = "Your Progress",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.SemiBold,
                        color = TextPrimary,
                    )
                    Text(
                        text = "Avg $avgScore • Best $bestScore",
                        style = MaterialTheme.typography.labelSmall,
                        color = TextSecondary,
                    )
                }

                // Small top-right toggle button between Bar and Line chart
                IconButton(
                    onClick = onToggleChartType,
                    modifier = Modifier
                        .size(36.dp)
                        .clip(RoundedCornerShape(10.dp))
                        .background(CardElevated)
                        .border(1.dp, BorderHairline, RoundedCornerShape(10.dp)),
                ) {
                    Icon(
                        imageVector = if (chartType == ProgressChartType.BAR) {
                            Icons.AutoMirrored.Rounded.ShowChart
                        } else {
                            Icons.Rounded.BarChart
                        },
                        contentDescription = "Switch chart format",
                        tint = WarmGold,
                        modifier = Modifier.size(20.dp),
                    )
                }
            }

            Row(
                modifier = Modifier.fillMaxWidth().height(190.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                // Y-axis scale ticks
                Column(
                    modifier = Modifier.height(176.dp).padding(end = 8.dp),
                    verticalArrangement = Arrangement.SpaceBetween,
                    horizontalAlignment = Alignment.End,
                ) {
                    Text("100", style = MaterialTheme.typography.labelSmall, color = TextMuted)
                    Text("75", style = MaterialTheme.typography.labelSmall, color = TextMuted)
                    Text("50", style = MaterialTheme.typography.labelSmall, color = TextMuted)
                    Text("25", style = MaterialTheme.typography.labelSmall, color = TextMuted)
                }

                ProgressGraphCanvas(
                    sessions = filtered,
                    chartType = chartType,
                    modifier = Modifier.weight(1f).height(176.dp),
                )
            }

            if (filtered.isNotEmpty()) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(start = 30.dp),
                    horizontalArrangement = Arrangement.SpaceEvenly,
                ) {
                    filtered.forEach { item ->
                        Text(
                            text = item.dayShort,
                            style = MaterialTheme.typography.labelSmall,
                            color = TextMuted,
                            textAlign = TextAlign.Center,
                            modifier = Modifier.weight(1f),
                        )
                    }
                }
            }
        }

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = "Recent Sessions",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = TextPrimary,
            )
            Text(
                text = "${filtered.size} total",
                style = MaterialTheme.typography.labelMedium,
                color = TextSecondary,
            )
        }

        filtered.asReversed().forEach { item ->
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(16.dp))
                    .background(CardDark)
                    .border(1.dp, BorderHairline, RoundedCornerShape(16.dp))
                    .clickable { onOpenSessionResult(item) }
                    .padding(horizontal = 16.dp, vertical = 14.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text(
                        text = item.topic.title,
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = FontWeight.Medium,
                        color = TextPrimary,
                    )
                    Text(
                        text = "${item.dateLabel} • ${item.gameMode.label} • ${item.wordsPerMinute} WPM",
                        style = MaterialTheme.typography.labelSmall,
                        color = TextSecondary,
                    )
                }
                Spacer(Modifier.width(12.dp))
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(10.dp))
                        .background(EmeraldScore.copy(alpha = 0.14f))
                        .padding(horizontal = 10.dp, vertical = 6.dp),
                ) {
                    Text(
                        text = "${item.overallScore}",
                        style = MaterialTheme.typography.titleSmall,
                        fontWeight = FontWeight.Bold,
                        color = EmeraldScore,
                    )
                }
            }
        }
    }
}

@Composable
private fun ProgressGraphCanvas(
    sessions: List<SessionResultUi>,
    chartType: ProgressChartType,
    modifier: Modifier = Modifier,
) {
    Canvas(modifier = modifier) {
        if (sessions.isEmpty()) return@Canvas

        val dashEffect = PathEffect.dashPathEffect(floatArrayOf(6f, 6f), 0f)
        // Dashed horizontal guide lines matching 100 / 75 / 50 / 25 scale (min visible floor 25)
        for (i in 0..3) {
            val y = size.height * (i / 3f)
            drawLine(
                color = BorderHairline.copy(alpha = 0.7f),
                start = Offset(0f, y),
                end = Offset(size.width, y),
                strokeWidth = 1.dp.toPx(),
                pathEffect = if (i < 3) dashEffect else null,
            )
        }

        val count = sessions.size
        val slotWidth = size.width / count

        fun scoreToY(score: Int): Float {
            // Map 25..100 into bottom..top so score differences look clear and expressive
            val norm = ((score - 25f) / 75f).coerceIn(0.05f, 1f)
            return size.height - (size.height * norm)
        }

        if (chartType == ProgressChartType.BAR) {
            val barWidth = (slotWidth * 0.44f).coerceAtMost(26.dp.toPx())
            sessions.forEachIndexed { index, session ->
                val top = scoreToY(session.overallScore)
                val left = index * slotWidth + (slotWidth - barWidth) / 2f
                val barHeight = (size.height - top).coerceAtLeast(8.dp.toPx())

                // Subtle pillar background track
                drawRoundRect(
                    color = CardElevated.copy(alpha = 0.55f),
                    topLeft = Offset(left, 0f),
                    size = Size(barWidth, size.height),
                    cornerRadius = CornerRadius(7.dp.toPx(), 7.dp.toPx()),
                )

                // Glowing blue-to-cyan gradient bar
                drawRoundRect(
                    brush = Brush.verticalGradient(
                        listOf(Color(0xFF60A5FA), ClarityBlue, Color(0xFF1D4ED8)),
                    ),
                    topLeft = Offset(left, top),
                    size = Size(barWidth, barHeight),
                    cornerRadius = CornerRadius(7.dp.toPx(), 7.dp.toPx()),
                )
            }
        } else {
            val points = sessions.mapIndexed { index, session ->
                val x = index * slotWidth + slotWidth / 2f
                val y = scoreToY(session.overallScore)
                Offset(x, y)
            }

            if (points.size >= 2) {
                // Smooth cubic Bezier spline instead of jagged straight segments
                val smoothLine = Path().apply {
                    moveTo(points.first().x, points.first().y)
                    for (i in 0 until points.size - 1) {
                        val p0 = points[i]
                        val p1 = points[i + 1]
                        val midX = (p0.x + p1.x) / 2f
                        cubicTo(midX, p0.y, midX, p1.y, p1.x, p1.y)
                    }
                }

                val smoothArea = Path().apply {
                    addPath(smoothLine)
                    lineTo(points.last().x, size.height)
                    lineTo(points.first().x, size.height)
                    close()
                }

                drawPath(
                    path = smoothArea,
                    brush = Brush.verticalGradient(
                        listOf(ClarityBlue.copy(alpha = 0.36f), ClarityBlue.copy(alpha = 0.03f)),
                    ),
                )

                // Soft outer glow under line
                drawPath(
                    path = smoothLine,
                    color = ClarityBlue.copy(alpha = 0.25f),
                    style = Stroke(width = 7.dp.toPx(), cap = StrokeCap.Round),
                )

                drawPath(
                    path = smoothLine,
                    brush = Brush.horizontalGradient(listOf(ClarityBlue, EmeraldScore)),
                    style = Stroke(width = 3.dp.toPx(), cap = StrokeCap.Round),
                )
            }

            // Crisp glowing nodes
            points.forEach { point ->
                drawCircle(
                    color = WarmGold.copy(alpha = 0.25f),
                    radius = 9.dp.toPx(),
                    center = point,
                )
                drawCircle(
                    color = WarmGold,
                    radius = 4.5.dp.toPx(),
                    center = point,
                )
                drawCircle(
                    color = CardDark,
                    radius = 2.dp.toPx(),
                    center = point,
                )
            }
        }
    }
}

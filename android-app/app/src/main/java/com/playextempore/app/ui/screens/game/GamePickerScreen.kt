package com.playextempore.app.ui.screens.game

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.scaleIn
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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.AutoAwesome
import androidx.compose.material.icons.rounded.Casino
import androidx.compose.material.icons.rounded.Inventory2
import androidx.compose.material.icons.rounded.PlayArrow
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.playextempore.app.data.model.GameMode
import com.playextempore.app.data.model.TopicCategory
import com.playextempore.app.data.model.TopicPrompt
import com.playextempore.app.ui.theme.BorderHairline
import com.playextempore.app.ui.theme.CardDark
import com.playextempore.app.ui.theme.CardElevated
import com.playextempore.app.ui.theme.ObsidianBg
import com.playextempore.app.ui.theme.TextPrimary
import com.playextempore.app.ui.theme.TextSecondary
import com.playextempore.app.ui.theme.WarmGold
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlin.random.Random

@Composable
fun GamePickerScreen(
    gameMode: GameMode,
    wheelTopics: List<TopicPrompt>,
    revealedTopic: TopicPrompt?,
    onDrawTopic: suspend (TopicCategory?) -> TopicPrompt,
    onSelectSpecificTopic: (TopicPrompt) -> Unit,
    onContinueToPrep: () -> Unit,
    onBack: () -> Unit,
) {
    val pickerScope = rememberCoroutineScope()
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(ObsidianBg)
            .statusBarsPadding()
            .padding(horizontal = 20.dp, vertical = 12.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconButton(onClick = onBack) {
                Icon(Icons.AutoMirrored.Rounded.ArrowBack, contentDescription = "Back", tint = TextPrimary)
            }
        }

        Spacer(Modifier.height(6.dp))

        Text(
            text = gameMode.label,
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold,
            color = TextPrimary,
        )
        Text(
            text = gameMode.subtitle,
            style = MaterialTheme.typography.bodyMedium,
            color = TextSecondary,
        )

        Spacer(Modifier.height(22.dp))

        Box(
            modifier = Modifier.weight(1f).fillMaxWidth(),
            contentAlignment = Alignment.Center,
        ) {
            when (gameMode) {
                GameMode.DICE -> RealisticDiceView(
                    enabled = revealedTopic == null,
                    onRolled = { pickerScope.launch { onDrawTopic(null) } },
                )
                GameMode.WHEEL -> RealisticSpinWheelView(
                    topics = wheelTopics,
                    enabled = revealedTopic == null,
                    onLanded = { picked -> onSelectSpecificTopic(picked) },
                )
                GameMode.MYSTERY_BOX -> MysteryBoxPickerView(
                    enabled = revealedTopic == null,
                    onBoxOpened = { pickerScope.launch { onDrawTopic(null) } },
                )
                GameMode.CATEGORY -> CategoryGridView(
                    onCategoryPicked = { cat ->
                        pickerScope.launch { onDrawTopic(cat) }
                    },
                )
                GameMode.SURPRISE -> SurpriseRevealView(
                    revealed = revealedTopic != null,
                    onReveal = { pickerScope.launch { onDrawTopic(null) } },
                )
            }
        }

        AnimatedVisibility(
            visible = revealedTopic != null,
            enter = fadeIn() + scaleIn(initialScale = 0.94f),
        ) {
            revealedTopic?.let { topic ->
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(20.dp))
                        .background(CardDark)
                        .border(1.dp, WarmGold.copy(alpha = 0.45f), RoundedCornerShape(20.dp))
                        .padding(18.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    Text(
                        text = "${topic.category.label.uppercase()} • ${topic.difficulty.label.uppercase()}",
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = FontWeight.Bold,
                        color = WarmGold,
                    )
                    Text(
                        text = topic.title,
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.SemiBold,
                        color = TextPrimary,
                    )
                    Button(
                        onClick = onContinueToPrep,
                        modifier = Modifier.fillMaxWidth().height(50.dp),
                        shape = RoundedCornerShape(14.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = WarmGold,
                            contentColor = Color(0xFF1A1308),
                        ),
                    ) {
                        Icon(Icons.Rounded.PlayArrow, contentDescription = null)
                        Spacer(Modifier.width(6.dp))
                        Text("Begin Preparation", fontWeight = FontWeight.Bold)
                    }
                }
            }
        }
        Spacer(Modifier.height(10.dp))
    }
}

@Composable
private fun RealisticDiceView(enabled: Boolean, onRolled: () -> Unit) {
    val scope = rememberCoroutineScope()
    val rotZ = remember { Animatable(0f) }
    val scale = remember { Animatable(1f) }
    var face by remember { mutableIntStateOf(5) }
    var rolling by remember { mutableStateOf(false) }

    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(24.dp),
    ) {
        // 3D-shaded dark obsidian & gold-pip die matching reference image
        Box(
            modifier = Modifier
                .size(210.dp)
                .graphicsLayer {
                    rotationZ = rotZ.value
                    scaleX = scale.value
                    scaleY = scale.value
                }
                .clickable(enabled = enabled && !rolling) {
                    rolling = true
                    scope.launch {
                        scale.animateTo(1.1f, tween(120))
                        repeat(12) {
                            face = Random.nextInt(1, 7)
                            rotZ.animateTo(if (it % 2 == 0) 22f else -22f, tween(70))
                        }
                        rotZ.animateTo(0f, tween(150))
                        scale.animateTo(1f, tween(140))
                        rolling = false
                        onRolled()
                    }
                },
            contentAlignment = Alignment.Center,
        ) {
            Canvas(modifier = Modifier.fillMaxSize()) {
                val pad = 16.dp.toPx()
                val cubeSize = size.minDimension - pad * 2

                // Ambient glow behind die
                drawCircle(
                    brush = Brush.radialGradient(
                        listOf(WarmGold.copy(alpha = 0.22f), Color.Transparent),
                    ),
                    radius = size.minDimension * 0.52f,
                )

                // Soft drop shadow
                drawRoundRect(
                    color = Color.Black.copy(alpha = 0.65f),
                    topLeft = Offset(pad + 6.dp.toPx(), pad + 12.dp.toPx()),
                    size = Size(cubeSize, cubeSize),
                    cornerRadius = CornerRadius(34.dp.toPx()),
                )

                // Beveled dark obsidian body with 3D lighting gradient
                drawRoundRect(
                    brush = Brush.linearGradient(
                        colors = listOf(Color(0xFF333947), Color(0xFF151820), Color(0xFF0A0C10)),
                        start = Offset(pad, pad),
                        end = Offset(pad + cubeSize, pad + cubeSize),
                    ),
                    topLeft = Offset(pad, pad),
                    size = Size(cubeSize, cubeSize),
                    cornerRadius = CornerRadius(32.dp.toPx()),
                )

                // Specular rim highlight
                drawRoundRect(
                    brush = Brush.linearGradient(
                        colors = listOf(WarmGold.copy(alpha = 0.55f), Color.White.copy(alpha = 0.06f)),
                    ),
                    topLeft = Offset(pad, pad),
                    size = Size(cubeSize, cubeSize),
                    cornerRadius = CornerRadius(32.dp.toPx()),
                    style = Stroke(width = 2.dp.toPx()),
                )

                // Gold metallic pips
                val pipPositions = pipCoords(face, pad, cubeSize)
                pipPositions.forEach { center ->
                    drawCircle(
                        color = Color.Black.copy(alpha = 0.55f),
                        radius = 12.dp.toPx(),
                        center = Offset(center.x, center.y + 2.dp.toPx()),
                    )
                    drawCircle(
                        brush = Brush.radialGradient(
                            colors = listOf(Color(0xFFFFE1A6), WarmGold, Color(0xFF8C6226)),
                            center = Offset(center.x - 3.dp.toPx(), center.y - 3.dp.toPx()),
                            radius = 14.dp.toPx(),
                        ),
                        radius = 11.dp.toPx(),
                        center = center,
                    )
                }
            }
        }

        // Bottom pill button matching reference Step 2
        Row(
            modifier = Modifier
                .clip(RoundedCornerShape(14.dp))
                .background(CardDark)
                .border(1.dp, BorderHairline, RoundedCornerShape(14.dp))
                .clickable(enabled = enabled && !rolling) {
                    rolling = true
                    scope.launch {
                        repeat(12) {
                            face = Random.nextInt(1, 7)
                            rotZ.animateTo(if (it % 2 == 0) 22f else -22f, tween(70))
                        }
                        rotZ.animateTo(0f, tween(140))
                        rolling = false
                        onRolled()
                    }
                }
                .padding(horizontal = 24.dp, vertical = 14.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(Icons.Rounded.Casino, contentDescription = null, tint = WarmGold)
            Spacer(Modifier.width(10.dp))
            Text(
                text = if (rolling) "Rolling..." else if (enabled) "Tap to roll" else "Rolled a $face",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.SemiBold,
                color = TextPrimary,
            )
        }
    }
}

private fun pipCoords(face: Int, pad: Float, cubeSize: Float): List<Offset> {
    val l = pad + cubeSize * 0.27f
    val c = pad + cubeSize * 0.50f
    val r = pad + cubeSize * 0.73f
    return when (face) {
        1 -> listOf(Offset(c, c))
        2 -> listOf(Offset(l, l), Offset(r, r))
        3 -> listOf(Offset(l, l), Offset(c, c), Offset(r, r))
        4 -> listOf(Offset(l, l), Offset(r, l), Offset(l, r), Offset(r, r))
        5 -> listOf(Offset(l, l), Offset(r, l), Offset(c, c), Offset(l, r), Offset(r, r))
        else -> listOf(Offset(l, l), Offset(r, l), Offset(l, c), Offset(r, c), Offset(l, r), Offset(r, r))
    }
}

@Composable
private fun RealisticSpinWheelView(
    topics: List<TopicPrompt>,
    enabled: Boolean,
    onLanded: (TopicPrompt) -> Unit,
) {
    val scope = rememberCoroutineScope()
    val rotation = remember { Animatable(0f) }
    var spinning by remember { mutableStateOf(false) }

    val sliceColors = listOf(
        Color(0xFF1A2233),
        Color(0xFF282018),
        Color(0xFF162724),
        Color(0xFF231C30),
        Color(0xFF1C2536),
        Color(0xFF2C2216),
    )

    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(20.dp),
    ) {
        Box(modifier = Modifier.size(276.dp), contentAlignment = Alignment.Center) {
            Canvas(modifier = Modifier.fillMaxSize().padding(12.dp)) {
                val diameter = size.minDimension
                val topLeft = Offset((size.width - diameter) / 2f, (size.height - diameter) / 2f)

                // Outer golden aura
                drawCircle(
                    brush = Brush.radialGradient(listOf(WarmGold.copy(alpha = 0.2f), Color.Transparent)),
                    radius = diameter * 0.56f,
                )

                // Rotating slices
                val count = topics.size.coerceAtLeast(6)
                val sweep = 360f / count
                rotate(rotation.value) {
                    for (i in 0 until count) {
                        drawArc(
                            color = sliceColors[i % sliceColors.size],
                            startAngle = i * sweep - 90f,
                            sweepAngle = sweep,
                            useCenter = true,
                            topLeft = topLeft,
                            size = Size(diameter, diameter),
                        )
                        // Gold divider lines
                        drawArc(
                            color = WarmGold.copy(alpha = 0.35f),
                            startAngle = i * sweep - 90f,
                            sweepAngle = sweep,
                            useCenter = true,
                            topLeft = topLeft,
                            size = Size(diameter, diameter),
                            style = Stroke(width = 1.5.dp.toPx()),
                        )
                    }
                    // Peg studs on rim
                    for (i in 0 until count) {
                        val angleRad = Math.toRadians((i * sweep - 90f).toDouble())
                        val r = diameter * 0.46f
                        val cx = size.width / 2f + (r * kotlin.math.cos(angleRad)).toFloat()
                        val cy = size.height / 2f + (r * kotlin.math.sin(angleRad)).toFloat()
                        drawCircle(color = WarmGold, radius = 4.dp.toPx(), center = Offset(cx, cy))
                    }
                }

                // Metallic outer bezel
                drawCircle(
                    brush = Brush.linearGradient(listOf(WarmGold, Color(0xFF7D5C2B), WarmGold)),
                    radius = diameter / 2f,
                    style = Stroke(width = 5.dp.toPx()),
                )
            }

            // Top golden pointer triangle
            Canvas(
                modifier = Modifier
                    .align(Alignment.TopCenter)
                    .size(22.dp),
            ) {
                val path = Path().apply {
                    moveTo(size.width / 2f, size.height)
                    lineTo(0f, 0f)
                    lineTo(size.width, 0f)
                    close()
                }
                drawPath(path, color = WarmGold)
            }

            // Center metallic SPIN hub
            Box(
                modifier = Modifier
                    .size(74.dp)
                    .clip(CircleShape)
                    .background(
                        Brush.radialGradient(listOf(Color(0xFFF6D59B), WarmGold, Color(0xFF8C6226))),
                    )
                    .border(2.dp, Color(0xFF151922), CircleShape)
                    .clickable(enabled = enabled && !spinning) {
                        spinning = true
                        scope.launch {
                            val extra = 1440f + Random.nextInt(40, 340)
                            val target = rotation.value + extra
                            rotation.animateTo(
                                targetValue = target,
                                animationSpec = tween(2500, easing = FastOutSlowInEasing),
                            )
                            spinning = false
                            val sliceAngle = 360f / topics.size.coerceAtLeast(1)
                            val normalized = ((rotation.value % 360f) + 360f) % 360f
                            val idx = (((360f - normalized) % 360f) / sliceAngle).toInt()
                                .coerceIn(0, (topics.size - 1).coerceAtLeast(0))
                            if (topics.isNotEmpty()) {
                                onLanded(topics[idx])
                            }
                        }
                    },
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = if (spinning) "..." else "SPIN",
                    fontWeight = FontWeight.Black,
                    color = Color(0xFF1A1308),
                    style = MaterialTheme.typography.titleSmall,
                )
            }
        }

        Text(
            text = if (spinning) "Selecting your surprise topic..." else "Tap SPIN to reveal your topic",
            style = MaterialTheme.typography.bodySmall,
            color = TextSecondary,
        )
    }
}

@Composable
private fun MysteryBoxPickerView(enabled: Boolean, onBoxOpened: () -> Unit) {
    val scope = rememberCoroutineScope()
    var pickedIndex by remember { mutableIntStateOf(-1) }
    val flip = remember { Animatable(0f) }

    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(20.dp),
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(12.dp, Alignment.CenterHorizontally),
        ) {
            (0..2).forEach { index ->
                val isPicked = pickedIndex == index
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .height(152.dp)
                        .graphicsLayer {
                            rotationY = if (isPicked) flip.value else 0f
                            cameraDistance = 12f * density
                        }
                        .clip(RoundedCornerShape(20.dp))
                        .background(if (isPicked) CardElevated else CardDark)
                        .border(
                            width = 1.dp,
                            color = if (isPicked) WarmGold else BorderHairline,
                            shape = RoundedCornerShape(20.dp),
                        )
                        .clickable(enabled = enabled && pickedIndex == -1) {
                            pickedIndex = index
                            scope.launch {
                                flip.animateTo(180f, tween(520))
                                delay(120)
                                onBoxOpened()
                            }
                        },
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Icon(
                        Icons.Rounded.Inventory2,
                        contentDescription = null,
                        tint = WarmGold,
                        modifier = Modifier.size(36.dp),
                    )
                    Spacer(Modifier.height(10.dp))
                    Text(
                        text = if (isPicked) "Opened" else "Box ${index + 1}",
                        style = MaterialTheme.typography.labelLarge,
                        color = TextPrimary,
                    )
                }
            }
        }
        Text(
            text = "Tap any mystery box to unlock a hidden topic",
            style = MaterialTheme.typography.bodySmall,
            color = TextSecondary,
            textAlign = TextAlign.Center,
        )
    }
}

@Composable
private fun CategoryGridView(onCategoryPicked: (TopicCategory) -> Unit) {
    val categories = TopicCategory.entries.filter { it != TopicCategory.RANDOM }
    LazyVerticalGrid(
        columns = GridCells.Fixed(2),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
        modifier = Modifier.fillMaxSize(),
    ) {
        items(categories) { category ->
            Box(
                modifier = Modifier
                    .height(68.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .background(CardDark)
                    .border(1.dp, BorderHairline, RoundedCornerShape(16.dp))
                    .clickable { onCategoryPicked(category) }
                    .padding(horizontal = 14.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = category.label,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Medium,
                    color = TextPrimary,
                )
            }
        }
    }
}

@Composable
private fun SurpriseRevealView(revealed: Boolean, onReveal: () -> Unit) {
    LaunchedEffect(Unit) {
        if (!revealed) {
            delay(500)
            onReveal()
        }
    }
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Box(
            modifier = Modifier
                .size(100.dp)
                .clip(CircleShape)
                .background(CardDark)
                .border(1.dp, WarmGold.copy(alpha = 0.5f), CircleShape),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                Icons.Rounded.AutoAwesome,
                contentDescription = null,
                tint = WarmGold,
                modifier = Modifier.size(44.dp),
            )
        }
        Text(
            text = if (revealed) "Topic drawn!" else "Picking an unexpected topic...",
            style = MaterialTheme.typography.bodyMedium,
            color = TextSecondary,
        )
    }
}

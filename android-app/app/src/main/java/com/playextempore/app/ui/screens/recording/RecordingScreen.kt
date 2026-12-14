package com.playextempore.app.ui.screens.recording

import android.Manifest
import android.content.pm.PackageManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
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
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.Description
import androidx.compose.material.icons.rounded.Pause
import androidx.compose.material.icons.rounded.PlayArrow
import androidx.compose.material.icons.rounded.Refresh
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.playextempore.app.data.local.WavAudioRecorder
import com.playextempore.app.data.model.TopicPrompt
import com.playextempore.app.ui.theme.BorderHairline
import com.playextempore.app.ui.theme.CardDark
import com.playextempore.app.ui.theme.ClarityBlue
import com.playextempore.app.ui.theme.CoralStop
import com.playextempore.app.ui.theme.ObsidianBg
import com.playextempore.app.ui.theme.TextPrimary
import com.playextempore.app.ui.theme.TextSecondary
import com.playextempore.app.ui.theme.WarmGold
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.io.File
import kotlin.math.sin

@Composable
fun RecordingScreen(
    topic: TopicPrompt,
    durationSec: Int,
    analysisError: String?,
    onAnalyzeRecording: suspend (audioFile: File) -> Boolean,
    onAnalysisSucceeded: () -> Unit,
    onUseOfflineDemo: (elapsedSec: Int) -> Unit,
    onBack: () -> Unit,
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()

    var remainingSec by remember { mutableIntStateOf(durationSec) }
    var isPaused by remember { mutableStateOf(false) }
    var isTranscribing by remember { mutableStateOf(false) }
    var isUploading by remember { mutableStateOf(false) }
    var amplitude by remember { mutableFloatStateOf(0.2f) }
    var wavePhase by remember { mutableFloatStateOf(0f) }

    val audioFile = remember { File(context.cacheDir, "extempore_attempt.wav") }
    val recorder = remember { WavAudioRecorder(audioFile) }

    var hasMicPermission by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) ==
                PackageManager.PERMISSION_GRANTED,
        )
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission(),
    ) { granted ->
        hasMicPermission = granted
    }

    LaunchedEffect(Unit) {
        if (!hasMicPermission) {
            permissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
        }
    }

    DisposableEffect(hasMicPermission) {
        if (hasMicPermission) {
            recorder.start { level -> amplitude = level }
        }
        onDispose { recorder.stop() }
    }

    // Smooth waveform loop
    LaunchedEffect(isPaused, isTranscribing) {
        while (!isPaused && !isTranscribing) {
            delay(50)
            wavePhase += 0.28f
        }
    }

    // Countdown loop
    LaunchedEffect(isPaused, isTranscribing) {
        while (remainingSec > 0 && !isPaused && !isTranscribing) {
            delay(1000)
            remainingSec -= 1
        }
        if (remainingSec == 0 && !isTranscribing) {
            recorder.stop()
            isTranscribing = true
        }
    }

    // Real upload & transcription when Transcribing screen opens
    LaunchedEffect(isTranscribing) {
        if (isTranscribing && !isUploading) {
            isUploading = true
            val ok = onAnalyzeRecording(audioFile)
            isUploading = false
            if (ok) {
                onAnalysisSucceeded()
            }
        }
    }

    if (isTranscribing) {
        TranscribingView(
            topic = topic,
            isUploading = isUploading,
            error = analysisError,
            onRetry = {
                scope.launch {
                    isUploading = true
                    val ok = onAnalyzeRecording(audioFile)
                    isUploading = false
                    if (ok) onAnalysisSucceeded()
                }
            },
            onFallbackDemo = {
                onUseOfflineDemo(durationSec - remainingSec)
            },
        )
        return
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(ObsidianBg)
            .statusBarsPadding()
            .padding(horizontal = 20.dp, vertical = 12.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.SpaceBetween,
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconButton(
                onClick = {
                    recorder.stop()
                    onBack()
                },
            ) {
                Icon(Icons.AutoMirrored.Rounded.ArrowBack, contentDescription = "Back", tint = TextPrimary)
            }
        }

        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            Text(
                text = if (isPaused) "Paused" else "Speaking...",
                style = MaterialTheme.typography.headlineMedium,
                fontWeight = FontWeight.Bold,
                color = TextPrimary,
            )
            Text(
                text = if (hasMicPermission) "Recording 16kHz audio" else "Mic permission needed",
                style = MaterialTheme.typography.bodyMedium,
                color = TextSecondary,
            )
            Spacer(Modifier.height(4.dp))
            Text(
                text = topic.title,
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.Medium,
                color = WarmGold,
                textAlign = TextAlign.Center,
                modifier = Modifier.padding(horizontal = 12.dp),
            )
        }

        // Multi-bar Coral/Gold Live Audio Waveform
        Canvas(
            modifier = Modifier
                .fillMaxWidth()
                .height(120.dp)
                .padding(horizontal = 8.dp),
        ) {
            val barCount = 34
            val spacing = size.width / barCount
            val barWidth = (spacing * 0.48f).coerceAtLeast(3.dp.toPx())
            val centerY = size.height / 2f

            for (i in 0 until barCount) {
                val distFromCenter = kotlin.math.abs(i - barCount / 2f) / (barCount / 2f)
                val envelope = (1f - distFromCenter * 0.65f)
                val wave = (0.35f + 0.65f * kotlin.math.abs(sin(wavePhase + i * 0.42f)))
                val energy = if (isPaused) 0.14f else (0.28f + amplitude * 0.9f).coerceAtMost(1f)
                val barHeight = (size.height * 0.88f * envelope * wave * energy).coerceAtLeast(8.dp.toPx())

                drawRoundRect(
                    brush = Brush.verticalGradient(
                        listOf(CoralStop, WarmGold, CoralStop),
                    ),
                    topLeft = Offset(i * spacing + (spacing - barWidth) / 2f, centerY - barHeight / 2f),
                    size = Size(barWidth, barHeight),
                    cornerRadius = CornerRadius(barWidth / 2f),
                )
            }
        }

        // Time Remaining
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(
                text = String.format("%02d:%02d", remainingSec / 60, remainingSec % 60),
                style = MaterialTheme.typography.displayMedium,
                fontWeight = FontWeight.SemiBold,
                color = TextPrimary,
            )
            Text(
                text = "time remaining",
                style = MaterialTheme.typography.bodySmall,
                color = TextSecondary,
            )
        }

        // Controls: Pause | Prominent Red Stop | Restart
        Row(
            modifier = Modifier.fillMaxWidth().padding(bottom = 16.dp),
            horizontalArrangement = Arrangement.SpaceEvenly,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconButton(
                onClick = {
                    val nextPaused = !isPaused
                    isPaused = nextPaused
                    recorder.setPaused(nextPaused)
                },
                modifier = Modifier
                    .size(54.dp)
                    .clip(CircleShape)
                    .background(CardDark)
                    .border(1.dp, BorderHairline, CircleShape),
            ) {
                Icon(
                    imageVector = if (isPaused) Icons.Rounded.PlayArrow else Icons.Rounded.Pause,
                    contentDescription = if (isPaused) "Resume" else "Pause",
                    tint = TextPrimary,
                )
            }

            Box(
                modifier = Modifier
                    .size(76.dp)
                    .clip(CircleShape)
                    .background(CoralStop)
                    .clickable {
                        recorder.stop()
                        isTranscribing = true
                    },
                contentAlignment = Alignment.Center,
            ) {
                Box(
                    modifier = Modifier
                        .size(24.dp)
                        .clip(RoundedCornerShape(6.dp))
                        .background(Color.White),
                )
            }

            IconButton(
                onClick = {
                    remainingSec = durationSec
                    isPaused = false
                    if (hasMicPermission) {
                        recorder.restart { level -> amplitude = level }
                    }
                },
                modifier = Modifier
                    .size(54.dp)
                    .clip(CircleShape)
                    .background(CardDark)
                    .border(1.dp, BorderHairline, CircleShape),
            ) {
                Icon(
                    imageVector = Icons.Rounded.Refresh,
                    contentDescription = "Restart",
                    tint = TextPrimary,
                )
            }
        }
    }
}

@Composable
private fun TranscribingView(
    topic: TopicPrompt,
    isUploading: Boolean,
    error: String?,
    onRetry: () -> Unit,
    onFallbackDemo: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(ObsidianBg)
            .statusBarsPadding()
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center,
    ) {
        Text(
            text = if (error != null && !isUploading) "Upload Paused" else "Transcribing...",
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold,
            color = TextPrimary,
        )
        Spacer(Modifier.height(6.dp))
        Text(
            text = if (error != null && !isUploading) {
                "Could not reach your FastAPI backend"
            } else {
                "Converting speech to text & analyzing audio"
            },
            style = MaterialTheme.typography.bodyMedium,
            color = TextSecondary,
            textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(28.dp))
        Box(
            modifier = Modifier
                .size(72.dp)
                .clip(RoundedCornerShape(18.dp))
                .background(CardDark)
                .border(1.dp, BorderHairline, RoundedCornerShape(18.dp)),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                Icons.Rounded.Description,
                contentDescription = null,
                tint = if (error != null && !isUploading) CoralStop else ClarityBlue,
                modifier = Modifier.size(36.dp),
            )
        }
        Spacer(Modifier.height(20.dp))
        if (isUploading) {
            LinearProgressIndicator(
                modifier = Modifier.width(190.dp).height(6.dp).clip(RoundedCornerShape(50)),
                color = ClarityBlue,
                trackColor = BorderHairline,
            )
        }
        Spacer(Modifier.height(28.dp))
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(18.dp))
                .background(CardDark)
                .border(1.dp, BorderHairline, RoundedCornerShape(18.dp))
                .padding(18.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Text(
                text = "Topic: ${topic.title}",
                style = MaterialTheme.typography.labelMedium,
                color = WarmGold,
            )
            if (error != null && !isUploading) {
                Text(
                    text = error,
                    style = MaterialTheme.typography.bodySmall,
                    color = CoralStop,
                )
            } else {
                Text(
                    text = "Running Whisper speech-to-text, Librosa pause/pitch metrics, and AI coaching...",
                    style = MaterialTheme.typography.bodyMedium,
                    color = TextSecondary,
                )
            }
        }

        if (error != null && !isUploading) {
            Spacer(Modifier.height(18.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                OutlinedButton(
                    onClick = onFallbackDemo,
                    modifier = Modifier.weight(1f).height(48.dp),
                    shape = RoundedCornerShape(14.dp),
                ) {
                    Text("Demo Result")
                }
                Button(
                    onClick = onRetry,
                    modifier = Modifier.weight(1f).height(48.dp),
                    shape = RoundedCornerShape(14.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = WarmGold, contentColor = Color(0xFF1A1308)),
                ) {
                    Text("Retry", fontWeight = FontWeight.Bold)
                }
            }
        }
    }
}

package com.playextempore.app.viewmodel

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import com.playextempore.app.data.model.Difficulty
import com.playextempore.app.data.model.GameMode
import com.playextempore.app.data.model.InsightsRange
import com.playextempore.app.data.model.ProgressChartType
import com.playextempore.app.data.model.SessionResultUi
import com.playextempore.app.data.model.TopicCategory
import com.playextempore.app.data.model.TopicPrompt
import com.playextempore.app.data.remote.BackendApiClient
import com.playextempore.app.data.repository.MockSpeakingRepository
import com.playextempore.app.data.repository.SpeakingRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File

class PlayExtemporeViewModel(
    private val repository: SpeakingRepository = MockSpeakingRepository(),
) : ViewModel() {

    // Defaults: Easy difficulty, 60s speaking, 30s preparation
    var selectedDifficulty by mutableStateOf(Difficulty.EASY)
        private set

    var selectedCategory by mutableStateOf(TopicCategory.RANDOM)
        private set

    var speakingDurationSec by mutableIntStateOf(60)
        private set

    var prepTimeSec by mutableIntStateOf(30)
        private set

    // Points to FastAPI running on your Mac over local Wi-Fi (editable in Settings)
    var backendUrl by mutableStateOf("http://192.168.1.150:8000")
        private set

    var selectedGameMode by mutableStateOf(GameMode.WHEEL)
        private set

    var currentTopic by mutableStateOf<TopicPrompt?>(null)
        private set

    var latestResult by mutableStateOf<SessionResultUi?>(null)
        private set

    var history by mutableStateOf(repository.getAttemptHistory())
        private set

    var insightsRange by mutableStateOf(InsightsRange.WEEKLY)
        private set

    var chartType by mutableStateOf(ProgressChartType.BAR)
        private set

    var analysisError by mutableStateOf<String?>(null)
        private set

    var liveTopicsStatus by mutableStateOf<String?>(null)
        private set

    var isRefreshingTopics by mutableStateOf(false)
        private set

    fun selectDifficulty(difficulty: Difficulty) {
        selectedDifficulty = difficulty
        if (prepTimeSec > difficulty.maxPrepSec) {
            prepTimeSec = difficulty.maxPrepSec
        }
    }

    fun selectCategory(category: TopicCategory) {
        selectedCategory = category
    }

    fun updateSpeakingDuration(seconds: Int) {
        speakingDurationSec = seconds.coerceIn(30, 120)
    }

    fun updatePrepTime(seconds: Int) {
        prepTimeSec = seconds.coerceIn(0, selectedDifficulty.maxPrepSec)
    }

    fun updateBackendUrl(url: String) {
        backendUrl = url.trim()
    }

    fun startChallengeMode(mode: GameMode) {
        selectedGameMode = mode
        currentTopic = null
        analysisError = null
    }

    fun topicsForWheel(): List<TopicPrompt> =
        repository.getTopics(selectedDifficulty, selectedCategory).shuffled().take(6)

    fun drawSurpriseTopic(overrideCategory: TopicCategory? = null): TopicPrompt {
        val cat = overrideCategory ?: selectedCategory
        val picked = repository.pickSurpriseTopic(selectedDifficulty, cat)
        currentTopic = picked
        return picked
    }

    suspend fun drawTopicPreferLive(overrideCategory: TopicCategory? = null): TopicPrompt {
        val cat = overrideCategory ?: selectedCategory
        val remote = try {
            withContext(Dispatchers.IO) {
                BackendApiClient.fetchSurpriseTopic(backendUrl, selectedDifficulty, cat)
            }
        } catch (_: Exception) {
            null
        }
        val chosen = remote ?: repository.pickSurpriseTopic(selectedDifficulty, cat)
        currentTopic = chosen
        return chosen
    }

    suspend fun refreshLiveWorldTopics() {
        isRefreshingTopics = true
        liveTopicsStatus = null
        try {
            val (added, total) = withContext(Dispatchers.IO) {
                BackendApiClient.refreshLiveTopics(backendUrl)
            }
            liveTopicsStatus = if (added > 0) {
                "Added $added new live-world topics ($total total in DB)"
            } else {
                "Topic bank up to date ($total topics in DB)"
            }
        } catch (e: Exception) {
            liveTopicsStatus = "Could not reach backend to refresh live topics"
        } finally {
            isRefreshingTopics = false
        }
    }

    fun setChosenTopic(topic: TopicPrompt) {
        currentTopic = topic
    }

    suspend fun analyzeLiveRecording(audioFile: File): Boolean {
        val topic = currentTopic ?: drawSurpriseTopic()
        analysisError = null
        return try {
            val result = withContext(Dispatchers.IO) {
                BackendApiClient.analyzeAudio(
                    baseUrl = backendUrl,
                    wavFile = audioFile,
                    topic = topic,
                    gameMode = selectedGameMode,
                    targetDurationSec = speakingDurationSec,
                )
            }
            latestResult = result
            history = history + result
            true
        } catch (e: Exception) {
            analysisError = e.message ?: "Could not reach backend at $backendUrl"
            false
        }
    }

    fun useOfflineFallbackResult(actualDurationSec: Int) {
        val topic = currentTopic ?: drawSurpriseTopic()
        val result = repository.analyzeMockSession(
            topic = topic,
            gameMode = selectedGameMode,
            durationSec = actualDurationSec.coerceAtLeast(5),
        )
        latestResult = result
        history = repository.getAttemptHistory()
        analysisError = null
    }

    suspend fun refreshRemoteHistory() {
        try {
            val remote = withContext(Dispatchers.IO) {
                BackendApiClient.fetchHistory(backendUrl)
            }
            val validRemote = remote.filter { it.wordsPerMinute > 0 }
            if (validRemote.isNotEmpty()) {
                history = validRemote
            }
        } catch (_: Exception) {
        }
    }

    fun openHistoryResult(result: SessionResultUi) {
        latestResult = result
    }

    fun selectInsightsRange(range: InsightsRange) {
        insightsRange = range
    }

    fun toggleChartType() {
        chartType = if (chartType == ProgressChartType.BAR) {
            ProgressChartType.LINE
        } else {
            ProgressChartType.BAR
        }
    }
}

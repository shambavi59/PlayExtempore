package com.playextempore.app

import android.graphics.Color as AndroidColor
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Insights
import androidx.compose.material.icons.rounded.Mic
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import com.playextempore.app.ui.screens.game.GamePickerScreen
import com.playextempore.app.ui.screens.home.HomeScreen
import com.playextempore.app.ui.screens.home.SessionSettingsSheet
import com.playextempore.app.ui.screens.prep.PrepScreen
import com.playextempore.app.ui.screens.progress.ProgressScreen
import com.playextempore.app.ui.screens.recording.RecordingScreen
import com.playextempore.app.ui.screens.results.ResultsScreen
import com.playextempore.app.ui.theme.CardDark
import com.playextempore.app.ui.theme.ObsidianBg
import com.playextempore.app.ui.theme.PlayExtemporeTheme
import com.playextempore.app.ui.theme.TextSecondary
import com.playextempore.app.ui.theme.WarmGold
import com.playextempore.app.viewmodel.PlayExtemporeViewModel
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Dark system bar styling prevents header overlap behind light status bar icons
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.dark(AndroidColor.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.dark(AndroidColor.TRANSPARENT),
        )
        setContent {
            PlayExtemporeTheme {
                PlayExtemporeApp()
            }
        }
    }
}

@Composable
private fun PlayExtemporeApp(vm: PlayExtemporeViewModel = viewModel()) {
    val navController = rememberNavController()
    val backStackEntry by navController.currentBackStackEntryAsState()
    val currentRoute = backStackEntry?.destination?.route
    var showSettings by remember { mutableStateOf(false) }

    val showBottomBar = currentRoute == "practice" || currentRoute == "insights"

    Scaffold(
        modifier = Modifier.fillMaxSize(),
        containerColor = ObsidianBg,
        bottomBar = {
            if (showBottomBar) {
                NavigationBar(containerColor = CardDark) {
                    NavigationBarItem(
                        selected = currentRoute == "practice",
                        onClick = {
                            navController.navigate("practice") {
                                popUpTo("practice") { inclusive = true }
                                launchSingleTop = true
                            }
                        },
                        icon = { Icon(Icons.Rounded.Mic, contentDescription = "Practice") },
                        label = { Text("Practice") },
                        colors = NavigationBarItemDefaults.colors(
                            selectedIconColor = WarmGold,
                            selectedTextColor = WarmGold,
                            unselectedIconColor = TextSecondary,
                            unselectedTextColor = TextSecondary,
                            indicatorColor = WarmGold.copy(alpha = 0.14f),
                        ),
                    )
                    NavigationBarItem(
                        selected = currentRoute == "insights",
                        onClick = {
                            navController.navigate("insights") {
                                popUpTo("practice")
                                launchSingleTop = true
                            }
                        },
                        icon = { Icon(Icons.Rounded.Insights, contentDescription = "Insights") },
                        label = { Text("Insights") },
                        colors = NavigationBarItemDefaults.colors(
                            selectedIconColor = WarmGold,
                            selectedTextColor = WarmGold,
                            unselectedIconColor = TextSecondary,
                            unselectedTextColor = TextSecondary,
                            indicatorColor = WarmGold.copy(alpha = 0.14f),
                        ),
                    )
                }
            }
        },
    ) { innerPadding ->
        Box(modifier = Modifier.fillMaxSize().padding(innerPadding)) {
            NavHost(navController = navController, startDestination = "practice") {
                composable("practice") {
                    HomeScreen(
                        onOpenSettings = { showSettings = true },
                        onSelectGameMode = { mode ->
                            vm.startChallengeMode(mode)
                            navController.navigate("game")
                        },
                    )
                }
                composable("insights") {
                    androidx.compose.runtime.LaunchedEffect(Unit) {
                        vm.refreshRemoteHistory()
                    }
                    ProgressScreen(
                        history = vm.history,
                        selectedRange = vm.insightsRange,
                        chartType = vm.chartType,
                        onSelectRange = vm::selectInsightsRange,
                        onToggleChartType = vm::toggleChartType,
                        onOpenSessionResult = { session ->
                            vm.openHistoryResult(session)
                            navController.navigate("results")
                        },
                    )
                }
                composable("game") {
                    val wheelTopics = remember(vm.selectedDifficulty, vm.selectedCategory) {
                        vm.topicsForWheel()
                    }
                    GamePickerScreen(
                        gameMode = vm.selectedGameMode,
                        wheelTopics = wheelTopics,
                        revealedTopic = vm.currentTopic,
                        onDrawTopic = { overrideCategory -> vm.drawTopicPreferLive(overrideCategory) },
                        onSelectSpecificTopic = vm::setChosenTopic,
                        onContinueToPrep = {
                            if (vm.prepTimeSec > 0) {
                                navController.navigate("prep")
                            } else {
                                navController.navigate("recording")
                            }
                        },
                        onBack = { navController.popBackStack() },
                    )
                }
                composable("prep") {
                    val topic = vm.currentTopic ?: vm.drawSurpriseTopic()
                    PrepScreen(
                        topic = topic,
                        prepSeconds = vm.prepTimeSec,
                        onStartSpeakingNow = {
                            navController.navigate("recording") {
                                popUpTo("prep") { inclusive = true }
                            }
                        },
                        onBack = { navController.popBackStack() },
                    )
                }
                composable("recording") {
                    val topic = vm.currentTopic ?: vm.drawSurpriseTopic()
                    RecordingScreen(
                        topic = topic,
                        durationSec = vm.speakingDurationSec,
                        analysisError = vm.analysisError,
                        onAnalyzeRecording = { audioFile ->
                            vm.analyzeLiveRecording(audioFile)
                        },
                        onAnalysisSucceeded = {
                            navController.navigate("results") {
                                popUpTo("practice")
                            }
                        },
                        onUseOfflineDemo = { elapsed ->
                            vm.useOfflineFallbackResult(elapsed)
                            navController.navigate("results") {
                                popUpTo("practice")
                            }
                        },
                        onBack = { navController.popBackStack() },
                    )
                }
                composable("results") {
                    val result = vm.latestResult ?: vm.history.last()
                    ResultsScreen(
                        result = result,
                        onPracticeAgain = {
                            navController.popBackStack("practice", inclusive = false)
                        },
                        onViewInsights = {
                            navController.navigate("insights") {
                                popUpTo("practice")
                                launchSingleTop = true
                            }
                        },
                    )
                }
            }
        }
    }

    if (showSettings) {
        val settingsScope = androidx.compose.runtime.rememberCoroutineScope()
        SessionSettingsSheet(
            selectedDifficulty = vm.selectedDifficulty,
            selectedCategory = vm.selectedCategory,
            speakingDurationSec = vm.speakingDurationSec,
            prepTimeSec = vm.prepTimeSec,
            backendUrl = vm.backendUrl,
            isRefreshingTopics = vm.isRefreshingTopics,
            liveTopicsStatus = vm.liveTopicsStatus,
            onSelectDifficulty = vm::selectDifficulty,
            onSelectCategory = vm::selectCategory,
            onUpdateSpeakingDuration = vm::updateSpeakingDuration,
            onUpdatePrepTime = vm::updatePrepTime,
            onUpdateBackendUrl = vm::updateBackendUrl,
            onRefreshLiveTopics = {
                settingsScope.launch { vm.refreshLiveWorldTopics() }
            },
            onDismiss = { showSettings = false },
        )
    }
}

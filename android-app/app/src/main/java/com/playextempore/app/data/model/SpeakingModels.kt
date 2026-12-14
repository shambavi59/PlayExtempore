package com.playextempore.app.data.model

enum class GameMode(val label: String, val subtitle: String) {
    CATEGORY("Select Category", "Choose a theme first"),
    DICE("Roll the Dice", "Let fate decide"),
    SURPRISE("Surprise Me", "Instant mystery prompt"),
    MYSTERY_BOX("Mystery Box", "Pick a hidden box"),
    WHEEL("Spin the Wheel", "Spin for your challenge"),
}

enum class Difficulty(val label: String, val maxPrepSec: Int) {
    EASY("Easy", 30),
    MEDIUM("Medium", 60),
    HARD("Hard", 90),
}

enum class TopicCategory(val label: String) {
    RANDOM("Random"),
    PERSONAL("Personal"),
    TECHNOLOGY("Technology"),
    EDUCATION("Education"),
    STARTUPS("Startups"),
    HEALTH("Health"),
    ENVIRONMENT("Environment"),
    SOCIETY("Society"),
    WORKPLACE("Workplace"),
    CREATIVITY("Creativity"),
}

enum class InsightsRange(val label: String) {
    WEEKLY("Weekly"),
    MONTHLY("Monthly"),
    ALL("All"),
}

enum class ProgressChartType { BAR, LINE }

data class TopicPrompt(
    val id: Int,
    val title: String,
    val category: TopicCategory,
    val difficulty: Difficulty,
    val hint: String,
)

data class GrammarIssueUi(
    val original: String,
    val corrected: String,
    val explanation: String,
)

data class VocabularyUpgradeUi(
    val usedPhrase: String,
    val alternatives: List<String>,
    val exampleSentence: String,
)

data class SessionResultUi(
    val id: Int,
    val topic: TopicPrompt,
    val gameMode: GameMode,
    val durationSec: Int,
    val transcript: String,
    val wordsPerMinute: Int,
    val pauseCount: Int,
    val fluencyScore: Int,
    val clarityScore: Int,
    val vocabularyScore: Int,
    val grammarScore: Int,
    val relevanceScore: Int = 85,
    val overallScore: Int,
    val grammarIssues: List<GrammarIssueUi>,
    val vocabularyUpgrades: List<VocabularyUpgradeUi>,
    val keySuggestion: String,
    val dateLabel: String,
    val dayShort: String,
)

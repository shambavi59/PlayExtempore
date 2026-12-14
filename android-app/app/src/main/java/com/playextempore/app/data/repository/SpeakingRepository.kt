package com.playextempore.app.data.repository

import com.playextempore.app.data.model.Difficulty
import com.playextempore.app.data.model.GameMode
import com.playextempore.app.data.model.GrammarIssueUi
import com.playextempore.app.data.model.SessionResultUi
import com.playextempore.app.data.model.TopicCategory
import com.playextempore.app.data.model.TopicPrompt
import com.playextempore.app.data.model.VocabularyUpgradeUi

interface SpeakingRepository {
    fun pickSurpriseTopic(difficulty: Difficulty, category: TopicCategory): TopicPrompt
    fun getTopics(difficulty: Difficulty, category: TopicCategory): List<TopicPrompt>
    fun analyzeMockSession(topic: TopicPrompt, gameMode: GameMode, durationSec: Int): SessionResultUi
    fun getAttemptHistory(): List<SessionResultUi>
}

class MockSpeakingRepository : SpeakingRepository {
    private val topics = listOf(
        TopicPrompt(1, "Introduce yourself in 60 seconds", TopicCategory.PERSONAL, Difficulty.EASY, "Cover your strengths, passions, and one memorable goal."),
        TopicPrompt(2, "Talk about your hometown", TopicCategory.PERSONAL, Difficulty.EASY, "Describe what makes its culture or food special."),
        TopicPrompt(3, "A person who inspires you", TopicCategory.PERSONAL, Difficulty.EASY, "Focus on one habit or value you admire."),
        TopicPrompt(4, "Your biggest strength", TopicCategory.PERSONAL, Difficulty.MEDIUM, "Give a brief real example of how it helped you."),
        TopicPrompt(5, "A challenge that changed you", TopicCategory.PERSONAL, Difficulty.HARD, "Explain what shifted in your mindset."),

        TopicPrompt(6, "Is AI replacing jobs?", TopicCategory.TECHNOLOGY, Difficulty.EASY, "Balance automation risks with new opportunities."),
        TopicPrompt(7, "Your favorite tech app and why", TopicCategory.TECHNOLOGY, Difficulty.EASY, "Mention what problem it solves cleanly."),
        TopicPrompt(8, "Future of Artificial Intelligence", TopicCategory.TECHNOLOGY, Difficulty.MEDIUM, "Think about education, healthcare, or daily life."),
        TopicPrompt(9, "Pros and cons of social media", TopicCategory.TECHNOLOGY, Difficulty.MEDIUM, "Compare connection against attention span."),
        TopicPrompt(10, "Ethics of facial recognition", TopicCategory.TECHNOLOGY, Difficulty.HARD, "Weigh public safety against personal privacy."),

        TopicPrompt(11, "Online learning vs classroom learning", TopicCategory.EDUCATION, Difficulty.EASY, "Compare flexibility with face-to-face focus."),
        TopicPrompt(12, "Importance of skill-based education", TopicCategory.EDUCATION, Difficulty.MEDIUM, "Why hands-on projects matter alongside exams."),
        TopicPrompt(13, "Do exams truly measure intelligence?", TopicCategory.EDUCATION, Difficulty.HARD, "Offer one concrete alternative assessment."),

        TopicPrompt(14, "Why do startups fail?", TopicCategory.STARTUPS, Difficulty.EASY, "Think about solving a problem nobody really has."),
        TopicPrompt(15, "Bootstrapping vs venture funding", TopicCategory.STARTUPS, Difficulty.MEDIUM, "Compare creative control with rapid growth."),
        TopicPrompt(16, "Scaling a startup sustainably", TopicCategory.STARTUPS, Difficulty.HARD, "Mention unit economics and team culture."),

        TopicPrompt(17, "Daily habits for a healthy life", TopicCategory.HEALTH, Difficulty.EASY, "Sleep, movement, and screen breaks."),
        TopicPrompt(18, "Work-life balance in modern life", TopicCategory.HEALTH, Difficulty.MEDIUM, "How boundaries protect focus."),
        TopicPrompt(19, "Mental health stigma in society", TopicCategory.HEALTH, Difficulty.HARD, "How open conversations make support normal."),

        TopicPrompt(20, "Why should we protect nature?", TopicCategory.ENVIRONMENT, Difficulty.EASY, "Connect clean air and water to daily life."),
        TopicPrompt(21, "Plastic pollution solutions", TopicCategory.ENVIRONMENT, Difficulty.MEDIUM, "Focus on practical swaps over guilt."),
        TopicPrompt(22, "Economic cost of climate action", TopicCategory.ENVIRONMENT, Difficulty.HARD, "Compare short-term costs with long-term resilience."),

        TopicPrompt(23, "Role of youth in society", TopicCategory.SOCIETY, Difficulty.EASY, "Share how students can lead small local changes."),
        TopicPrompt(24, "Freedom vs responsibility", TopicCategory.SOCIETY, Difficulty.MEDIUM, "Why rights work best alongside accountability."),
        TopicPrompt(25, "Is society becoming more divided?", TopicCategory.SOCIETY, Difficulty.HARD, "Mention echo chambers and empathy."),

        TopicPrompt(26, "Importance of teamwork", TopicCategory.WORKPLACE, Difficulty.EASY, "Give an example from a college project."),
        TopicPrompt(27, "Remote work vs office work", TopicCategory.WORKPLACE, Difficulty.MEDIUM, "Compare deep focus with spontaneous collaboration."),
        TopicPrompt(28, "Leadership vs management", TopicCategory.WORKPLACE, Difficulty.HARD, "Contrast inspiring vision with organizing execution."),

        TopicPrompt(29, "Your favorite movie or book", TopicCategory.CREATIVITY, Difficulty.EASY, "Explain why one scene or idea stayed with you."),
        TopicPrompt(30, "Art vs technology", TopicCategory.CREATIVITY, Difficulty.MEDIUM, "Show how both fuel human imagination."),
        TopicPrompt(31, "AI and creative ownership", TopicCategory.CREATIVITY, Difficulty.HARD, "Who deserves credit when AI assists an artist?"),

        TopicPrompt(32, "If you could change one law, what would it be?", TopicCategory.RANDOM, Difficulty.EASY, "State the law and one positive ripple effect."),
        TopicPrompt(33, "Describe a world without the internet", TopicCategory.RANDOM, Difficulty.MEDIUM, "How would studying and socializing look?"),
        TopicPrompt(34, "If you had to teach one idea to the world, what would it be?", TopicCategory.RANDOM, Difficulty.HARD, "Make it memorable in three clear sentences."),
    )

    private val history = mutableListOf(
        SessionResultUi(
            id = 1,
            topic = topics[20],
            gameMode = GameMode.WHEEL,
            durationSec = 60,
            transcript = "A greener tomorrow starts when cities invest in clean public transit and everyday recycling habits.",
            wordsPerMinute = 112,
            pauseCount = 5,
            fluencyScore = 76,
            clarityScore = 82,
            vocabularyScore = 74,
            grammarScore = 73,
            overallScore = 76,
            grammarIssues = listOf(
                GrammarIssueUi("cities invests", "cities invest", "Plural noun 'cities' takes the base verb 'invest'."),
            ),
            vocabularyUpgrades = listOf(
                VocabularyUpgradeUi("clean public transit", listOf("zero-emission transit", "sustainable mobility"), "Zero-emission transit lowers urban smog."),
            ),
            keySuggestion = "Try adding a 1-second pause between main points instead of rushing transitions.",
            dateLabel = "Mon",
            dayShort = "Mon",
        ),
        SessionResultUi(
            id = 2,
            topic = topics[8],
            gameMode = GameMode.DICE,
            durationSec = 60,
            transcript = "Social media connects people across continents, however it also competes heavily for our daily attention.",
            wordsPerMinute = 118,
            pauseCount = 4,
            fluencyScore = 78,
            clarityScore = 83,
            vocabularyScore = 77,
            grammarScore = 75,
            overallScore = 78,
            grammarIssues = listOf(
                GrammarIssueUi("continents, however", "continents; however,", "Use a semicolon before 'however' when joining independent clauses."),
            ),
            vocabularyUpgrades = listOf(
                VocabularyUpgradeUi("competes heavily", listOf("vies relentlessly", "fragments our focus"), "Constant notifications fragment our focus."),
            ),
            keySuggestion = "Nice contrast! Use stronger transition phrases like 'On the flip side'.",
            dateLabel = "Tue",
            dayShort = "Tue",
        ),
        SessionResultUi(
            id = 3,
            topic = topics[10],
            gameMode = GameMode.MYSTERY_BOX,
            durationSec = 60,
            transcript = "Online learning offers unmatched flexibility, while classroom learning builds spontaneous teamwork and discipline.",
            wordsPerMinute = 121,
            pauseCount = 3,
            fluencyScore = 81,
            clarityScore = 85,
            vocabularyScore = 80,
            grammarScore = 79,
            overallScore = 81,
            grammarIssues = listOf(
                GrammarIssueUi("builds spontaneous teamwork", "fosters spontaneous collaboration", "Stylistic polish for stronger academic tone."),
            ),
            vocabularyUpgrades = listOf(
                VocabularyUpgradeUi("offers unmatched flexibility", listOf("provides self-paced autonomy", "unlocks flexible access"), "Online platforms provide self-paced autonomy."),
            ),
            keySuggestion = "Great pacing! Close your speech with a crisp one-line takeaway.",
            dateLabel = "Wed",
            dayShort = "Wed",
        ),
        SessionResultUi(
            id = 4,
            topic = topics[7],
            gameMode = GameMode.SURPRISE,
            durationSec = 60,
            transcript = "The rapid advancement of technology has transformed the way we learn, work and communicate across borders.",
            wordsPerMinute = 126,
            pauseCount = 2,
            fluencyScore = 82,
            clarityScore = 88,
            vocabularyScore = 80,
            grammarScore = 78,
            overallScore = 85,
            grammarIssues = listOf(
                GrammarIssueUi("learn, work and communicate", "learn, work, and communicate", "Consistent Oxford comma improves formal clarity."),
            ),
            vocabularyUpgrades = listOf(
                VocabularyUpgradeUi("rapid advancement", listOf("exponential evolution", "breakneck innovation"), "Breakneck innovation is reshaping entry-level roles."),
                VocabularyUpgradeUi("transformed the way", listOf("fundamentally reshaped", "revolutionized"), "AI tools have revolutionized how students prototype."),
            ),
            keySuggestion = "Try to reduce filler words and take slightly longer pauses for clarity.",
            dateLabel = "Thu",
            dayShort = "Thu",
        ),
    )

    override fun getTopics(difficulty: Difficulty, category: TopicCategory): List<TopicPrompt> {
        val byCat = if (category == TopicCategory.RANDOM) topics else topics.filter { it.category == category }
        val byDiff = byCat.filter { it.difficulty == difficulty }
        return byDiff.ifEmpty { byCat }.ifEmpty { topics }
    }

    override fun pickSurpriseTopic(difficulty: Difficulty, category: TopicCategory): TopicPrompt =
        getTopics(difficulty, category).random()

    override fun analyzeMockSession(
        topic: TopicPrompt,
        gameMode: GameMode,
        durationSec: Int,
    ): SessionResultUi {
        val nextId = history.size + 1
        val days = listOf("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
        val day = days[(nextId - 1) % days.size]
        val score = (80..91).random()
        val result = SessionResultUi(
            id = nextId,
            topic = topic,
            gameMode = gameMode,
            durationSec = durationSec,
            transcript = "Speaking about ${topic.title.lowercase()}, I believe the core idea comes down to staying adaptable, giving clear examples, and communicating with confidence.",
            wordsPerMinute = (118..134).random(),
            pauseCount = (1..3).random(),
            fluencyScore = (score - 2).coerceIn(60, 99),
            clarityScore = (score + 3).coerceIn(60, 99),
            vocabularyScore = (score - 4).coerceIn(60, 99),
            grammarScore = (score - 5).coerceIn(60, 99),
            overallScore = score,
            grammarIssues = listOf(
                GrammarIssueUi("comes down to staying adaptable", "hinges on staying adaptable", "Using stronger verbs like 'hinges on' elevates spoken arguments."),
            ),
            vocabularyUpgrades = listOf(
                VocabularyUpgradeUi(
                    "core idea",
                    listOf("central thesis", "defining takeaway"),
                    "My defining takeaway is that small daily habits compound fast.",
                ),
                VocabularyUpgradeUi(
                    "staying adaptable",
                    listOf("remaining agile", "embracing change"),
                    "Students who remain agile thrive in unpredictable discussions.",
                ),
            ),
            keySuggestion = "Try to reduce filler words and take slightly longer pauses for clarity.",
            dateLabel = "Today",
            dayShort = day,
        )
        history.add(result)
        return result
    }

    override fun getAttemptHistory(): List<SessionResultUi> = history.toList()
}

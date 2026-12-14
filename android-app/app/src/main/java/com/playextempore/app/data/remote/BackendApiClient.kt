package com.playextempore.app.data.remote

import com.playextempore.app.data.model.Difficulty
import com.playextempore.app.data.model.GameMode
import com.playextempore.app.data.model.GrammarIssueUi
import com.playextempore.app.data.model.SessionResultUi
import com.playextempore.app.data.model.TopicCategory
import com.playextempore.app.data.model.TopicPrompt
import com.playextempore.app.data.model.VocabularyUpgradeUi
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.DataOutputStream
import java.io.File
import java.net.HttpURLConnection
import java.net.SocketTimeoutException
import java.net.URL
import java.net.URLEncoder
import java.util.UUID

object BackendApiClient {

    fun analyzeAudio(
        baseUrl: String,
        wavFile: File,
        topic: TopicPrompt,
        gameMode: GameMode,
        targetDurationSec: Int,
    ): SessionResultUi {
        val boundary = "----PlayExtempore${UUID.randomUUID()}"
        val payloadBytes = buildMultipartPayload(
            boundary = boundary,
            wavFile = wavFile,
            topic = topic,
            gameMode = gameMode,
            targetDurationSec = targetDurationSec,
        )
        val endpoint = "${baseUrl.trimEnd('/')}/api/v1/sessions/analyze"

        var lastError: Exception? = null
        repeat(2) { attempt ->
            var conn: HttpURLConnection? = null
            try {
                conn = (URL(endpoint).openConnection() as HttpURLConnection).apply {
                    requestMethod = "POST"
                    doOutput = true
                    useCaches = false
                    connectTimeout = 10_000
                    readTimeout = 30_000
                    setRequestProperty("Connection", "close")
                    setRequestProperty("Content-Type", "multipart/form-data; boundary=$boundary")
                    setFixedLengthStreamingMode(payloadBytes.size)
                }

                conn.outputStream.use { out ->
                    out.write(payloadBytes)
                    out.flush()
                }

                val status = conn.responseCode
                val stream = if (status in 200..299) conn.inputStream else conn.errorStream
                val body = stream?.bufferedReader()?.readText().orEmpty()

                if (status !in 200..299) {
                    throw IllegalStateException("Server error ($status): ${body.take(180)}")
                }
                return parseSessionResult(JSONObject(body), topic, gameMode)
            } catch (e: SocketTimeoutException) {
                lastError = e
                if (attempt == 1) throw e
            } finally {
                conn?.disconnect()
            }
        }
        throw (lastError ?: IllegalStateException("Upload failed"))
    }

    private fun buildMultipartPayload(
        boundary: String,
        wavFile: File,
        topic: TopicPrompt,
        gameMode: GameMode,
        targetDurationSec: Int,
    ): ByteArray {
        val baos = ByteArrayOutputStream()
        DataOutputStream(baos).use { out ->
            fun writeField(name: String, value: String) {
                out.writeBytes("--$boundary\r\n")
                out.writeBytes("Content-Disposition: form-data; name=\"$name\"\r\n\r\n")
                out.write(value.toByteArray(Charsets.UTF_8))
                out.writeBytes("\r\n")
            }

            writeField("topic_title", topic.title)
            writeField("category", topic.category.label)
            writeField("difficulty", topic.difficulty.label)
            writeField("game_mode", gameMode.name)
            writeField("target_duration_sec", targetDurationSec.toString())

            out.writeBytes("--$boundary\r\n")
            out.writeBytes(
                "Content-Disposition: form-data; name=\"audio_file\"; filename=\"${wavFile.name}\"\r\n",
            )
            out.writeBytes("Content-Type: audio/wav\r\n\r\n")
            wavFile.inputStream().use { input -> input.copyTo(out) }
            out.writeBytes("\r\n--$boundary--\r\n")
            out.flush()
        }
        return baos.toByteArray()
    }

    fun fetchHistory(baseUrl: String): List<SessionResultUi> {
        val endpoint = "${baseUrl.trimEnd('/')}/api/v1/progress/history?limit=30"
        val conn = (URL(endpoint).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            useCaches = false
            connectTimeout = 6_000
            readTimeout = 10_000
            setRequestProperty("Connection", "close")
        }
        try {
            val status = conn.responseCode
            val body = (if (status in 200..299) conn.inputStream else conn.errorStream)
                ?.bufferedReader()?.readText().orEmpty()
            if (status !in 200..299) {
                throw IllegalStateException("History fetch failed ($status)")
            }

            val arr = JSONArray(body)
            return (0 until arr.length()).map { idx ->
                val obj = arr.getJSONObject(idx)
                val cat = TopicCategory.entries.firstOrNull {
                    it.label.equals(obj.optString("category"), ignoreCase = true)
                } ?: TopicCategory.RANDOM
                val diff = Difficulty.entries.firstOrNull {
                    it.label.equals(obj.optString("difficulty"), ignoreCase = true)
                } ?: Difficulty.EASY
                val mode = GameMode.entries.firstOrNull {
                    it.name.equals(obj.optString("game_mode"), ignoreCase = true)
                } ?: GameMode.WHEEL
                val topic = TopicPrompt(
                    id = obj.optInt("session_id"),
                    title = obj.optString("topic_title"),
                    category = cat,
                    difficulty = diff,
                    hint = "",
                )
                parseSessionResult(obj, topic, mode)
            }
        } finally {
            conn.disconnect()
        }
    }

    fun fetchSurpriseTopic(
        baseUrl: String,
        difficulty: Difficulty,
        category: TopicCategory,
    ): TopicPrompt {
        val diffEnc = URLEncoder.encode(difficulty.label, "UTF-8")
        val catEnc = URLEncoder.encode(category.label, "UTF-8")
        val endpoint = "${baseUrl.trimEnd('/')}/api/v1/topics/surprise?difficulty=$diffEnc&category=$catEnc"
        val conn = (URL(endpoint).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            useCaches = false
            connectTimeout = 4_000
            readTimeout = 6_000
            setRequestProperty("Connection", "close")
        }
        try {
            val status = conn.responseCode
            val body = conn.inputStream.bufferedReader().readText()
            if (status !in 200..299) throw IllegalStateException("Topic fetch failed ($status)")
            val obj = JSONObject(body)
            val cat = TopicCategory.entries.firstOrNull {
                it.label.equals(obj.optString("category"), ignoreCase = true)
            } ?: category
            val diff = Difficulty.entries.firstOrNull {
                it.label.equals(obj.optString("difficulty"), ignoreCase = true)
            } ?: difficulty
            return TopicPrompt(
                id = obj.optInt("id", 1),
                title = obj.optString("title"),
                category = cat,
                difficulty = diff,
                hint = obj.optString("prompt_hint", "Stay structured and give one clear example."),
            )
        } finally {
            conn.disconnect()
        }
    }

    fun refreshLiveTopics(baseUrl: String): Pair<Int, Int> {
        val endpoint = "${baseUrl.trimEnd('/')}/api/v1/topics/refresh-live"
        val conn = (URL(endpoint).openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"
            doOutput = true
            useCaches = false
            connectTimeout = 8_000
            readTimeout = 20_000
            setRequestProperty("Connection", "close")
            setFixedLengthStreamingMode(0)
        }
        try {
            val status = conn.responseCode
            val body = conn.inputStream.bufferedReader().readText()
            if (status !in 200..299) throw IllegalStateException("Refresh failed ($status)")
            val obj = JSONObject(body)
            return obj.optInt("added", 0) to obj.optInt("total_topics", 0)
        } finally {
            conn.disconnect()
        }
    }

    private fun parseSessionResult(
        json: JSONObject,
        fallbackTopic: TopicPrompt,
        fallbackMode: GameMode,
    ): SessionResultUi {
        val grammarArr = json.optJSONArray("grammar_issues") ?: JSONArray()
        val grammarIssues = (0 until grammarArr.length()).map { i ->
            val g = grammarArr.getJSONObject(i)
            GrammarIssueUi(
                original = g.optString("original"),
                corrected = g.optString("corrected"),
                explanation = g.optString("explanation"),
            )
        }

        val vocabArr = json.optJSONArray("vocabulary_suggestions") ?: JSONArray()
        val vocabSuggestions = (0 until vocabArr.length()).map { i ->
            val v = vocabArr.getJSONObject(i)
            val altsArr = v.optJSONArray("better_alternatives") ?: JSONArray()
            val alts = (0 until altsArr.length()).map { j -> altsArr.getString(j) }
            VocabularyUpgradeUi(
                usedPhrase = v.optString("used_phrase"),
                alternatives = alts,
                exampleSentence = v.optString("example_sentence"),
            )
        }

        return SessionResultUi(
            id = json.optInt("session_id", 1),
            topic = fallbackTopic,
            gameMode = fallbackMode,
            durationSec = json.optDouble("actual_duration_sec", 0.0).toInt().coerceAtLeast(1),
            transcript = json.optString("transcript", ""),
            wordsPerMinute = json.optInt("words_per_minute", 0),
            pauseCount = json.optInt("pause_count", 0),
            fluencyScore = json.optInt("fluency_score", 0),
            clarityScore = json.optInt("clarity_score", 0),
            vocabularyScore = json.optInt("vocabulary_score", 0),
            grammarScore = json.optInt("grammar_score", 0),
            relevanceScore = json.optInt("relevance_score", 0),
            overallScore = json.optInt("overall_score", 0),
            grammarIssues = grammarIssues,
            vocabularyUpgrades = vocabSuggestions,
            keySuggestion = json.optString("key_suggestion", ""),
            dateLabel = "Live",
            dayShort = "#${json.optInt("session_id", 1)}",
        )
    }
}

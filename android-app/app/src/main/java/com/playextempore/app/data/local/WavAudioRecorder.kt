package com.playextempore.app.data.local

import android.annotation.SuppressLint
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import java.io.File
import java.io.FileOutputStream
import java.io.RandomAccessFile
import kotlin.math.abs

/**
 * Captures 16 kHz Mono 16-bit PCM WAV audio with pause, resume, and restart support
 * for direct compatibility with Librosa and Whisper.
 */
class WavAudioRecorder(private val outputFile: File) {
    private val sampleRate = 16_000
    private val channelConfig = AudioFormat.CHANNEL_IN_MONO
    private val audioFormat = AudioFormat.ENCODING_PCM_16BIT

    private var audioRecord: AudioRecord? = null
    private var recordingThread: Thread? = null

    @Volatile
    private var isRecording = false

    @Volatile
    private var isPaused = false

    @Volatile
    private var amplitudeCallback: ((Float) -> Unit)? = null

    @SuppressLint("MissingPermission")
    fun start(onAmplitude: (Float) -> Unit) {
        stop()
        amplitudeCallback = onAmplitude

        val minBuffer = AudioRecord.getMinBufferSize(sampleRate, channelConfig, audioFormat)
            .coerceAtLeast(4096)
        val record = AudioRecord(
            MediaRecorder.AudioSource.MIC,
            sampleRate,
            channelConfig,
            audioFormat,
            minBuffer * 2,
        )
        if (record.state != AudioRecord.STATE_INITIALIZED) {
            record.release()
            return
        }

        audioRecord = record
        isRecording = true
        isPaused = false
        record.startRecording()

        recordingThread = Thread {
            val buffer = ShortArray(minBuffer / 2)
            FileOutputStream(outputFile).use { out ->
                out.write(ByteArray(44))
                var totalAudioBytes = 0L
                val byteBuffer = ByteArray(buffer.size * 2)

                while (isRecording) {
                    val readShorts = record.read(buffer, 0, buffer.size)
                    if (readShorts > 0) {
                        if (isPaused) {
                            amplitudeCallback?.invoke(0.05f)
                            continue
                        }
                        var peak = 0
                        for (i in 0 until readShorts) {
                            val sample = buffer[i].toInt()
                            peak = maxOf(peak, abs(sample))
                            byteBuffer[i * 2] = (sample and 0xFF).toByte()
                            byteBuffer[i * 2 + 1] = ((sample shr 8) and 0xFF).toByte()
                        }
                        out.write(byteBuffer, 0, readShorts * 2)
                        totalAudioBytes += readShorts * 2L
                        amplitudeCallback?.invoke((peak / 32767f).coerceIn(0f, 1f))
                    }
                }
                writeWavHeader(outputFile, totalAudioBytes)
            }
        }.apply { start() }
    }

    fun setPaused(paused: Boolean) {
        isPaused = paused
    }

    fun restart(onAmplitude: (Float) -> Unit) {
        start(onAmplitude)
    }

    fun stop(): File {
        isRecording = false
        isPaused = false
        try {
            audioRecord?.stop()
        } catch (_: IllegalStateException) {
        }
        audioRecord?.release()
        audioRecord = null
        recordingThread?.join(700)
        recordingThread = null
        return outputFile
    }

    private fun writeWavHeader(file: File, totalAudioLen: Long) {
        val totalDataLen = totalAudioLen + 36
        val byteRate = sampleRate * 2L
        val header = ByteArray(44).apply {
            "RIFF".toByteArray().copyInto(this, 0)
            putIntLE(4, totalDataLen.toInt())
            "WAVE".toByteArray().copyInto(this, 8)
            "fmt ".toByteArray().copyInto(this, 12)
            putIntLE(16, 16)
            putShortLE(20, 1)
            putShortLE(22, 1)
            putIntLE(24, sampleRate)
            putIntLE(28, byteRate.toInt())
            putShortLE(32, 2)
            putShortLE(34, 16)
            "data".toByteArray().copyInto(this, 36)
            putIntLE(40, totalAudioLen.toInt())
        }
        RandomAccessFile(file, "rw").use { raf ->
            raf.seek(0)
            raf.write(header)
        }
    }

    private fun ByteArray.putIntLE(offset: Int, value: Int) {
        this[offset] = (value and 0xFF).toByte()
        this[offset + 1] = ((value shr 8) and 0xFF).toByte()
        this[offset + 2] = ((value shr 16) and 0xFF).toByte()
        this[offset + 3] = ((value shr 24) and 0xFF).toByte()
    }

    private fun ByteArray.putShortLE(offset: Int, value: Int) {
        this[offset] = (value and 0xFF).toByte()
        this[offset + 1] = ((value shr 8) and 0xFF).toByte()
    }
}

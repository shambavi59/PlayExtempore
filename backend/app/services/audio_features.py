"""Acoustic & fluency feature extraction using Librosa."""

from dataclasses import dataclass
from pathlib import Path
import librosa
import numpy as np


@dataclass
class AudioMetrics:
    total_duration_sec: float
    speech_duration_sec: float
    pause_count: int
    pause_ratio: float
    pitch_std_hz: float
    rms_std: float


def extract_audio_features(audio_path: Path) -> AudioMetrics:
    """Extract duration, pauses, pitch variation, and energy variation from a WAV/audio file."""
    y, sr = librosa.load(str(audio_path), sr=16000, mono=True)
    total_duration = float(librosa.get_duration(y=y, sr=sr))

    if total_duration < 0.4 or np.max(np.abs(y)) < 1e-4:
        return AudioMetrics(
            total_duration_sec=round(total_duration, 2),
            speech_duration_sec=0.0,
            pause_count=0,
            pause_ratio=1.0,
            pitch_std_hz=0.0,
            rms_std=0.0,
        )

    # Split non-silent speech segments (top_db=28 detects natural conversational pauses)
    intervals = librosa.effects.split(y, top_db=28, frame_length=1024, hop_length=256)
    speech_samples = sum(int(end - start) for start, end in intervals)
    speech_duration = float(speech_samples / sr)

    # Count distinct silent gaps >= 250ms between speech intervals
    pause_count = 0
    for i in range(1, len(intervals)):
        gap_sec = (intervals[i][0] - intervals[i - 1][1]) / sr
        if gap_sec >= 0.25:
            pause_count += 1

    pause_ratio = max(0.0, min(1.0, (total_duration - speech_duration) / max(total_duration, 0.1)))

    # Pitch variation (F0 std) indicates expressive vs monotone delivery
    try:
        f0 = librosa.yin(y, fmin=75, fmax=400, sr=sr, frame_length=2048, hop_length=1024)
        voiced = f0[(f0 > 75) & (f0 < 395)]
        pitch_std = float(np.std(voiced)) if len(voiced) > 5 else 0.0
    except Exception:
        pitch_std = 0.0

    rms = librosa.feature.rms(y=y)[0]
    rms_std = float(np.std(rms)) if len(rms) > 0 else 0.0

    return AudioMetrics(
        total_duration_sec=round(total_duration, 2),
        speech_duration_sec=round(speech_duration, 2),
        pause_count=pause_count,
        pause_ratio=round(pause_ratio, 3),
        pitch_std_hz=round(pitch_std, 2),
        rms_std=round(rms_std, 4),
    )

"""Fluency & overall proficiency scoring combining acoustic and linguistic metrics."""

import re
from app.services.audio_features import AudioMetrics


def compute_fluency_and_wpm(transcript: str, audio: AudioMetrics) -> tuple:
    """Compute words per minute and acoustic fluency score (0-100)."""
    words = re.findall(r"[A-Za-z']+", transcript)
    word_count = len(words)
    duration_min = max(audio.total_duration_sec / 60.0, 1.0 / 60.0)
    wpm = int(round(word_count / duration_min)) if word_count > 0 else 0

    # Ideal conversational extempore pace is ~110-150 WPM with moderate pauses
    if audio.speech_duration_sec < 0.5:
        return wpm, 35

    # Ideal conversational extempore pace is ~115-150 WPM; allow up to 96+ before bonus
    if 115 <= wpm <= 150:
        pace_score = 96
    elif 100 <= wpm <= 165:
        pace_score = 90
    elif wpm > 0:
        pace_score = max(55, 90 - abs(wpm - 130) // 3)
    else:
        pace_score = 72

    # Normalize pauses by speech duration so 60s/120s speeches aren't penalized for normal breathing
    pauses_per_min = audio.pause_count / duration_min
    excess_pauses = max(0.0, pauses_per_min - 14.0)
    excess_silence = max(0.0, audio.pause_ratio - 0.28)
    pause_penalty = min(25, int(excess_pauses * 1.5 + excess_silence * 40))

    expressiveness_bonus = 4 if audio.pitch_std_hz >= 16.0 else 0

    fluency = max(35, min(100, pace_score - pause_penalty + expressiveness_bonus))
    return wpm, fluency


def compute_overall_score(
    fluency: int,
    clarity: int,
    vocabulary: int,
    grammar: int,
    relevance: int,
) -> int:
    weighted = (
        fluency * 0.25
        + clarity * 0.20
        + grammar * 0.20
        + vocabulary * 0.15
        + relevance * 0.20
    )
    overall = int(round(max(0, min(100, weighted))))
    # Enforce off-topic gate so fluent irrelevant speeches cannot score high
    if relevance == 0:
        overall = min(overall, 18)
    elif relevance < 45:
        overall = min(overall, relevance + 18)
    return overall

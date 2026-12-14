"""End-to-end tests for PlayExtempore FastAPI app and audio analysis pipeline."""

import io
import wave
import numpy as np
from fastapi.testclient import TestClient

from app.main import app


def _make_sample_wav_bytes(seconds: float = 1.5, sr: int = 16000) -> bytes:
    t = np.linspace(0, seconds, int(sr * seconds), endpoint=False)
    tone = (0.3 * np.sin(2 * np.pi * 220 * t) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(tone.tobytes())
    return buf.getvalue()


def test_health_check() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_surprise_topic() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/topics/surprise")
        assert response.status_code == 200
        body = response.json()
        assert "title" in body and "category" in body


def test_analyze_wav_upload_and_history() -> None:
    wav_bytes = _make_sample_wav_bytes()
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/sessions/analyze",
            files={"audio_file": ("test.wav", wav_bytes, "audio/wav")},
            data={
                "topic_title": "Future of Artificial Intelligence",
                "category": "Technology",
                "difficulty": "Easy",
                "game_mode": "WHEEL",
                "target_duration_sec": "60",
            },
        )
        assert response.status_code == 200
        payload = response.json()
        assert payload["actual_duration_sec"] > 1.0
        assert "fluency_score" in payload

        hist_resp = client.get("/api/v1/progress/history")
        assert hist_resp.status_code == 200
        assert len(hist_resp.json()) >= 1

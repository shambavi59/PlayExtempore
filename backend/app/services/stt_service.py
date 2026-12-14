"""Speech-to-Text provider wrapper (cached local faster-whisper or Groq Whisper API)."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import httpx

from app.core.config import settings


@dataclass
class TranscriptionResult:
    text: str
    provider: str
    is_placeholder: bool = False


@lru_cache(maxsize=1)
def _get_whisper_model():
    from faster_whisper import WhisperModel  # type: ignore

    return WhisperModel(
        settings.whisper_model_size,
        device="cpu",
        compute_type=settings.whisper_compute_type,
        cpu_threads=2,
    )


async def transcribe_audio(audio_path: Path) -> TranscriptionResult:
    """Transcribe a recorded audio file using Groq Whisper (if key set) or local faster-whisper."""
    provider = settings.stt_provider.lower().strip()

    if provider == "groq" and settings.groq_api_key.strip():
        return await _transcribe_with_groq(audio_path)

    if provider == "faster_whisper":
        return _transcribe_with_faster_whisper(audio_path)

    if settings.groq_api_key.strip():
        return await _transcribe_with_groq(audio_path)

    return _transcribe_with_faster_whisper(audio_path)


async def _transcribe_with_groq(audio_path: Path) -> TranscriptionResult:
    url = "https://api.groq.com/openai/v1/audio/transcriptions"
    headers = {"Authorization": f"Bearer {settings.groq_api_key.strip()}"}

    async with httpx.AsyncClient(timeout=60.0) as client:
        with audio_path.open("rb") as f:
            files = {"file": (audio_path.name, f, "audio/wav")}
            data = {
                "model": "whisper-large-v3-turbo",
                "language": "en",
                "response_format": "json",
            }
            resp = await client.post(url, headers=headers, files=files, data=data)
            resp.raise_for_status()
            payload = resp.json()
            return TranscriptionResult(
                text=payload.get("text", "").strip(),
                provider="groq-whisper",
                is_placeholder=False,
            )


def _transcribe_with_faster_whisper(audio_path: Path) -> TranscriptionResult:
    model = _get_whisper_model()
    segments, _ = model.transcribe(
        str(audio_path),
        beam_size=1,
        vad_filter=False,
    )
    text = " ".join(seg.text.strip() for seg in segments).strip()
    return TranscriptionResult(text=text, provider="faster-whisper", is_placeholder=False)

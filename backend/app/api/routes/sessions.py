"""Speaking session upload and AI analysis routes."""

import tempfile
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import SpeakingSession, User
from app.schemas.session import GrammarIssue, SessionAnalysisResponse, VocabularySuggestion
from app.services.audio_features import extract_audio_features
from app.services.llm_feedback import generate_coaching_feedback
from app.services.scoring_service import compute_fluency_and_wpm, compute_overall_score
from app.services.stt_service import transcribe_audio

router = APIRouter()


def _get_or_create_default_user(db: Session) -> User:
    user = db.query(User).filter(User.id == 1).first()
    if user:
        return user
    user = User(
        email="student@playextempore.local",
        name="Student",
        password_hash="local-dev-placeholder",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/analyze", response_model=SessionAnalysisResponse)
async def analyze_speaking_session(
    audio_file: UploadFile = File(...),
    topic_title: str = Form(...),
    category: str = Form("Random"),
    difficulty: str = Form("Easy"),
    game_mode: str = Form("wheel"),
    target_duration_sec: int = Form(60),
    db: Session = Depends(get_db),
) -> SessionAnalysisResponse:
    suffix = Path(audio_file.filename or "recording.wav").suffix or ".wav"
    contents = await audio_file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(contents)
        tmp_path = Path(tmp.name)

    try:
        audio_metrics = extract_audio_features(tmp_path)
        stt_result = await transcribe_audio(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)

    if stt_result.is_placeholder:
        transcript = (
            f"[Audio received: {audio_metrics.total_duration_sec}s, "
            f"{audio_metrics.pause_count} pauses. Add GROQ_API_KEY in backend/.env "
            f"for live Whisper transcription.]"
        )
        wpm, fluency_score = compute_fluency_and_wpm("", audio_metrics)
        feedback = await generate_coaching_feedback(
            topic_title=topic_title,
            transcript="",
            wpm=wpm,
            pause_count=audio_metrics.pause_count,
        )
        # Keep acoustic fluency score visible while clearly signaling missing STT key
        if audio_metrics.speech_duration_sec >= 0.5:
            fluency_score = max(60, min(95, 84 - audio_metrics.pause_count * 3))
    else:
        transcript = stt_result.text or "No clear speech detected."
        wpm, fluency_score = compute_fluency_and_wpm(transcript, audio_metrics)
        feedback = await generate_coaching_feedback(
            topic_title=topic_title,
            transcript=transcript,
            wpm=wpm,
            pause_count=audio_metrics.pause_count,
            category=category,
        )

    overall_score = compute_overall_score(
        fluency=fluency_score,
        clarity=feedback["clarity_score"],
        vocabulary=feedback["vocabulary_score"],
        grammar=feedback["grammar_score"],
        relevance=feedback["relevance_score"],
    )

    user = _get_or_create_default_user(db)
    record = SpeakingSession(
        user_id=user.id,
        topic_title=topic_title,
        category=category,
        difficulty=difficulty,
        game_mode=game_mode,
        target_duration_sec=target_duration_sec,
        actual_duration_sec=audio_metrics.total_duration_sec,
        transcript=transcript,
        words_per_minute=wpm,
        pause_count=audio_metrics.pause_count,
        fluency_score=fluency_score,
        clarity_score=feedback["clarity_score"],
        vocabulary_score=feedback["vocabulary_score"],
        grammar_score=feedback["grammar_score"],
        relevance_score=feedback["relevance_score"],
        overall_score=overall_score,
        key_suggestion=feedback["key_suggestion"],
        feedback_json=feedback,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return SessionAnalysisResponse(
        session_id=record.id,
        topic_title=record.topic_title,
        category=record.category,
        difficulty=record.difficulty,
        game_mode=record.game_mode,
        transcript=record.transcript,
        actual_duration_sec=record.actual_duration_sec,
        words_per_minute=record.words_per_minute,
        pause_count=record.pause_count,
        fluency_score=record.fluency_score,
        clarity_score=record.clarity_score,
        vocabulary_score=record.vocabulary_score,
        grammar_score=record.grammar_score,
        relevance_score=record.relevance_score,
        overall_score=record.overall_score,
        grammar_issues=[GrammarIssue(**g) for g in feedback.get("grammar_issues", [])],
        vocabulary_suggestions=[
            VocabularySuggestion(**v) for v in feedback.get("vocabulary_suggestions", [])
        ],
        key_suggestion=record.key_suggestion,
        created_at=record.created_at,
    )

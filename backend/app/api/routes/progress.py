"""User progress and historical score trend routes."""

from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import SpeakingSession
from app.schemas.session import GrammarIssue, SessionAnalysisResponse, VocabularySuggestion

router = APIRouter()


@router.get("/history", response_model=List[SessionAnalysisResponse])
def get_session_history(
    limit: int = Query(default=30, ge=1, le=100),
    db: Session = Depends(get_db),
) -> List[SessionAnalysisResponse]:
    rows = (
        db.query(SpeakingSession)
        .order_by(SpeakingSession.created_at.asc())
        .limit(limit)
        .all()
    )
    results: List[SessionAnalysisResponse] = []
    for row in rows:
        fb = row.feedback_json or {}
        results.append(
            SessionAnalysisResponse(
                session_id=row.id,
                topic_title=row.topic_title,
                category=row.category,
                difficulty=row.difficulty,
                game_mode=row.game_mode,
                transcript=row.transcript,
                actual_duration_sec=row.actual_duration_sec,
                words_per_minute=row.words_per_minute,
                pause_count=row.pause_count,
                fluency_score=row.fluency_score,
                clarity_score=row.clarity_score,
                vocabulary_score=row.vocabulary_score,
                grammar_score=row.grammar_score,
                relevance_score=row.relevance_score,
                overall_score=row.overall_score,
                grammar_issues=[GrammarIssue(**g) for g in fb.get("grammar_issues", [])],
                vocabulary_suggestions=[
                    VocabularySuggestion(**v) for v in fb.get("vocabulary_suggestions", [])
                ],
                key_suggestion=row.key_suggestion,
                created_at=row.created_at,
            )
        )
    return results

"""Pydantic schemas for speaking analysis and progress endpoints."""

from datetime import datetime
from typing import List
from pydantic import BaseModel


class GrammarIssue(BaseModel):
    original: str
    corrected: str
    explanation: str


class VocabularySuggestion(BaseModel):
    used_phrase: str
    better_alternatives: List[str]
    example_sentence: str


class SessionAnalysisResponse(BaseModel):
    session_id: int
    topic_title: str
    category: str
    difficulty: str
    game_mode: str
    transcript: str
    actual_duration_sec: float
    words_per_minute: int
    pause_count: int
    fluency_score: int
    clarity_score: int
    vocabulary_score: int
    grammar_score: int
    relevance_score: int
    overall_score: int
    grammar_issues: List[GrammarIssue]
    vocabulary_suggestions: List[VocabularySuggestion]
    key_suggestion: str
    created_at: datetime

"""Dynamic topic selection & live-world topic refresh routes."""

import random
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Topic
from app.services.topics_service import refresh_topics_from_live_world

router = APIRouter()


def _query_topics(
    db: Session,
    difficulty: Optional[str],
    category: Optional[str],
) -> List[Topic]:
    q = db.query(Topic)
    if category and category.lower() != "random":
        cat_rows = q.filter(Topic.category.ilike(category)).all()
    else:
        cat_rows = q.all()

    if difficulty:
        diff_rows = [t for t in cat_rows if t.difficulty.lower() == difficulty.lower()]
        if diff_rows:
            return diff_rows
    return cat_rows or db.query(Topic).all()


@router.get("/surprise")
def get_surprise_topic(
    difficulty: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    pool = _query_topics(db, difficulty, category)
    chosen = random.choice(pool)
    return {
        "id": chosen.id,
        "title": chosen.title,
        "category": chosen.category,
        "difficulty": chosen.difficulty,
        "prompt_hint": chosen.prompt_hint,
    }


@router.get("/wheel")
def get_wheel_topics(
    difficulty: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    count: int = Query(default=6, ge=2, le=12),
    db: Session = Depends(get_db),
) -> List[dict]:
    pool = _query_topics(db, difficulty, category)
    random.shuffle(pool)
    return [
        {
            "id": t.id,
            "title": t.title,
            "category": t.category,
            "difficulty": t.difficulty,
            "prompt_hint": t.prompt_hint,
        }
        for t in pool[:count]
    ]


@router.post("/refresh-live")
async def refresh_live_topics(db: Session = Depends(get_db)) -> dict:
    added = await refresh_topics_from_live_world(db)
    total = db.query(Topic).count()
    return {"added": added, "total_topics": total}

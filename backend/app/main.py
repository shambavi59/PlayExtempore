"""PlayExtempore FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, progress, sessions, topics
from app.core.config import settings
from app.db.database import Base, SessionLocal, engine
from app.services.nlp_service import get_embedding_model, get_spacy_nlp
from app.services.stt_service import _get_whisper_model
from app.services.topics_service import seed_topics_if_empty


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_topics_if_empty(db)
    finally:
        db.close()
    if settings.stt_provider.lower().strip() == "faster_whisper":
        _get_whisper_model()
    get_embedding_model()
    get_spacy_nlp()
    yield


app = FastAPI(
    title="PlayExtempore API",
    version="0.1.0",
    description="Backend API for spontaneous English speaking practice and AI feedback.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(topics.router, prefix="/api/v1/topics", tags=["topics"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])
app.include_router(progress.router, prefix="/api/v1/progress", tags=["progress"])


@app.get("/health", tags=["system"])
def health_check() -> dict:
    return {
        "status": "ok",
        "environment": settings.app_env,
        "stt_provider": settings.stt_provider,
        "llm_provider": settings.llm_provider,
    }

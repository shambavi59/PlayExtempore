# PlayExtempore System Architecture

## End-to-End Request Flow

1. **Topic Selection (Android):** User chooses a game mode (Spin the Wheel, Roll a Dice, Pick a Card) and speaking duration (e.g., 30s / 60s / 90s). Topic stays hidden until the challenge starts.
2. **Audio Capture (Android):** Record **16 kHz Mono 16-bit PCM `.wav`** via `AudioRecord` (preferred for lossless compatibility with `librosa` and `faster-whisper`) or `.m4a` transcoded on the server via `ffmpeg`.
3. **Upload (`POST /api/v1/sessions/analyze`):** Multipart form upload (`audio_file`, `topic_id`, `duration_seconds`).
4. **Backend Processing Pipeline:**
   - **STT (`stt_service.py`):** `faster-whisper` (`int8`) with word-level timestamps (or Groq Whisper API in low-RAM deployments).
   - **Audio Features (`audio_features.py`):** `librosa` extracts speaking time, pause count/duration, WPM, articulation rate, pitch (F0) variance, and energy variance.
   - **NLP & Semantic Relevance (`nlp_service.py`):** `spaCy` (`en_core_web_sm`) computes lexical diversity (TTR), POS ratios, sentence count, and filler counts. `SentenceTransformer` (`all-MiniLM-L6-v2`) scores cosine similarity between topic prompt and transcript.
   - **Grammar Check (`grammar_service.py`):** Modern HF-compatible GECToR (`gotutiyan/gector`) *or* LanguageTool (avoid running both + LLM simultaneously on low-RAM servers).
   - **Scoring (`scoring_service.py`):** Hybrid score combining offline-trained **XGBoost** fluency/proficiency predictor + transparent rubric weights (Fluency, Grammar, Vocabulary, Topic Relevance).
   - **LLM Coaching (`llm_feedback.py`):** Ollama locally (`llama3.2:3b`) or Groq / Gemini Flash in cloud deployment returns strict JSON: mistake explanations, better vocabulary/phrase upgrades, and actionable next steps.
5. **Persistence & Progress:** Stored in PostgreSQL (production) / SQLite (dev) and visualized in Android with **Vico** charts.

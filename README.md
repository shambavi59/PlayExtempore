# PlayExtempore — Gamified Spontaneous English Speaking Coach

An end-to-end **Kotlin + Jetpack Compose** Android application paired with a **Python FastAPI + AI/NLP** evaluation backend designed to help students practice spontaneous English speaking under timed conditions.

---

## Features Implemented (Phase I)
- **5 Hidden-Topic Game Modes:** Surprise Me, Spin the Wheel, Roll the Dice, Mystery Box, and Category Picker (topics remain hidden until preparation begins).
- **Capped Difficulty Timers:** Easy (`30 s` max prep), Medium (`60 s` max prep), Hard (`90 s` max prep) with `30–120 s` speaking slider.
- **Live-World Topic Ingestion:** Curated topic bank (`34` prompts) plus live BBC News RSS feed ingestion (`POST /api/v1/topics/refresh-live`).
- **Real-Time Lossless Audio Capture:** 16 kHz mono 16-bit PCM `.wav` recording with Pause / Resume / Restart.
- **AI Evaluation Pipeline:**
  - **Speech-to-Text:** `faster-whisper` (`tiny.en` / `base.en`, INT8 CPU) or optional Groq Whisper API.
  - **Acoustic Fluency:** `Librosa` duration-normalized `pauses/min`, silence ratio, YIN F0 pitch variation, and RMS energy std.
  - **Grammar Analysis:** Fused `spaCy` (`en_core_web_sm`) dependency rules + `LanguageTool` API checks.
  - **Lexical Richness & Semantic Relevance:** Guiraud's Root TTR + chunk-level `all-MiniLM-L6-v2` embeddings (`FastEmbed`) with strict `0%` off-topic gating and mid-speech drift detection.
- **Progress Insights:** Switchable Bar / Smooth Line charts and session history persisted in SQLite / PostgreSQL.

---

## Project Structure

```text
PlayExtempore/
├── android-app/          # Kotlin + Jetpack Compose Android client
├── backend/              # Python + FastAPI REST API & NLP/Audio pipeline
├── ml-pipeline/          # Phase-II dataset prep & XGBoost training scripts
├── docs/                 # Progress Report, Research Paper (.pdf/.docx), diagrams
├── docker-compose.yml    # Cross-platform Postgres + FastAPI dev stack
├── .env.example          # Environment template (copy to backend/.env)
└── .gitignore
```

---

## How to Run on Any Device (Windows / macOS / Linux)

### Option 1: Run Backend via Python Virtual Environment

**macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp ../.env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Windows (PowerShell):**
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_sm
copy ..\.env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Once running, verify the API in any browser at `http://localhost:8000/docs` or `http://localhost:8000/health`.

To run backend tests:
```bash
cd backend
python -m pytest
```

### Option 2: Run Backend via Docker (Any OS)

```bash
cp .env.example .env
docker compose up --build
```

---

## Android App (`android-app/`)

1. Open `android-app/` in **Android Studio** (JDK 17, Gradle 8.10.2, minSdk 26, targetSdk 35).
2. Run on a physical Android phone or Android Emulator (`Run > Run 'app'`), or build a debug APK:
   ```bash
   cd android-app
   ./gradlew assembleDebug   # Windows: gradlew.bat assembleDebug
   ```
3. **Connect Phone to Backend:**
   - If using an **Android Emulator** on the same computer, open the app's **Settings** icon (top right) and set Backend URL to `http://10.0.2.2:8000`.
   - If using a **physical Android phone** on the same Wi-Fi, set Backend URL to `http://<YOUR_COMPUTER_LAN_IP>:8000`.

---

## Documentation (`docs/`)
- **Progress Report:** [PlayExtempore_Progress_Report.pdf](docs/PlayExtempore_Progress_Report.pdf) / `.docx`
- **Research Paper (1-Column):** [PlayExtempore_IEEE_Research_Paper.pdf](docs/PlayExtempore_IEEE_Research_Paper.pdf) / `.docx`
- **Architecture Notes:** [docs/architecture.md](docs/architecture.md)

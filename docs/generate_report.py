"""Generate PlayExtempore Major Project Phase-1 Progress Report (.pdf and .docx)
following the Graphic Era Deemed to be University Progress Report Template.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image as RLImage,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

DOCS_DIR = Path(__file__).resolve().parent
ASSETS_DIR = DOCS_DIR / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

ARCH_IMG = ASSETS_DIR / "fig4_1_architecture.png"
RES_IMG = ASSETS_DIR / "fig5_1_results.png"
INSIGHTS_IMG = ASSETS_DIR / "fig5_2_insights.png"
RAW_RES_IMG = Path(
    "/Users/shambhavi/.gemini/antigravity/brain/a2c85b20-d8c8-4ed7-bd97-708fed9216ae/.user_uploaded/media_1797174764138_f1b0d4eb.jpg"
)
RAW_INSIGHTS_IMG = Path(
    "/Users/shambhavi/.gemini/antigravity/brain/a2c85b20-d8c8-4ed7-bd97-708fed9216ae/.user_uploaded/media_1797174754357_896374c5.jpg"
)

PDF_OUT = DOCS_DIR / "PlayExtempore_Progress_Report.pdf"
DOCX_OUT = DOCS_DIR / "PlayExtempore_Progress_Report.docx"


def prepare_screenshots() -> None:
    """Convert uploaded phone screenshots into standard RGB PNGs for DOCX/PDF embedding."""
    for src, dst in [(RAW_RES_IMG, RES_IMG), (RAW_INSIGHTS_IMG, INSIGHTS_IMG)]:
        if src.exists():
            Image.open(src).convert("RGB").save(dst, format="PNG")


def build_architecture_diagram() -> None:
    """Create a crisp Fig 4.1 diagram matching the implemented Phase-1 system."""
    w, h = 1400, 760
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)

    try:
        font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
        font_box = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 17)
        font_sub = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
    except Exception:
        font_title = ImageFont.load_default()
        font_box = font_title
        font_sub = font_title

    def draw_box(x, y, bw, bh, title, subtitle, fill="#F8FAFC", border="#1E293B"):
        draw.rounded_rectangle([x, y, x + bw, y + bh], radius=14, fill=fill, outline=border, width=2)
        draw.text((x + bw / 2, y + bh * 0.34), title, fill="#0F172A", font=font_box, anchor="mm")
        draw.text((x + bw / 2, y + bh * 0.68), subtitle, fill="#475569", font=font_sub, anchor="mm")

    def arrow(x1, y1, x2, y2):
        draw.line([x1, y1, x2, y2], fill="#334155", width=3)
        # Simple arrowhead
        if abs(x2 - x1) >= abs(y2 - y1):
            dx = -10 if x2 > x1 else 10
            draw.polygon([(x2, y2), (x2 + dx, y2 - 6), (x2 + dx, y2 + 6)], fill="#334155")
        else:
            dy = -10 if y2 > y1 else 10
            draw.polygon([(x2, y2), (x2 - 6, y2 + dy), (x2 + 6, y2 + dy)], fill="#334155")

    draw.text((w / 2, 32), "Implemented System Architecture — Play Extempore (Phase 1)", fill="#0F172A", font=font_title, anchor="mm")

    # Row 1: Client -> Backend -> Parallel Analyzers
    draw_box(50, 95, 250, 95, "Android Client", "Kotlin + Jetpack Compose\n16kHz PCM WAV Recorder", fill="#EEF2FF", border="#4F46E5")
    draw_box(370, 95, 250, 95, "FastAPI Backend", "REST + Multipart JSON\nTopic Seeding & Orchestration", fill="#ECFEFF", border="#0891B2")
    draw_box(700, 75, 280, 90, "Speech-to-Text", "faster-whisper (tiny.en int8)\n/ Groq Whisper API", fill="#F0FDF4", border="#16A34A")
    draw_box(1050, 75, 290, 90, "Grammar Analysis", "spaCy Dependency Rules\n+ LanguageTool REST API", fill="#FFFBEB", border="#D97706")

    arrow(300, 142, 370, 142)
    arrow(620, 128, 700, 120)
    arrow(980, 120, 1050, 120)

    # Row 2: Live Topics, Audio, Semantic, LLM
    draw_box(50, 290, 250, 95, "Live World Topics", "BBC News RSS Feeds\n+ 34 Curated Prompts", fill="#FEF3C7", border="#B45309")
    draw_box(370, 290, 250, 95, "Audio Fluency (Librosa)", "Duration, Pauses/min,\nPitch (YIN) & RMS Energy", fill="#F0FDF4", border="#16A34A")
    draw_box(700, 290, 280, 95, "Semantic Relevance", "FastEmbed all-MiniLM-L6-v2\nFull + Chunk Drift Check", fill="#EFF6FF", border="#2563EB")
    draw_box(1050, 290, 290, 95, "Coaching & Scoring", "Hybrid Rubric + Root TTR\n(Groq/Gemini/Local Fallback)", fill="#FAF5FF", border="#7C3AED")

    arrow(175, 290, 175, 190)
    arrow(495, 190, 495, 290)
    arrow(840, 165, 840, 290)
    arrow(1195, 165, 1195, 290)
    arrow(980, 337, 1050, 337)
    # Route Audio Fluency -> Coaching & Scoring cleanly along channel y=430 below Row 2
    draw.line([495, 385, 495, 430, 1120, 430], fill="#334155", width=3)
    arrow(1120, 430, 1120, 385)

    # Row 3: Storage -> Results & Insights -> Phase 2 XGBoost
    draw_box(220, 520, 290, 95, "Persistent Storage", "SQLite (Dev) / PostgreSQL\nUsers, Topics, Sessions", fill="#F1F5F9", border="#475569")
    draw_box(580, 520, 300, 95, "Results & Insights UI", "5-Metric Breakdown, Transcript,\nBar & Smooth Line Charts", fill="#EEF2FF", border="#4F46E5")
    draw_box(960, 520, 320, 95, "Phase-2 ML Extension", "Offline XGBoost Regressor\n(SpeechOcean762 + Cloud Host)", fill="#FFF1F2", border="#E11D48")

    # Route Coaching & Scoring -> Storage cleanly via right-side/lower channel
    draw.line([1195, 385, 1195, 470, 365, 470], fill="#334155", width=3)
    arrow(365, 470, 365, 520)
    arrow(510, 567, 580, 567)
    arrow(880, 567, 960, 567)

    draw.text((w / 2, 700), "Fig. 4.1 Implemented System Architecture and Data Flow", fill="#1E293B", font=font_box, anchor="mm")
    img.save(ARCH_IMG)


# ---------------------------------------------------------------------------
# Report Content (Aligned with GEU Template + Actual Implemented Phase 1)
# ---------------------------------------------------------------------------

ABSTRACT_PARAS = [
    "Play Extempore – Communication Improvement System is a gamified Android speaking-practice application paired with an automated AI/NLP evaluation backend designed to help non-native English speakers build confidence and fluency in spontaneous speech. Conventional language-learning platforms emphasize vocabulary drills, written grammar exercises, or scripted lessons, leaving a gap when learners must organize thoughts quickly and speak coherently on unexpected topics under time pressure.",
    "To bridge this gap, Play Extempore introduces short, low-pressure extempore sessions where the speaker chooses a challenge mode—Surprise Me, Spin the Wheel, Roll the Dice, Mystery Box, or Select Category—while keeping the exact prompt hidden until selection. Configurable session settings allow learners to choose topic difficulty (Easy, Medium, or Hard), speaking duration (30 seconds to 2 minutes via slider), and difficulty-capped preparation time (up to 30 seconds in Easy, 60 seconds in Medium, and 90 seconds in Hard). Unlike static prompt lists, the backend also integrates live-world topic ingestion from BBC News RSS feeds into the database.",
    "During each attempt, the Kotlin and Jetpack Compose Android client captures uncompressed 16 kHz mono PCM WAV audio and transmits it over REST to a Python FastAPI backend. Speech is transcribed locally using faster-whisper (tiny.en int8) or via cloud Whisper API, while Librosa extracts acoustic fluency metrics including speaking duration, pauses per minute, pitch variation, and energy variance. Grammar is evaluated through a hybrid spaCy dependency/POS rule engine and LanguageTool REST checks, and semantic topic relevance is measured using sentence-transformer embeddings (all-MiniLM-L6-v2 via FastEmbed) across both full transcripts and sentence chunks to assign 0% to completely off-topic responses and detect mid-speech topic drift. Results—including Overall Score, Fluency, Clarity, Vocabulary, Grammar, Relevance, corrected errors, and vocabulary upgrades—are persisted in SQLite/PostgreSQL and visualized on the Insights tab using toggleable bar and smooth line charts.",
]

SECTIONS = [
    (
        "1. INTRODUCTION",
        [
            ("1.1 Background", [
                "Spontaneous spoken communication is essential for academic seminars, technical interviews, and workplace collaboration. Many students who perform well in written tests still hesitate when asked to speak extemporaneously on an unfamiliar topic. Effective extempore practice requires three conditions: an unexpected prompt, a brief preparation window, and a timed speaking round followed by constructive feedback.",
                "Play Extempore – Communication Improvement System creates this exact practice loop in a mobile-first format. Rather than treating speaking as a passive quiz, the application turns topic selection into an interactive experience and evaluates each spoken response automatically."
            ]),
            ("1.2 Motivation", [
                "Learners frequently avoid speaking practice because of social anxiety, fear of public mistakes, or lack of a consistent practice partner. Existing tools rarely combine gamified prompt unpredictability with multi-dimensional automated speech evaluation. Our motivation is to offer a private, self-directed environment where learners can repeat sessions without leaderboard pressure, track objective score trends over time, and receive actionable linguistic feedback."
            ]),
            ("1.3 Implemented System Overview", [
                "In Phase 1, the team designed and built a working end-to-end prototype combining a Kotlin + Jetpack Compose Android client (tested directly on an Android smartphone) with a Python + FastAPI backend. The mobile frontend handles session configuration, interactive animations (wheel, 3D-shaded dice, mystery boxes, category grid), preparation countdown, real-time 16 kHz WAV audio recording, and progress visualization. The backend orchestrates local speech recognition (faster-whisper), Librosa acoustic analysis, spaCy + LanguageTool grammar checking, FastEmbed all-MiniLM-L6-v2 semantic relevance scoring, and structured coaching feedback backed by SQLite persistence."
            ]),
            ("1.4 Scope", [
                "Phase 1 focuses on English individual speaking practice across ten topic domains (Personal, Technology, Education, Startups, Health, Environment, Society, Workplace, Creativity, and Random) plus live world-news prompts. Offline XGBoost model training on public speech corpora (SpeechOcean762), multi-user JWT authentication, and 24/7 cloud deployment (PostgreSQL + Render/Railway/Hugging Face Spaces) are scheduled for the upcoming phase."
            ]),
        ],
    ),
    (
        "2. LITERATURE REVIEW",
        [
            ("2.1 Automatic Speech Recognition (ASR)", [
                "Whisper, introduced by Radford et al. [1], demonstrates strong robustness across diverse accents and background noise using weak supervision. In resource-constrained student environments, CTranslate2-based faster-whisper with INT8 quantization provides low-latency local CPU transcription without heavy PyTorch runtime dependencies, while optional Groq Whisper API integration supports cloud scaling."
            ]),
            ("2.2 Grammatical Error Correction and Analysis", [
                "Omelianchuk et al. [2] proposed GECToR, framing Grammatical Error Correction (GEC) as sequence tagging rather than autoregressive rewriting. During our engineering evaluation, the official grammarly/gector repository was found to depend on legacy Python 3.7 and AllenNLP packages incompatible with modern Python runtimes. Accordingly, Phase 1 implements a reliable, fast hybrid grammar pipeline combining spaCy [7] dependency-tree agreement rules (detecting subject-verb mismatches across relative clauses, stative progressive misuse, and active-passive confusion) with the LanguageTool rule engine [6], while reserving modernized Hugging Face GECToR forks or LLM-assisted GEC for Phase 2."
            ]),
            ("2.3 Semantic Similarity and Off-Topic Detection", [
                "Reimers and Gurevych [3] introduced Sentence-BERT (SBERT) to produce semantically meaningful sentence embeddings suitable for cosine similarity comparison. In extempore speaking, keyword overlap alone fails when learners speak fluently on an unrelated subject. Using all-MiniLM-L6-v2 embeddings via ONNX-backed FastEmbed across both the full transcript and individual sentence chunks enables accurate detection of zero-relevance responses and partial mid-speech topic drift."
            ]),
            ("2.4 Acoustic Fluency and Pronunciation Assessment", [
                "Witt and Young [4] established Goodness of Pronunciation (GOP) as a likelihood-based phonetic scoring framework. Alongside phonetic assessment concepts, signal-processing libraries such as Librosa [8] extract measurable prosodic and fluency indicators—speech duration, pause ratio, pauses per minute, fundamental frequency (F0) variance via YIN, and RMS energy variance—providing objective delivery feedback without specialized studio hardware."
            ]),
            ("2.5 Machine Learning Performance Modeling", [
                "Chen and Guestrin [5] proposed XGBoost as a scalable gradient-boosted tree system well suited for heterogeneous tabular features. Combining acoustic features (WPM, pause ratio, F0 variance) with linguistic metrics (error rate, lexical diversity, semantic similarity) allows an XGBoost regressor trained offline on annotated corpora such as SpeechOcean762 [9] to calibrate overall proficiency scores in the final phase."
            ]),
        ],
    ),
    (
        "3. PROBLEM STATEMENT & OBJECTIVES",
        [
            ("3.1 Problem Statement", [
                "Non-native English learners often possess passive grammar and vocabulary knowledge yet struggle to speak spontaneously under real-time pressure. Existing applications lack randomized extempore practice, fail to penalize off-topic fluent speech, and rarely track acoustic fluency alongside grammar and vocabulary growth across repeated attempts. There is a clear need for an accessible mobile platform that gamifies spontaneous speaking, objectively evaluates delivery, grammar, and topic relevance, and tracks private longitudinal progress."
            ]),
            ("3.2 Research and Engineering Objectives", [
                "• Build an intuitive, dark-themed Kotlin + Jetpack Compose Android application organized into two primary tabs (Practice and Insights) and a configurable Session Settings sheet.",
                "• Implement five randomized topic discovery modes (Surprise Me, Spin the Wheel, Roll the Dice, Mystery Box, and Select Category) while keeping the prompt hidden until selection.",
                "• Support continuous sliders for Speaking Time (30s to 2m, default 60s) and difficulty-capped Preparation Time (max 30s Easy [default], 60s Medium, 90s Hard).",
                "• Replace purely static prompts with dynamic live-world topic ingestion into the database using BBC News RSS feeds.",
                "• Capture clean 16 kHz mono PCM WAV audio on Android and transcribe it reliably via faster-whisper on the FastAPI backend.",
                "• Extract acoustic fluency features with Librosa and detect real grammatical errors via spaCy dependency rules and LanguageTool.",
                "• Measure semantic topic relevance using all-MiniLM-L6-v2 embeddings with strict 0% off-topic and partial-drift detection.",
                "• Visualize longitudinal performance in the Insights tab with switchable Bar and Smooth Line graphs plus clickable session history.",
            ]),
        ],
    ),
    (
        "4. METHODOLOGY",
        [
            ("4.1 System Architecture", [
                "Play Extempore follows a modular client-server architecture separating the interactive Android UI from the Python AI/NLP pipeline. Fig. 4.1 illustrates the complete implemented data flow from audio capture on the smartphone to multi-stage evaluation and persistent storage."
            ]),
            ("4.2 Mobile Client & Gamified Session Flow", [
                "The Android frontend (minSdk 26, targetSdk 35) is built in Kotlin using Jetpack Compose and Material 3 with a minimal obsidian-and-gold visual language. The Practice tab provides five topic modes and a top-right Settings modal sheet. Before each speaking round, a Preparation screen displays an emerald circular countdown timer and a contextual hint. During Speaking, WavAudioRecorder captures uncompressed 16 kHz mono 16-bit PCM WAV data using android.media.AudioRecord with live amplitude bars and Pause, Stop, and Restart controls."
            ]),
            ("4.3 Speech-to-Text & Acoustic Signal Processing", [
                "Once recording stops, the WAV file is uploaded as a multipart form request over HTTP (using fixed Content-Length and Connection: close for reliable local Wi-Fi transfer). The FastAPI backend pre-loads faster-whisper (tiny.en, INT8 compute type) during application startup so transcription executes in under 2 seconds for typical 60-second responses. In parallel, Librosa loads the 16 kHz waveform, identifies speech intervals via librosa.effects.split (top_db=28), computes pauses per minute (silent gaps >= 250 ms), pitch variation via librosa.yin, and RMS energy variation."
            ]),
            ("4.4 Hybrid Grammar, Vocabulary & Semantic Relevance Engine", [
                "To prevent high scores on ungrammatical or off-topic responses, three complementary analyzers run on the transcribed text:",
                "• Grammar Checking (grammar_service.py): Combines spaCy (en_core_web_sm) dependency-tree rules—catching relative-clause agreement ('who have'), plural/singular verb errors ('characters was', 'movie were'), active-passive confusion ('was liked watching'), and stative continuous misuse ('was loving')—with LanguageTool REST API checks, scoring error density per 100 words.",
                "• Semantic Relevance & Drift Detection (nlp_service.py): Embeds the topic prompt, full transcript, and sentence chunks using sentence-transformers/all-MiniLM-L6-v2 (FastEmbed). If neither the full speech nor any chunk exceeds similarity thresholds (full <= 0.24 and max chunk <= 0.30), relevance is set to 0% and Overall Score is capped at <= 18. Partial mid-speech drift yields 12%–58%, while sustained relevance scores 62%–100%.",
                "• Vocabulary & Coaching (llm_feedback.py): Computes length-invariant lexical diversity using Guiraud's Root TTR (unique_words / sqrt(total_words)) and suggests stronger vocabulary replacements, with optional Groq (Llama 3.3 70B) or Gemini 2.0 Flash JSON coaching."
            ]),
            ("4.5 Live-World Topic Ingestion & Storage", [
                "SQLAlchemy 2.0 manages three relational tables: users, topics, and speaking_sessions. On startup, 34 curated prompts across 10 categories seed the topics table. Calling POST /api/v1/topics/refresh-live fetches current headlines from BBC News RSS feeds (Technology, Environment, Health, Society) and inserts fresh, deduplicated extempore prompts directly into the database."
            ]),
            ("4.6 Implemented Hardware & Software Stack", [
                "Table 4.1 summarizes the exact hardware environment and software technologies verified in the Phase-1 implementation."
            ]),
        ],
    ),
    (
        "5. RESULT AND DISCUSSION",
        [
            ("5.1 Working Prototype Verification", [
                "The Phase-1 system was compiled into a 17.6 MB Android debug APK and tested live on a physical Android smartphone connected over local Wi-Fi to the FastAPI backend running on an Apple Silicon MacBook Air (16 GB RAM). Automated pytest verification (3/3 tests passing) confirmed /health readiness, surprise topic retrieval, and end-to-end WAV upload with Librosa + SQLite persistence. Live topic ingestion (POST /api/v1/topics/refresh-live) successfully added 12 real-world BBC news prompts, expanding the active database bank from 34 to 46 topics."
            ]),
            ("5.2 Calibration & Edge-Case Evaluation Results", [
                "During live speaking trials, initial scoring rules exposed two key weaknesses: raw pause counts penalized healthy 60-second phrasing, and naive keyword overlap scored off-topic speeches too high. After normalizing pauses per minute, switching vocabulary scoring to Root TTR, adding spaCy + LanguageTool grammar detection, and enforcing the all-MiniLM-L6-v2 off-topic gate, re-evaluation on recorded sessions produced the verified metrics in Table 5.1."
            ]),
            ("5.3 User Interface & Insights Visualization", [
                "Fig. 5.1 and Fig. 5.2 show actual screenshots captured on the test Android device, illustrating the Results breakdown (Overall Score ring, skill bars, Key Suggestion, and live Whisper transcript) and the Insights dashboard (Weekly/Monthly/All filters, switchable Bar/Line progress graph, and session history)."
            ]),
        ],
    ),
    (
        "6. FUTURE WORK PLAN",
        [
            ("6.1 Planned Milestones for Final Phase", [
                "• Offline XGBoost Proficiency Model (Weeks 1–3): Extract acoustic and linguistic feature vectors from the SpeechOcean762 and ICNALE datasets inside ml-pipeline/, train and cross-validate an XGBRegressor (evaluated via Pearson Correlation Coefficient and RMSE), and export serialized model artifacts (.ubj and StandardScaler) into backend/app/ml_artifacts/.",
                "• Multi-User Authentication & Recurring-Mistake Tracking (Weeks 4–5): Complete JWT login/registration routes (PyJWT + bcrypt) and build personalized recurring grammar-pattern analytics in Insights.",
                "• 24/7 Cloud Deployment & LLM Coaching (Weeks 6–7): Migrate SQLite to managed PostgreSQL (Neon/Supabase), deploy the Dockerized FastAPI service to Render, Railway, or Hugging Face Spaces with Groq/Gemini API keys enabled so the Android app operates anywhere on mobile data without a local laptop.",
                "• Final Testing & Release Packaging (Week 8): Conduct multi-speaker usability testing across 15–20 student participants, polish pronunciation/GOP metrics, and generate the signed release APK/AAB."
            ]),
        ],
    ),
    (
        "7. CONCLUSION",
        [
            ("7.1 Summary of Phase-1 Progress", [
                "Play Extempore – Communication Improvement System has progressed from conceptual synopsis to a fully functional, smartphone-tested Phase-1 prototype. The application successfully integrates gamified topic discovery, live-world news prompt ingestion, real-time 16 kHz WAV speech capture, local Whisper transcription, Librosa acoustic fluency extraction, hybrid spaCy + LanguageTool grammar checking, and all-MiniLM-L6-v2 semantic off-topic gating within a responsive Kotlin + Jetpack Compose interface.",
                "Empirical testing on real student recordings demonstrated clear discrimination between fluent on-topic speeches, ungrammatical responses, and completely off-topic attempts. With the core mobile client, AI evaluation pipeline, and database schema verified, the project is well positioned for Phase-2 XGBoost model training, user authentication, and 24/7 cloud deployment."
            ]),
        ],
    ),
]

TECH_TABLE_ROWS = [
    ["Component", "Technology Implemented (Phase 1)", "Purpose in System"],
    ["Mobile Frontend", "Kotlin + Jetpack Compose (Material 3)", "2-tab UI, Wheel/Dice/Mystery Box, sliders, WAV capture"],
    ["Backend Framework", "Python 3.9 + FastAPI + Uvicorn", "REST endpoints, multipart audio handling, orchestration"],
    ["Speech Recognition", "faster-whisper (tiny.en, INT8) / Groq API", "Low-latency local or cloud speech-to-text"],
    ["Acoustic Analysis", "Librosa + SoundFile + NumPy", "Duration, pauses/min, YIN pitch std, RMS energy"],
    ["Grammar Analysis", "spaCy (en_core_web_sm) + LanguageTool API", "Dependency agreement rules & grammar error detection"],
    ["Semantic Relevance", "FastEmbed (all-MiniLM-L6-v2 ONNX)", "Full-speech & chunk-level off-topic/drift detection"],
    ["Live Topic Bank", "BBC News RSS + SQLite/PostgreSQL", "Dynamic real-world topic ingestion & session storage"],
    ["Data Visualization", "Custom Jetpack Compose Canvas Charts", "Toggleable Bar & Smooth Bezier Line progress graphs"],
]

EVAL_TABLE_ROWS = [
    ["Test Case / Recorded Prompt", "Speech Profile", "Key Metrics Observed", "System Behavior Verified"],
    ["A person who inspires you (60s)", "148 words, 148 WPM, 11 pauses, clean grammar", "Fluency 100, Grammar 97–98, Relevance 75", "High score unlocked via pauses/min & Root TTR"],
    ["Your favorite movie or book", "137 WPM, deliberate broken grammar", "Grammar 35, 5 errors flagged (e.g., who have → who has)", "Caught tense & agreement slips missed by regex"],
    ["Role of youth in society", "Spoke fluently about The Great Gatsby movie", "Cosine sim 0.117, Relevance 0%, Overall <= 18", "Strict off-topic gate blocked fluency gaming"],
    ["Mixed drift test (Youth + Gatsby)", "1 on-topic sentence followed by movie drift", "Partial Relevance 44% (partial_drift)", "Chunk-level embedding captured mid-speech drift"],
]

REFERENCES = [
    "[1] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, “Robust Speech Recognition via Large-Scale Weak Supervision,” Proc. 40th Int. Conf. Machine Learning (ICML), vol. 202, pp. 28492–28518, 2023.",
    "[2] K. Omelianchuk, V. Atrasevych, A. Chernodub, and O. Skurzhanskyi, “GECToR – Grammatical Error Correction: Tag, Not Rewrite,” Proc. 15th Workshop on Innovative Use of NLP for Building Educational Applications, pp. 163–170, 2020.",
    "[3] N. Reimers and I. Gurevych, “Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,” Proc. EMNLP-IJCNLP, pp. 3982–3992, 2019.",
    "[4] S. M. Witt and S. J. Young, “Phone-level pronunciation scoring and assessment for interactive language learning,” Speech Communication, vol. 30, no. 2–3, pp. 95–108, 2000.",
    "[5] T. Chen and C. Guestrin, “XGBoost: A Scalable Tree Boosting System,” Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, pp. 785–794, 2016.",
    "[6] LanguageTool, “LanguageTool: Open Source Grammar, Style and Spell Checker API,” [Online]. Available: https://languagetool.org/",
    "[7] M. Honnibal and I. Montani, “spaCy 2: Natural language understanding with Bloom embeddings, convolutional neural networks and incremental parsing,” Explosion AI, 2017.",
    "[8] B. McFee et al., “librosa: Audio and Music Signal Analysis in Python,” Proc. 14th Python in Science Conf. (SciPy), pp. 18–24, 2015.",
    "[9] J. Zhang et al., “speechocean762: An Open-Source Non-Native English Speech Corpus for Pronunciation Assessment,” Proc. Interspeech, pp. 3710–3714, 2021.",
]


# ---------------------------------------------------------------------------
# PDF Generator (Two-Pass for Accurate Dynamic Table of Contents)
# ---------------------------------------------------------------------------

class ReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename, toc_map: dict, **kw):
        super().__init__(filename, **kw)
        self.toc_map = toc_map

    def afterFlowable(self, flowable):
        key = getattr(flowable, "_toc_key", None)
        if key:
            self.toc_map[key] = self.page


def _draw_cover_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    margin = 14 * mm
    canvas.setLineWidth(2.6)
    canvas.setStrokeColor(colors.black)
    canvas.rect(margin, margin, w - 2 * margin, h - 2 * margin)
    canvas.restoreState()


def _draw_numbered_page(canvas, doc):
    canvas.saveState()
    w, _ = A4
    y_line = 20 * mm
    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.setLineWidth(0.75)
    canvas.line(25 * mm, y_line, w - 25 * mm, y_line)
    canvas.setFont("Times-Roman", 10.5)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(25 * mm, 14.5 * mm, f"{doc.page} | P a g e")
    canvas.restoreState()


def build_pdf(toc_map: dict) -> dict:
    collected_toc = {}
    doc = ReportDocTemplate(
        str(PDF_OUT),
        toc_map=collected_toc,
        pagesize=A4,
        leftMargin=25 * mm,
        rightMargin=25 * mm,
        topMargin=22 * mm,
        bottomMargin=25 * mm,
    )

    frame_cover = Frame(20 * mm, 20 * mm, A4[0] - 40 * mm, A4[1] - 40 * mm, id="cover")
    frame_body = Frame(25 * mm, 24 * mm, A4[0] - 50 * mm, A4[1] - 46 * mm, id="body")

    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[frame_cover], onPage=_draw_cover_page),
        PageTemplate(id="Numbered", frames=[frame_body], onPage=_draw_numbered_page),
    ])

    styles = getSampleStyleSheet()
    s_cover_big = ParagraphStyle("CoverBig", fontName="Times-Bold", fontSize=18, leading=24, alignment=TA_CENTER)
    s_cover_italic = ParagraphStyle("CoverItalic", fontName="Times-Italic", fontSize=14, leading=20, alignment=TA_CENTER)
    s_cover_sub = ParagraphStyle("CoverSub", fontName="Times-Bold", fontSize=12.5, leading=18, alignment=TA_CENTER)
    s_cover_norm = ParagraphStyle("CoverNorm", fontName="Times-Roman", fontSize=11.5, leading=16, alignment=TA_CENTER)

    s_h_center = ParagraphStyle("HCenter", fontName="Times-Bold", fontSize=15, leading=20, alignment=TA_CENTER, spaceAfter=14)
    s_h1 = ParagraphStyle("H1", fontName="Times-Bold", fontSize=14, leading=19, alignment=TA_LEFT, spaceBefore=6, spaceAfter=8)
    s_h2 = ParagraphStyle("H2", fontName="Times-Bold", fontSize=11.5, leading=16, alignment=TA_LEFT, spaceBefore=8, spaceAfter=4)
    s_body = ParagraphStyle("Body", fontName="Times-Roman", fontSize=11, leading=16.5, alignment=TA_JUSTIFY, spaceAfter=7)
    s_bullet = ParagraphStyle("Bullet", fontName="Times-Roman", fontSize=10.8, leading=15.5, alignment=TA_JUSTIFY, leftIndent=14, spaceAfter=4)
    s_caption = ParagraphStyle("Caption", fontName="Times-Bold", fontSize=9.5, leading=13, alignment=TA_CENTER, spaceBefore=4, spaceAfter=10)
    s_tbl_hdr = ParagraphStyle("TblHdr", fontName="Times-Bold", fontSize=9.5, leading=12, alignment=TA_LEFT)
    s_tbl_cell = ParagraphStyle("TblCell", fontName="Times-Roman", fontSize=9.2, leading=12.5, alignment=TA_LEFT)

    story = []

    # ---- PAGE 1: COVER PAGE ----
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph("A Progress Report", s_cover_big))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Of", s_cover_italic))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Project", s_cover_sub))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("On", s_cover_italic))
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph("“PLAY EXTEMPORE – COMMUNICATION<br/>IMPROVEMENT SYSTEM”", s_cover_big))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("<i>Submitted in partial fulfilment of the requirement for the award of the degree of</i>", s_cover_norm))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("BACHELOR OF TECHNOLOGY", s_cover_sub))
    story.append(Paragraph("IN", s_cover_sub))
    story.append(Paragraph("COMPUTER SCIENCE &amp; ENGINEERING", s_cover_sub))
    story.append(Paragraph("(Artificial Intelligence &amp; Machine Learning Specialization)", s_cover_norm))
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph("<i>Under the Guidance of</i>", s_cover_norm))
    story.append(Paragraph("<b>Ms. Swati Devliyal</b>", s_cover_norm))
    story.append(Paragraph("Project Mentor", s_cover_norm))
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph("<b>Project Team ID: MP2026CSE339</b>", s_cover_norm))
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph("<b>Submitted By</b>", s_cover_norm))
    story.append(Spacer(1, 3 * mm))

    student_tbl = Table(
        [
            [Paragraph("<b>Shambhavi Gupta</b>", s_cover_norm), Paragraph("<b>Enrollment No.: GE-232024106</b>", s_cover_norm)],
            [Paragraph("<b>Utkarsh Prakash Singh</b>", s_cover_norm), Paragraph("<b>Enrollment No.: GE-232024129</b>", s_cover_norm)],
        ],
        colWidths=[75 * mm, 75 * mm],
    )
    story.append(student_tbl)
    story.append(Spacer(1, 14 * mm))
    story.append(Paragraph("DEPARTMENT OF COMPUTER SCIENCE &amp; ENGINEERING", s_cover_sub))
    story.append(Paragraph("GRAPHIC ERA DEEMED TO BE UNIVERSITY", s_cover_sub))
    story.append(Paragraph("DEHRADUN", s_cover_norm))
    story.append(Paragraph("DECEMBER 2026", s_cover_norm))

    story.append(NextPageTemplate("Numbered"))
    story.append(PageBreak())

    # ---- PAGE 2: CERTIFICATE ----
    story.append(Paragraph("CERTIFICATE", s_h_center))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(
        "This is to certify that the project report entitled <b>“Play Extempore – Communication Improvement System”</b> "
        "is being submitted by <b>Shambhavi Gupta (GE-232024106)</b> and <b>Utkarsh Prakash Singh (GE-232024129)</b> "
        "for the partial fulfillment of the requirement for the award of the degree of <b>B. Tech-CSE "
        "(Artificial Intelligence &amp; Machine Learning Specialization)</b> in Department of Computer Science &amp; Engineering, "
        "Graphic Era Deemed to be University, Dehradun, and is a record of their own work carried out under my supervision. "
        "The matter embodied in the report has not been submitted in any other university or institution for the award of any degree.",
        s_body,
    ))
    story.append(Spacer(1, 28 * mm))
    story.append(Paragraph("<b>Ms. Swati Devliyal</b>", s_body))
    story.append(Paragraph("Project Mentor", s_body))
    story.append(Paragraph("Department of Computer Science and Engineering,", s_body))
    story.append(Paragraph("Graphic Era Deemed to be University, Dehradun, India.", s_body))
    story.append(PageBreak())

    # ---- PAGE 3: DECLARATION ----
    story.append(Paragraph("DECLARATION", s_h_center))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(
        "We hereby declare that the project report entitled <b>“Play Extempore – Communication Improvement System”</b> "
        "is being submitted for the partial fulfillment of the requirement for the award of the degree of "
        "<b>B. Tech-CSE (Artificial Intelligence &amp; Machine Learning Specialization)</b> in Department of Computer Science "
        "&amp; Engineering, Graphic Era Deemed to be University, Dehradun, is our original work and has not been submitted to "
        "any other university or institution for the award of any degree or diploma.",
        s_body,
    ))
    story.append(Spacer(1, 28 * mm))
    decl_tbl = Table(
        [
            [Paragraph("<b>Shambhavi Gupta (GE-232024106)</b>", s_body), Paragraph("<b>Signature</b>", s_body)],
            [Paragraph("<b>Utkarsh Prakash Singh (GE-232024129)</b>", s_body), Paragraph("<b>Signature</b>", s_body)],
        ],
        colWidths=[105 * mm, 45 * mm],
    )
    decl_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BOTTOMPADDING", (0, 0), (-1, -1), 14)]))
    story.append(decl_tbl)
    story.append(PageBreak())

    # ---- PAGE 4: TABLE OF CONTENTS ----
    story.append(Paragraph("TABLE OF CONTENTS", s_h_center))
    story.append(Spacer(1, 4 * mm))

    toc_entries = [
        ("", "Abstract", "Abstract"),
        ("1.", "Introduction", "1. INTRODUCTION"),
        ("2.", "Literature Review", "2. LITERATURE REVIEW"),
        ("3.", "Problem Statement & Objectives", "3. PROBLEM STATEMENT & OBJECTIVES"),
        ("4.", "Methodology", "4. METHODOLOGY"),
        ("5.", "Result and Discussion", "5. RESULT AND DISCUSSION"),
        ("6.", "Future Work Plan", "6. FUTURE WORK PLAN"),
        ("7.", "Conclusion", "7. CONCLUSION"),
        ("", "References", "REFERENCES"),
    ]
    toc_rows = [[
        Paragraph("<b>S.No.</b>", s_tbl_hdr),
        Paragraph("<b>CONTENT</b>", s_tbl_hdr),
        Paragraph("<b>PAGE NO.</b>", s_tbl_hdr),
    ]]
    for sno, label, key in toc_entries:
        pg = str(toc_map.get(key, "—"))
        toc_rows.append([
            Paragraph(sno, s_tbl_cell),
            Paragraph(label, s_tbl_cell),
            Paragraph(pg, ParagraphStyle("TocPg", parent=s_tbl_cell, alignment=TA_CENTER)),
        ])

    toc_table = Table(toc_rows, colWidths=[22 * mm, 108 * mm, 28 * mm])
    toc_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.7, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(toc_table)
    story.append(PageBreak())

    # ---- ABSTRACT ----
    p_abs = Paragraph("ABSTRACT", s_h_center)
    p_abs._toc_key = "Abstract"
    story.append(p_abs)
    for para in ABSTRACT_PARAS:
        story.append(Paragraph(para, s_body))
    story.append(PageBreak())

    # ---- CHAPTERS 1..7 ----
    for sec_title, subsections in SECTIONS:
        h = Paragraph(sec_title, s_h1)
        h._toc_key = sec_title
        story.append(h)

        for sub_title, paragraphs in subsections:
            story.append(Paragraph(sub_title, s_h2))
            for p_text in paragraphs:
                if p_text.startswith("•"):
                    story.append(Paragraph(p_text, s_bullet))
                else:
                    story.append(Paragraph(p_text, s_body))

            # Insert Fig 4.1 after Section 4.1
            if sub_title == "4.1 System Architecture" and ARCH_IMG.exists():
                story.append(Spacer(1, 3 * mm))
                story.append(RLImage(str(ARCH_IMG), width=155 * mm, height=84 * mm))
                story.append(Paragraph("Fig. 4.1 Implemented System Architecture — Play Extempore", s_caption))

            # Insert Tech Stack Table after Section 4.6
            if sub_title == "4.6 Implemented Hardware & Software Stack":
                t_data = [
                    [Paragraph(c, s_tbl_hdr if r_i == 0 else s_tbl_cell) for c in row]
                    for r_i, row in enumerate(TECH_TABLE_ROWS)
                ]
                tbl = Table(t_data, colWidths=[38 * mm, 58 * mm, 62 * mm], repeatRows=1)
                tbl.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(tbl)
                story.append(Paragraph("Table 4.1 Implemented Technology Stack (Phase 1)", s_caption))

            # Insert Evaluation Table after Section 5.2
            if sub_title == "5.2 Calibration & Edge-Case Evaluation Results":
                e_data = [
                    [Paragraph(c, s_tbl_hdr if r_i == 0 else s_tbl_cell) for c in row]
                    for r_i, row in enumerate(EVAL_TABLE_ROWS)
                ]
                etbl = Table(e_data, colWidths=[38 * mm, 40 * mm, 42 * mm, 38 * mm], repeatRows=1)
                etbl.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(etbl)
                story.append(Paragraph("Table 5.1 Live Device Verification and Edge-Case Scoring Results", s_caption))

            # Insert Phone Screenshots after Section 5.3
            if sub_title == "5.3 User Interface & Insights Visualization" and RES_IMG.exists() and INSIGHTS_IMG.exists():
                img_tbl = Table(
                    [
                        [
                            RLImage(str(RES_IMG), width=52 * mm, height=112 * mm),
                            RLImage(str(INSIGHTS_IMG), width=52 * mm, height=112 * mm),
                        ],
                        [
                            Paragraph("Fig. 5.1 Live Results Screen (148 WPM Transcript)", s_caption),
                            Paragraph("Fig. 5.2 Insights Dashboard & Progress Graph", s_caption),
                        ],
                    ],
                    colWidths=[76 * mm, 76 * mm],
                )
                img_tbl.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
                story.append(Spacer(1, 3 * mm))
                story.append(img_tbl)

        story.append(PageBreak())

    # ---- REFERENCES ----
    h_ref = Paragraph("REFERENCES", s_h1)
    h_ref._toc_key = "REFERENCES"
    story.append(h_ref)
    for ref in REFERENCES:
        story.append(Paragraph(ref, ParagraphStyle("Ref", parent=s_body, leftIndent=16, firstLineIndent=-16, spaceAfter=5)))

    doc.build(story)
    return collected_toc


def build_docx(toc_map: dict) -> None:
    """Create an editable .docx version matching the Progress Report structure."""
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.9)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11.5)

    def add_centered(text, size=12, bold=False, italic=False, space_after=6):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space_after)
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
        return p

    # Cover Page
    add_centered("A Progress Report", 18, bold=True, space_after=4)
    add_centered("Of", 14, italic=True, space_after=4)
    add_centered("Project", 13, bold=True, space_after=4)
    add_centered("On", 14, italic=True, space_after=6)
    add_centered("“PLAY EXTEMPORE – COMMUNICATION\nIMPROVEMENT SYSTEM”", 17, bold=True, space_after=14)
    add_centered("Submitted in partial fulfilment of the requirement for the award of the degree of", 11, italic=True, space_after=6)
    add_centered("BACHELOR OF TECHNOLOGY\nIN\nCOMPUTER SCIENCE & ENGINEERING", 12, bold=True, space_after=4)
    add_centered("(Artificial Intelligence & Machine Learning Specialization)", 11, space_after=16)
    add_centered("Under the Guidance of", 11, italic=True, space_after=2)
    add_centered("Ms. Swati Devliyal\nProject Mentor", 11.5, bold=True, space_after=8)
    add_centered("Project Team ID: MP2026CSE339", 11.5, bold=True, space_after=16)
    add_centered("Submitted By", 11.5, bold=True, space_after=4)
    add_centered("Shambhavi Gupta — Enrollment No.: GE-232024106\nUtkarsh Prakash Singh — Enrollment No.: GE-232024129", 11.5, bold=True, space_after=20)
    add_centered("DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING\nGRAPHIC ERA DEEMED TO BE UNIVERSITY\nDEHRADUN\nDECEMBER 2026", 12, bold=True, space_after=0)
    doc.add_page_break()

    # Certificate
    add_centered("CERTIFICATE", 15, bold=True, space_after=16)
    p = doc.add_paragraph(
        "This is to certify that the project report entitled “Play Extempore – Communication Improvement System” "
        "is being submitted by Shambhavi Gupta (GE-232024106) and Utkarsh Prakash Singh (GE-232024129) "
        "for the partial fulfillment of the requirement for the award of the degree of B. Tech-CSE "
        "(Artificial Intelligence & Machine Learning Specialization) in Department of Computer Science & Engineering, "
        "Graphic Era Deemed to be University, Dehradun, and is a record of their own work carried out under my supervision. "
        "The matter embodied in the report has not been submitted in any other university or institution for the award of any degree."
    )
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.add_paragraph("\n\nMs. Swati Devliyal\nProject Mentor\nDepartment of Computer Science and Engineering,\nGraphic Era Deemed to be University, Dehradun, India.")
    doc.add_page_break()

    # Declaration
    add_centered("DECLARATION", 15, bold=True, space_after=16)
    p2 = doc.add_paragraph(
        "We hereby declare that the project report entitled “Play Extempore – Communication Improvement System” "
        "is being submitted for the partial fulfillment of the requirement for the award of the degree of "
        "B. Tech-CSE (Artificial Intelligence & Machine Learning Specialization) in Department of Computer Science & Engineering, "
        "Graphic Era Deemed to be University, Dehradun, is our original work and has not been submitted to any other university or institution "
        "for the award of any degree or diploma."
    )
    p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.add_paragraph("\n\nShambhavi Gupta (GE-232024106)                    Signature\nUtkarsh Prakash Singh (GE-232024129)              Signature")
    doc.add_page_break()

    # Table of Contents
    add_centered("TABLE OF CONTENTS", 15, bold=True, space_after=12)
    toc_tbl = doc.add_table(rows=1, cols=3)
    toc_tbl.style = "Table Grid"
    hdr = toc_tbl.rows[0].cells
    hdr[0].text, hdr[1].text, hdr[2].text = "S.No.", "CONTENT", "PAGE NO."
    for sno, name, key in [
        ("", "Abstract", "Abstract"),
        ("1.", "Introduction", "1. INTRODUCTION"),
        ("2.", "Literature Review", "2. LITERATURE REVIEW"),
        ("3.", "Problem Statement & Objectives", "3. PROBLEM STATEMENT & OBJECTIVES"),
        ("4.", "Methodology", "4. METHODOLOGY"),
        ("5.", "Result and Discussion", "5. RESULT AND DISCUSSION"),
        ("6.", "Future Work Plan", "6. FUTURE WORK PLAN"),
        ("7.", "Conclusion", "7. CONCLUSION"),
        ("", "References", "REFERENCES"),
    ]:
        row = toc_tbl.add_row().cells
        row[0].text, row[1].text, row[2].text = sno, name, str(toc_map.get(key, "—"))
    doc.add_page_break()

    # Abstract
    add_centered("ABSTRACT", 15, bold=True, space_after=12)
    for para in ABSTRACT_PARAS:
        p_a = doc.add_paragraph(para)
        p_a.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.add_page_break()

    # Sections
    for sec_title, subsections in SECTIONS:
        h = doc.add_paragraph()
        r = h.add_run(sec_title)
        r.bold = True
        r.font.size = Pt(14)

        for sub_title, paragraphs in subsections:
            sh = doc.add_paragraph()
            sr = sh.add_run(sub_title)
            sr.bold = True
            sr.font.size = Pt(12)
            for p_text in paragraphs:
                bp = doc.add_paragraph(p_text)
                bp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

            if sub_title == "4.1 System Architecture" and ARCH_IMG.exists():
                doc.add_picture(str(ARCH_IMG), width=Inches(6.0))
                add_centered("Fig. 4.1 Implemented System Architecture — Play Extempore", 10, bold=True)

            if sub_title == "4.6 Implemented Hardware & Software Stack":
                t = doc.add_table(rows=len(TECH_TABLE_ROWS), cols=3)
                t.style = "Table Grid"
                for r_i, row_vals in enumerate(TECH_TABLE_ROWS):
                    for c_i, val in enumerate(row_vals):
                        t.rows[r_i].cells[c_i].text = val
                add_centered("Table 4.1 Implemented Technology Stack (Phase 1)", 10, bold=True)

            if sub_title == "5.2 Calibration & Edge-Case Evaluation Results":
                t2 = doc.add_table(rows=len(EVAL_TABLE_ROWS), cols=4)
                t2.style = "Table Grid"
                for r_i, row_vals in enumerate(EVAL_TABLE_ROWS):
                    for c_i, val in enumerate(row_vals):
                        t2.rows[r_i].cells[c_i].text = val
                add_centered("Table 5.1 Live Device Verification and Edge-Case Scoring Results", 10, bold=True)

            if sub_title == "5.3 User Interface & Insights Visualization" and RES_IMG.exists() and INSIGHTS_IMG.exists():
                it = doc.add_table(rows=2, cols=2)
                it.rows[0].cells[0].paragraphs[0].add_run().add_picture(str(RES_IMG), width=Inches(2.1))
                it.rows[0].cells[1].paragraphs[0].add_run().add_picture(str(INSIGHTS_IMG), width=Inches(2.1))
                it.rows[1].cells[0].text = "Fig. 5.1 Live Results Screen (148 WPM Transcript)"
                it.rows[1].cells[1].text = "Fig. 5.2 Insights Dashboard & Progress Graph"

        doc.add_page_break()

    # References
    rh = doc.add_paragraph()
    rr = rh.add_run("REFERENCES")
    rr.bold = True
    rr.font.size = Pt(14)
    for ref in REFERENCES:
        rp = doc.add_paragraph(ref)
        rp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    doc.save(DOCX_OUT)


if __name__ == "__main__":
    prepare_screenshots()
    build_architecture_diagram()
    # Two-pass PDF build so Table of Contents receives exact rendered page numbers
    pass1_toc = build_pdf({})
    final_toc = build_pdf(pass1_toc)
    build_docx(final_toc)
    print("Generated PDF:", PDF_OUT)
    print("Generated DOCX:", DOCX_OUT)
    print("TOC Page Mapping:", final_toc)

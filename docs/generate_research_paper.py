"""Generate 1-Column Academic Research Paper (.pdf and .docx) for Play Extempore,
following IEEE scholarly structure and Master Prompt guidelines in a single-column layout.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

DOCS_DIR = Path(__file__).resolve().parent
ASSETS_DIR = DOCS_DIR / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

PIPE_IMG = ASSETS_DIR / "ieee_fig1_pipeline.png"
RES_IMG = ASSETS_DIR / "fig5_1_results.png"
INSIGHTS_IMG = ASSETS_DIR / "fig5_2_insights.png"

PDF_OUT = DOCS_DIR / "PlayExtempore_IEEE_Research_Paper.pdf"
DOCX_OUT = DOCS_DIR / "PlayExtempore_IEEE_Research_Paper.docx"


def build_compact_pipeline_diagram() -> None:
    """Compact crisp IEEE-style block diagram suitable for a single 3.4-inch column."""
    w, h = 920, 620
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)
    try:
        f_hdr = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
        f_txt = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
    except Exception:
        f_hdr = ImageFont.load_default()
        f_txt = f_hdr

    def box(x, y, bw, bh, title, sub, fill="#F8FAFC", border="#1E3A8A"):
        draw.rounded_rectangle([x, y, x + bw, y + bh], radius=10, fill=fill, outline=border, width=3)
        draw.text((x + bw / 2, y + bh * 0.34), title, fill="#0F172A", font=f_hdr, anchor="mm")
        draw.text((x + bw / 2, y + bh * 0.70), sub, fill="#334155", font=f_txt, anchor="mm")

    def arrow(x1, y1, x2, y2):
        draw.line([x1, y1, x2, y2], fill="#1E293B", width=3)
        if abs(x2 - x1) >= abs(y2 - y1):
            dx = -10 if x2 > x1 else 10
            draw.polygon([(x2, y2), (x2 + dx, y2 - 6), (x2 + dx, y2 + 6)], fill="#1E293B")
        else:
            dy = -10 if y2 > y1 else 10
            draw.polygon([(x2, y2), (x2 - 6, y2 + dy), (x2 + 6, y2 + dy)], fill="#1E293B")

    box(160, 20, 600, 82, "[1] ANDROID CLIENT (Kotlin + Compose)", "16kHz PCM WAV Capture + BBC RSS Live Topics", fill="#EEF2FF")
    arrow(460, 102, 460, 145)
    box(160, 145, 600, 82, "[2] FASTAPI ORCHESTRATOR (REST / Multipart)", "Fixed Content-Length + Connection: close", fill="#ECFEFF", border="#0E7490")

    draw.line([460, 227, 460, 252, 230, 252], fill="#1E293B", width=3)
    draw.line([460, 252, 690, 252], fill="#1E293B", width=3)
    arrow(230, 252, 230, 275)
    arrow(690, 252, 690, 275)

    box(30, 275, 400, 95, "[3A] ASR & ACOUSTICS", "faster-whisper (tiny.en)\n+ Librosa (Pauses/min, YIN)", fill="#F0FDF4", border="#15803D")
    box(490, 275, 400, 95, "[3B] GRAMMAR & RELEVANCE", "spaCy + LanguageTool API\n+ all-MiniLM-L6-v2 Chunks", fill="#FFFBEB", border="#B45309")

    draw.line([230, 370, 230, 402, 460, 402], fill="#1E293B", width=3)
    draw.line([690, 370, 690, 402, 460, 402], fill="#1E293B", width=3)
    arrow(460, 402, 460, 425)

    box(110, 425, 700, 82, "[4] SCORING RUBRIC & OFF-TOPIC GATE", "Root TTR + Normalized Fluency + Relevance Cap (0% -> <=18)", fill="#FAF5FF", border="#6D28D9")
    arrow(460, 507, 460, 532)
    box(110, 532, 700, 74, "[5] SQLITE / POSTGRESQL + INSIGHTS UI", "5-Metric Breakdown, Grammar Fixes & Bar/Line Trends", fill="#F1F5F9", border="#334155")

    img.save(PIPE_IMG)


PAPER_TITLE = "Play Extempore: A Gamified Spontaneous English Speaking Coach with Hybrid NLP and Semantic Off-Topic Gating"

ABSTRACT_TEXT = (
    "<b><i>Abstract</i>—Spontaneous spoken communication under time pressure remains difficult for non-native "
    "English learners because conventional language-learning tools emphasize static vocabulary drills and scripted "
    "lessons rather than unpredictable speaking practice. This paper presents the design, Phase-I implementation, "
    "and preliminary verification of <i>Play Extempore</i>, a client-server mobile speaking coach combining a Kotlin "
    "and Jetpack Compose Android application with a Python FastAPI evaluation pipeline. To preserve spontaneity, "
    "prompts remain hidden until revealed through five interactive selection modes alongside configurable speaking "
    "durations (30–120 s) and difficulty-capped preparation timers (30 s Easy, 60 s Medium, 90 s Hard). Beyond "
    "curated prompts, the backend ingests live-world headlines from BBC News RSS feeds into a relational topic store. "
    "Each session records uncompressed 16 kHz mono PCM WAV audio and transcribes it using INT8-quantized "
    "<i>faster-whisper</i> (tiny.en). Librosa extracts normalized pauses per minute, F0 pitch variation, and RMS energy; "
    "grammar is assessed by fusing spaCy dependency-tree rules with the LanguageTool API; lexical richness is "
    "quantified via Guiraud's Root Type-Token Ratio; and semantic relevance is evaluated across full transcripts and "
    "sentence chunks using <i>all-MiniLM-L6-v2</i> embeddings via FastEmbed. Preliminary single-device scenario trials "
    "demonstrate transparent separation across fluent on-topic speech (Fluency 100, Grammar 97–98), ungrammatical "
    "speech (Grammar 35, 5 errors flagged), fluent off-topic speech (Relevance 0%, Overall capped at 18), and partial "
    "topic drift (Relevance 44%).</b>"
)

INDEX_TERMS = (
    "<b><i>Index Terms</i>—Automated Speaking Assessment, Computer-Assisted Language Learning, "
    "Off-Topic Detection, Semantic Similarity, Spoken Grammar Analysis, Speech Recognition.</b>"
)

INTRO_PARAS = [
    "Effective oral communication requires organizing ideas rapidly and articulating coherent arguments without advance scripting. Although many university students perform well on written grammar and reading tests, they often experience hesitation, filler-word overuse, and structural collapse during extempore discussions, technical interviews, and viva examinations. Repeated, low-pressure spontaneous speaking practice paired with immediate diagnostic feedback is therefore essential.",
    "Existing mobile language-learning applications exhibit three operational deficiencies for spontaneous speaking training:",
    "• <b>Static and Predictable Prompt Pools:</b> Fixed lesson lists allow learners to prepare mentally in advance and fail to reflect evolving real-world topics.",
    "• <b>Lenient Keyword-Based Topic Evaluation:</b> Surface word-overlap checks fail to penalize fluent speakers who recite unrelated memorized speeches or drift off-topic mid-response [1], [2].",
    "• <b>Uncalibrated Fluency and Grammar Heuristics:</b> Raw pause thresholds penalize longer 60–120 s speeches for natural sentence-boundary breathing, while naive pattern matching misses relative-clause agreement and tense-aspect errors in automatic speech recognition (ASR) transcripts.",
    "To investigate these limitations, this study addresses three research questions: <b>(RQ1)</b> Can a decoupled Kotlin–FastAPI architecture execute local ASR, acoustic prosody extraction, and semantic scoring with low mobile latency? <b>(RQ2)</b> Does chunk-level sentence embedding similarity distinguish completely off-topic responses (0% relevance) and mid-speech drift from on-topic speeches? <b>(RQ3)</b> Does combining spaCy dependency rules with LanguageTool improve spoken grammar error detection over basic heuristics?",
    "Correspondingly, the research objectives and Phase-I contributions are: (1) implement a two-tab Android client with five hidden-topic game modes, capped preparation sliders, and lossless 16 kHz WAV capture; (2) integrate live BBC News RSS topic ingestion into SQLite/PostgreSQL; (3) construct a hybrid <i>faster-whisper</i>, Librosa, spaCy/LanguageTool, and <i>all-MiniLM-L6-v2</i> evaluation pipeline with formal scoring equations; and (4) validate prototype behavior across controlled benchmark scenarios while documenting Phase-II dataset and deployment requirements."
]

LIT_PARAS = [
    "Automated speaking assessment integrates ASR, Spoken Grammatical Error Correction (SGEC), prosodic fluency analysis, and semantic off-topic detection. Radford et al. [3] introduced Whisper, demonstrating strong zero-shot transcription across diverse accents and noise conditions. Building upon Whisper, Bannò et al. [4] (ICASSP 2024) evaluated end-to-end Whisper-based SGEC pipelines, highlighting the sensitivity of downstream grammar evaluators to ASR punctuation and disfluency artifacts. For resource-constrained student hardware, CTranslate2 [5] enables INT8 CPU execution via <i>faster-whisper</i> without requiring GPU VRAM.",
    "For text-based Grammatical Error Correction, Omelianchuk et al. [6] proposed GECToR, formulating GEC as sequence tagging. However, our software compatibility audit verified that the original <i>grammarly/gector</i> codebase depends on Python 3.7 and deprecated AllenNLP modules incompatible with modern Python runtimes. Consequently, Phase-I combines spaCy [7] dependency parsing with LanguageTool [8] while filtering punctuation rules that generate false positives on conversational ASR output.",
    "Off-topic spoken response detection has progressed from lexical overlap and RNN language models [9] to transformer semantic representations. Reimers and Gurevych [10] introduced Sentence-BERT (SBERT) for efficient cosine-similarity comparison. Fan et al. [2] (IEEE ICTAI 2023) combined Siamese networks with cross-attention for short-answer off-topic detection, and AbdelRahman and Mahmood [1] (2025) systematically reviewed the shift from lexical matching to dense semantic modeling. Nevertheless, single-vector document embeddings can mask mid-speech topic drift when an initial on-topic sentence is followed by unrelated content.",
    "On the acoustic dimension, Witt and Young [11] established Goodness of Pronunciation (GOP), while Librosa [12] supports accessible extraction of speech intervals, pauses, pitch contours, and RMS energy. For holistic proficiency estimation, Chen and Guestrin [13] introduced XGBoost, and Zhang et al. [14] released SpeechOcean762 (5,000 annotated non-native utterances). Table I summarizes how Play Extempore bridges existing gaps in spontaneous mobile practice."
]

TABLE_1 = [
    ["Study / Resource", "Core Method", "Domain / Corpus", "Gap Relative to Spontaneous Mobile CALL"],
    ["Radford et al. [3] (2023)", "Whisper ASR", "Multilingual Speech", "Transcription only; no fluency or relevance scoring"],
    ["Bannò et al. [4] (2024)", "Whisper SGEC", "Spoken Learner Tests", "Server-scale transformers; no mobile game UX"],
    ["Omelianchuk et al. [6] (2020)", "GECToR Tagging", "Written GEC", "Legacy Python 3.7 / AllenNLP runtime conflict"],
    ["Fan et al. [2] (2023)", "Siamese + Cross-Attn", "Textual Assessment", "Not paired with ASR acoustics or chunk drift"],
    ["Zhang et al. [14] (2021)", "SpeechOcean762", "5,000 Read Utterances", "Read speech only; no open-topic relevance check"],
    ["Play Extempore (Phase I)", "Whisper + Librosa + spaCy/LT + MiniLM", "Spontaneous Mobile Speech", "Interpretable rubric in Phase I; XGBoost in Phase II"],
]

METHOD_A = [
    "Play Extempore separates responsive mobile interaction from Python NLP inference (Fig. 1). Each session executes across five stages: (1) <i>Surprise Selection &amp; Capped Prep</i>, where the prompt stays hidden during Wheel, Dice, Mystery Box, Surprise Me, or Category animations until the emerald preparation countdown begins; (2) <i>Lossless 16 kHz PCM WAV Capture</i> via Android <i>AudioRecord</i> with Pause/Resume/Restart support; (3) <i>ASR &amp; Acoustic Extraction</i> using pre-loaded <i>faster-whisper</i> (tiny.en, INT8) and Librosa; (4) <i>Hybrid Grammar &amp; Chunk Relevance Scoring</i>; and (5) <i>Persistence &amp; Progress Visualization</i> in SQLite/PostgreSQL and Insights charts."
]

METHOD_B = [
    "The repository separates <i>android-app/</i> (Kotlin + Jetpack Compose) from <i>backend/app/services/</i>: <i>stt_service.py</i> caches the Whisper singleton (or calls Groq Whisper when configured); <i>audio_features.py</i> computes acoustic intervals (<i>top_db=28</i>, gap >= 250 ms) and YIN pitch variance; <i>grammar_service.py</i> applies spaCy <i>en_core_web_sm</i> dependency rules (relative-clause agreement, plural/singular verb mismatches, active-passive confusion, stative continuous misuse) alongside LanguageTool API calls; <i>nlp_service.py</i> embeds full transcripts and ~18-word speech chunks with <i>all-MiniLM-L6-v2</i>; and <i>topics_service.py</i> seeds 34 curated prompts while ingesting live BBC News RSS headlines."
]

METHOD_C = [
    "To normalize fluency across variable durations (30–120 s), speaking pause rate <i>p<sub>min</sub></i> and Guiraud's length-invariant Root Type-Token Ratio <i>R</i> are defined as:"
]

EQUATIONS_C = [
    ("<i>p<sub>min</sub> = N<sub>p</sub> / T<sub>min</sub></i>", "(1)"),
    ("<i>R = |V| / &radic;N<sub>w</sub></i>", "(2)"),
]

METHOD_C_AFTER_EQ12 = [
    "where <i>N<sub>p</sub></i> is the count of silent gaps >= 250 ms, <i>T<sub>min</sub></i> is total audio duration in minutes, |<i>V</i>| is unique word types, and <i>N<sub>w</sub></i> is total spoken tokens. Fluency penalizes only excessive hesitation (<i>p<sub>min</sub></i> > 14 or silence ratio <i>r<sub>sil</sub></i> > 0.28). For semantic relevance, let <i>s<sub>full</sub></i> denote cosine similarity between the topic prompt and full transcript, <i>s<sub>max</sub></i> the maximum similarity over ~18-word chunks, and <i>r<sub>c</sub></i> the fraction of chunks with similarity >= 0.30. Relevance score <i>S<sub>rel</sub></i> and gated overall score <i>S<sub>overall</sub></i> are computed as:"
]

EQUATIONS_C34 = [
    ("<i>S<sub>rel</sub> = 0</i> &nbsp;&nbsp;if <i>s<sub>full</sub></i> &le; 0.24 and <i>s<sub>max</sub></i> &le; 0.30", "(3)"),
    ("<i>S<sub>overall</sub> = min(S<sub>w</sub>, S<sub>rel</sub> + 18)</i> &nbsp;&nbsp;if <i>S<sub>rel</sub></i> &lt; 45", "(4)"),
]

METHOD_C_TAIL = [
    "where <i>S<sub>w</sub> = 0.25 S<sub>flu</sub> + 0.20 S<sub>clr</sub> + 0.20 S<sub>gram</sub> + 0.15 S<sub>voc</sub> + 0.20 S<sub>rel</sub></i> combines Fluency, Clarity, Grammar, Vocabulary, and Relevance. When <i>s<sub>max</sub></i> > 0.30 but <i>s<sub>full</sub></i> < 0.35 or <i>r<sub>c</sub></i> < 0.45, the response is flagged as <i>partial_drift</i> (12%–58%); otherwise <i>S<sub>rel</sub></i> scales over 62%–100%."
]

IMPL_PARAS = [
    "<b>A. Hardware and Software Environment:</b> Prototyping and device verification were conducted on an Apple Silicon MacBook Air (16 GB RAM) running Python 3.9.6, FastAPI 0.128, Uvicorn, <i>faster-whisper</i> 1.2.1, Librosa 0.11, spaCy 3.8.7, FastEmbed 0.7.4 (ONNX Runtime), and SQLAlchemy 2.0. The Android client (17.6 MB debug APK, minSdk 26, targetSdk 35) was built with Gradle 8.10.2 and tested on a Snapdragon 782G smartphone over Wi-Fi.",
    "<b>B. Live Topic Ingestion and Upload Reliability:</b> Calling <i>POST /api/v1/topics/refresh-live</i> parses BBC News RSS feeds across Technology, Environment, Health, and World/Society, expanding the verified database bank from 34 to 46 prompts. Initial Wi-Fi tests encountered HTTP keep-alive socket stalls (120 s client timeout despite 0.25 s server completion); adopting fixed <i>Content-Length</i> multipart payloads with <i>Connection: close</i>, startup model pre-warming, and single automatic retry eliminated stalls.",
    "<b>C. Ethical Considerations and Privacy:</b> Uploaded WAV files are written to secure server temporary files and unlinked immediately inside a <i>finally</i> block after feature extraction and transcription, avoiding persistent raw-audio storage. No public leaderboards or cross-user comparisons are exposed, ensuring private self-directed practice."
]

RESULTS_A = [
    "Automated <i>pytest</i> checks (3/3 passing) verified <i>/health</i> status, database topic retrieval, and end-to-end WAV upload persistence. Additionally, four structured benchmark scenarios were evaluated against real smartphone-recorded transcripts stored in SQLite (Table II). Note that Fig. 2 captures an earlier pre-calibration UI test (8:41 PM, prior to adding the Topic Card, Relevance bar, and normalized pause calibration), whereas Table II reports the post-calibration pipeline metrics re-evaluated on the exact stored transcripts."
]

TABLE_2 = [
    ["Benchmark Scenario", "Observed Input Profile", "Measured Output Metrics", "Verified Diagnostic Behavior"],
    ["1. Person who inspires you (60 s)", "148 words, 148 WPM, 11 pauses, clean speech", "Fluency 100, Grammar 97–98, Rel. 75", "Pauses/min & Root TTR prevented 60 s length penalty"],
    ["2. Favorite movie or book", "137 WPM, deliberate grammatical errors", "Grammar 35, 5 errors flagged", "Detected 'was liked', 'who have', 'I talks'"],
    ["3. Role of youth in society", "Fluent unrelated speech (Great Gatsby)", "s_full 0.117, Rel. 0%, Overall <= 18", "Strict off-topic gate blocked fluency gaming"],
    ["4. Mixed drift (Youth + Gatsby)", "1 on-topic opening + movie drift", "Rel. 44% (partial_drift)", "Chunk embeddings identified mid-speech drift"],
]

RESULTS_B = [
    "The empirical checks support affirmative preliminary answers to RQ1–RQ3: pre-warmed INT8 ASR plus Librosa completed in 0.25–2.1 s on laptop CPU; chunk-level <i>all-MiniLM-L6-v2</i> cleanly separated 0% off-topic speech (<i>s<sub>full</sub></i> = 0.117) from on-topic delivery (0.436–0.622); and spaCy + LanguageTool exposed spoken agreement/tense errors missed by simple regex checks.",
    "Several methodological limitations must be noted transparently: (1) evaluation so far covers single-device prototype testing and four structured benchmark scenarios rather than a large-scale multi-speaker user study; (2) lightweight <i>tiny.en</i> ASR occasionally misspells proper nouns (e.g., 'Selena Gomas'); (3) Phase-I scoring uses an interpretable weighted rubric rather than a human-calibrated XGBoost regressor; and (4) LanguageTool public API calls require internet access, falling back to offline spaCy rules when disconnected."
]

CONCLUSION_PARAS = [
    "Play Extempore demonstrates a practical mobile-cloud architecture for spontaneous English speaking practice by uniting hidden-topic gamification, live BBC RSS prompt ingestion, 16 kHz WAV capture, local Whisper ASR, Librosa prosody analysis, hybrid spaCy + LanguageTool grammar checking, and chunk-level semantic off-topic gating. Prototype verification confirmed 0% off-topic gating and sensitive spoken grammar diagnostics.",
    "Future Phase-II work will focus on four concrete deliverables: (1) offline training and PCC/RMSE validation of an XGBoost proficiency regressor on SpeechOcean762 [14] and spontaneous learner corpora; (2) evaluating modernized Hugging Face GECToR forks alongside GOP pronunciation features; (3) implementing JWT user authentication and recurring-mistake trend analytics; and (4) 24/7 Dockerized cloud deployment on Render, Railway, or Hugging Face Spaces backed by PostgreSQL and Groq/Gemini LLM coaching, followed by a multi-participant usability evaluation."
]

REFERENCES = [
    "[1] H. H. AbdelRahman and S. A. Mahmood, “From Lexical to Semantic: A Systematic Review of Off-Topic Detection Evolution in Automated Assessment,” <i>Int. J. Comput. Exp. Sci. Eng.</i>, Jul. 2025, doi: 10.22399/ijcesen.3382.",
    "[2] C. Fan, S. Guo, A. Wumaier, and J.-J. Liu, “A Cross-Attention and Siamese Network Based Model for Off-Topic Detection,” in <i>Proc. IEEE 35th Int. Conf. Tools with Artificial Intelligence (ICTAI)</i>, 2023, doi: 10.1109/ICTAI59109.2023.00118.",
    "[3] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, “Robust Speech Recognition via Large-Scale Weak Supervision,” in <i>Proc. 40th Int. Conf. Machine Learning (ICML)</i>, vol. 202, pp. 28492–28518, 2023.",
    "[4] S. Bannò, R. Ma, M. Qian, K. M. Knill, and M. J. F. Gales, “Towards End-to-End Spoken Grammatical Error Correction,” in <i>Proc. IEEE Int. Conf. Acoustics, Speech and Signal Processing (ICASSP)</i>, 2024, doi: 10.1109/ICASSP48485.2024.10446782.",
    "[5] G. Klein et al., “CTranslate2: Fast inference engine for Transformer models,” GitHub, 2020. [Online]. Available: https://github.com/OpenNMT/CTranslate2",
    "[6] K. Omelianchuk, V. Atrasevych, A. Chernodub, and O. Skurzhanskyi, “GECToR – Grammatical Error Correction: Tag, Not Rewrite,” in <i>Proc. 15th Workshop on Innovative Use of NLP for Building Educational Applications</i>, pp. 163–170, 2020, doi: 10.18653/v1/2020.bea-1.16.",
    "[7] M. Honnibal and I. Montani, “spaCy 2: Natural language understanding with Bloom embeddings, convolutional neural networks and incremental parsing,” Explosion AI, 2017.",
    "[8] LanguageTool, “LanguageTool: Open Source Grammar, Style and Spell Checker,” [Online]. Available: https://languagetool.org/",
    "[9] Y. Wang, J. Shen, and K. Evanini, “Off-Topic Response Detection for Spontaneous Spoken English Assessment,” in <i>Proc. 54th Annu. Meeting Assoc. Comput. Linguist. (ACL)</i>, 2016, doi: 10.18653/v1/P16-1102.",
    "[10] N. Reimers and I. Gurevych, “Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,” in <i>Proc. EMNLP-IJCNLP</i>, pp. 3982–3992, 2019, doi: 10.18653/v1/D19-1410.",
    "[11] S. M. Witt and S. J. Young, “Phone-level pronunciation scoring and assessment for interactive language learning,” <i>Speech Communication</i>, vol. 30, no. 2–3, pp. 95–108, 2000, doi: 10.1016/S0167-6393(99)00044-8.",
    "[12] B. McFee et al., “librosa: Audio and Music Signal Analysis in Python,” in <i>Proc. 14th Python in Science Conf. (SciPy)</i>, pp. 18–24, 2015, doi: 10.25080/majora-7b98e3ed-003.",
    "[13] T. Chen and C. Guestrin, “XGBoost: A Scalable Tree Boosting System,” in <i>Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining</i>, pp. 785–794, 2016, doi: 10.1145/2939672.2939785.",
    "[14] J. Zhang et al., “speechocean762: An Open-Source Non-Native English Speech Corpus for Pronunciation Assessment,” in <i>Proc. Interspeech</i>, pp. 3710–3714, 2021, doi: 10.21437/Interspeech.2021-1259.",
]


def build_ieee_pdf() -> None:
    page_w, page_h = letter
    margin_x = 0.80 * inch
    margin_top = 0.75 * inch
    margin_bot = 0.75 * inch
    content_w = page_w - 2 * margin_x  # 6.9 inches

    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=letter,
        leftMargin=margin_x,
        rightMargin=margin_x,
        topMargin=margin_top,
        bottomMargin=margin_bot,
    )

    s_title = ParagraphStyle("Title", fontName="Times-Bold", fontSize=18, leading=22, alignment=TA_CENTER, spaceAfter=10)
    s_auth = ParagraphStyle("Auth", fontName="Times-Roman", fontSize=9.5, leading=12.0, alignment=TA_CENTER)
    s_abs = ParagraphStyle("Abs", fontName="Times-Roman", fontSize=10.0, leading=13.5, alignment=TA_JUSTIFY, spaceAfter=7)
    s_sec = ParagraphStyle("Sec", fontName="Times-Bold", fontSize=11.5, leading=15.0, alignment=TA_CENTER, spaceBefore=12, spaceAfter=6, keepWithNext=True)
    s_sub = ParagraphStyle("Sub", fontName="Times-BoldItalic", fontSize=10.5, leading=14.0, alignment=TA_LEFT, spaceBefore=8, spaceAfter=4, keepWithNext=True)
    s_body = ParagraphStyle("Body", fontName="Times-Roman", fontSize=10.5, leading=14.2, alignment=TA_JUSTIFY, spaceAfter=5.5, firstLineIndent=14)
    s_bullet = ParagraphStyle("Bullet", fontName="Times-Roman", fontSize=10.2, leading=13.8, alignment=TA_JUSTIFY, leftIndent=16, spaceAfter=4.0)
    s_eq = ParagraphStyle("Eq", fontName="Times-Roman", fontSize=10.5, leading=14.0, alignment=TA_CENTER)
    s_eq_num = ParagraphStyle("EqN", fontName="Times-Roman", fontSize=10.5, leading=14.0, alignment=TA_RIGHT)
    s_cap = ParagraphStyle("Cap", fontName="Times-Italic", fontSize=9.2, leading=12.0, alignment=TA_CENTER, spaceBefore=4, spaceAfter=8)
    s_tbl_title = ParagraphStyle("TblT", fontName="Times-Roman", fontSize=9.5, leading=12.5, alignment=TA_CENTER, spaceBefore=8, spaceAfter=4, keepWithNext=True)
    s_th = ParagraphStyle("TH", fontName="Times-Bold", fontSize=9.0, leading=11.5, alignment=TA_LEFT, textColor=colors.white)
    s_td = ParagraphStyle("TD", fontName="Times-Roman", fontSize=8.8, leading=11.2, alignment=TA_LEFT)
    s_ref = ParagraphStyle("Ref", fontName="Times-Roman", fontSize=9.5, leading=12.5, alignment=TA_JUSTIFY, leftIndent=22, firstLineIndent=-22, spaceAfter=4.5)

    def add_eq_table(eq_list):
        rows = [[Paragraph(eq, s_eq), Paragraph(num, s_eq_num)] for eq, num in eq_list]
        et = Table(rows, colWidths=[content_w - 0.65 * inch, 0.65 * inch])
        et.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        return et

    story = []

    story.append(Paragraph(PAPER_TITLE, s_title))
    auth_tbl = Table(
        [[
            Paragraph("<b>Shambhavi Gupta</b><br/><i>Roll No: GE-232024106</i><br/><i>Dept. of CSE (AI &amp; ML)</i><br/><i>Graphic Era Deemed to be University</i><br/><i>Dehradun, India</i>", s_auth),
            Paragraph("<b>Utkarsh Prakash Singh</b><br/><i>Roll No: GE-232024129</i><br/><i>Dept. of CSE (AI &amp; ML)</i><br/><i>Graphic Era Deemed to be University</i><br/><i>Dehradun, India</i>", s_auth),
            Paragraph("<b>Ms. Swati Devliyal</b><br/><b>(Mentor)</b><br/><i>Project Mentor, Dept. of CSE</i><br/><i>Graphic Era Deemed to be University</i><br/><i>Dehradun, India</i>", s_auth),
        ]],
        colWidths=[content_w / 3.0, content_w / 3.0, content_w / 3.0],
    )
    auth_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    story.append(auth_tbl)
    story.append(Spacer(1, 6))

    story.append(Paragraph(ABSTRACT_TEXT, s_abs))
    story.append(Paragraph(INDEX_TERMS, s_abs))

    story.append(Paragraph("I. INTRODUCTION", s_sec))
    for p in INTRO_PARAS:
        story.append(Paragraph(p, s_bullet if p.startswith("•") else s_body))

    story.append(Paragraph("II. LITERATURE SURVEY / RELATED WORK", s_sec))
    for p in LIT_PARAS:
        story.append(Paragraph(p, s_body))

    t1_title = Paragraph("TABLE I<br/><b>COMPARATIVE SUMMARY OF EXISTING SPEAKING &amp; NLP APPROACHES</b>", s_tbl_title)
    t1 = Table(
        [[Paragraph(c, s_th if ri == 0 else s_td) for c in row] for ri, row in enumerate(TABLE_1)],
        colWidths=[1.45 * inch, 1.45 * inch, 1.45 * inch, 2.55 * inch],
        repeatRows=1,
    )
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#94A3B8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(KeepTogether([t1_title, t1]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("III. PROPOSED METHODOLOGY &amp; SYSTEM ARCHITECTURE", s_sec))
    story.append(Paragraph("A. System Workflow and Data Pipeline", s_sub))
    if PIPE_IMG.exists():
        fig1_img = RLImage(str(PIPE_IMG), width=4.95 * inch, height=3.34 * inch)
        fig1_img.hAlign = "CENTER"
        fig1_cap = Paragraph("Fig. 1. End-to-end client-server workflow and hybrid AI evaluation pipeline.", s_cap)
        story.append(KeepTogether([fig1_img, fig1_cap]))
    for p in METHOD_A:
        story.append(Paragraph(p, s_body))

    story.append(Paragraph("B. Modular Codebase Architecture", s_sub))
    for p in METHOD_B:
        story.append(Paragraph(p, s_body))

    story.append(Paragraph("C. Mathematical Formulation, Calibration, and Off-Topic Gating", s_sub))
    for p in METHOD_C:
        story.append(Paragraph(p, s_body))
    story.append(add_eq_table(EQUATIONS_C))
    for p in METHOD_C_AFTER_EQ12:
        story.append(Paragraph(p, s_body))
    story.append(add_eq_table(EQUATIONS_C34))
    for p in METHOD_C_TAIL:
        story.append(Paragraph(p, s_body))

    story.append(Paragraph("IV. IMPLEMENTATION DETAILS", s_sec))
    for p in IMPL_PARAS:
        story.append(Paragraph(p, s_body))

    story.append(Paragraph("V. RESULTS AND DISCUSSION", s_sec))
    story.append(Paragraph("A. Scenario-Based Prototype Evaluation", s_sub))
    for p in RESULTS_A:
        story.append(Paragraph(p, s_body))

    t2_title = Paragraph("TABLE II<br/><b>PROTOTYPE ASSESSMENT ACROSS BENCHMARK TEST CASES</b>", s_tbl_title)
    t2 = Table(
        [[Paragraph(c, s_th if ri == 0 else s_td) for c in row] for ri, row in enumerate(TABLE_2)],
        colWidths=[1.55 * inch, 1.75 * inch, 1.65 * inch, 1.95 * inch],
        repeatRows=1,
    )
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#94A3B8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(KeepTogether([t2_title, t2]))
    story.append(Spacer(1, 8))

    if RES_IMG.exists() and INSIGHTS_IMG.exists():
        ss_tbl = Table(
            [[
                RLImage(str(RES_IMG), width=1.80 * inch, height=3.88 * inch),
                RLImage(str(INSIGHTS_IMG), width=1.80 * inch, height=3.88 * inch),
            ]],
            colWidths=[2.35 * inch, 2.35 * inch],
        )
        ss_tbl.hAlign = "CENTER"
        ss_tbl.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
        fig2_cap = Paragraph("Fig. 2. Pre-calibration live Android smartphone outputs (8:41 PM): (left) Results &amp; Whisper transcript; (right) Insights bar graph &amp; session history.", s_cap)
        story.append(KeepTogether([ss_tbl, fig2_cap]))

    story.append(Paragraph("B. Critical Discussion and Methodological Limitations", s_sub))
    for p in RESULTS_B:
        story.append(Paragraph(p, s_body))

    story.append(Paragraph("VI. CONCLUSION AND FUTURE SCOPE", s_sec))
    for p in CONCLUSION_PARAS:
        story.append(Paragraph(p, s_body))

    story.append(Paragraph("REFERENCES", s_sec))
    for r in REFERENCES:
        story.append(Paragraph(r, s_ref))

    doc.build(story)


def build_ieee_docx() -> None:
    doc = Document()
    sec0 = doc.sections[0]
    sec0.page_width = Inches(8.5)
    sec0.page_height = Inches(11.0)
    sec0.top_margin = Inches(0.75)
    sec0.bottom_margin = Inches(0.75)
    sec0.left_margin = Inches(0.80)
    sec0.right_margin = Inches(0.80)

    cols = sec0._sectPr.xpath("./w:cols")
    if cols:
        cols[0].set(qn("w:num"), "1")

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(10.5)

    def remove_table_borders(tbl):
        tblPr = tbl._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for bname in ["top", "left", "bottom", "right", "insideH", "insideV"]:
            b = OxmlElement(f"w:{bname}")
            b.set(qn("w:val"), "none")
            borders.append(b)
        tblPr.append(borders)

    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp.paragraph_format.space_after = Pt(10)
    tr = tp.add_run(PAPER_TITLE)
    tr.bold = True
    tr.font.size = Pt(18)

    at = doc.add_table(rows=1, cols=3)
    at.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(at)
    authors = [
        "Shambhavi Gupta\nRoll No: GE-232024106\nDept. of CSE (AI & ML)\nGraphic Era Deemed to be University\nDehradun, India",
        "Utkarsh Prakash Singh\nRoll No: GE-232024129\nDept. of CSE (AI & ML)\nGraphic Era Deemed to be University\nDehradun, India",
        "Ms. Swati Devliyal (Mentor)\nProject Mentor, Dept. of CSE\nGraphic Era Deemed to be University\nDehradun, India",
    ]
    for i, text in enumerate(authors):
        at.rows[0].cells[i].width = Inches(2.3)
        p = at.rows[0].cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.size = Pt(9.5)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    def clean_tags(s: str) -> str:
        return (
            s.replace("<b>", "").replace("</b>", "")
            .replace("<i>", "").replace("</i>", "")
            .replace("<sub>", "").replace("</sub>", "")
            .replace("&amp;", "&").replace("&radic;", "sqrt")
            .replace("&le;", "<=").replace("&lt;", "<")
            .replace("&nbsp;", " ").replace("<br/>", " ")
        )

    def add_sec_hdr(text: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(11.5)

    def add_sub_hdr(text: str):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.italic = True
        r.bold = True
        r.font.size = Pt(10.5)

    def add_body(text: str, indent: bool = True, size: float = 10.5):
        p = doc.add_paragraph(clean_tags(text))
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        if indent and not text.startswith("•"):
            p.paragraph_format.first_line_indent = Inches(0.2)
        elif text.startswith("•"):
            p.paragraph_format.left_indent = Inches(0.25)
        for run in p.runs:
            run.font.size = Pt(size)

    def add_eq_table_docx(eq_list):
        et = doc.add_table(rows=len(eq_list), cols=2)
        et.alignment = WD_TABLE_ALIGNMENT.CENTER
        remove_table_borders(et)
        for idx, (eq, num) in enumerate(eq_list):
            c0, c1 = et.rows[idx].cells[0], et.rows[idx].cells[1]
            c0.width = Inches(6.2)
            c1.width = Inches(0.7)
            p0 = c0.paragraphs[0]
            p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r0 = p0.add_run(clean_tags(eq))
            r0.font.size = Pt(10.5)
            p1 = c1.paragraphs[0]
            p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r1 = p1.add_run(num)
            r1.font.size = Pt(10.5)

    def style_data_table(dt, rows_data, widths):
        dt.style = "Table Grid"
        dt.alignment = WD_TABLE_ALIGNMENT.CENTER
        for ri, row in enumerate(rows_data):
            for ci, val in enumerate(row):
                cell = dt.rows[ri].cells[ci]
                cell.width = Inches(widths[ci])
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.font.size = Pt(9.0)
                if ri == 0:
                    r.bold = True
                    r.font.color.rgb = RGBColor(255, 255, 255)
                    shd = OxmlElement("w:shd")
                    shd.set(qn("w:fill"), "1E3A5F")
                    cell._tc.get_or_add_tcPr().append(shd)

    add_body(ABSTRACT_TEXT, indent=False, size=10.0)
    add_body(INDEX_TERMS, indent=False, size=10.0)

    add_sec_hdr("I. INTRODUCTION")
    for p in INTRO_PARAS:
        add_body(p)

    add_sec_hdr("II. LITERATURE SURVEY / RELATED WORK")
    for p in LIT_PARAS:
        add_body(p)

    t1p = doc.add_paragraph("TABLE I: COMPARATIVE SUMMARY OF EXISTING SPEAKING & NLP APPROACHES")
    t1p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t1p.paragraph_format.space_before = Pt(8)
    t1p.paragraph_format.space_after = Pt(4)
    t1p.paragraph_format.keep_with_next = True
    t1p.runs[0].bold = True
    t1p.runs[0].font.size = Pt(9.5)
    dt1 = doc.add_table(rows=len(TABLE_1), cols=4)
    style_data_table(dt1, TABLE_1, [1.45, 1.45, 1.45, 2.55])

    add_sec_hdr("III. PROPOSED METHODOLOGY & SYSTEM ARCHITECTURE")
    add_sub_hdr("A. System Workflow and Data Pipeline")
    if PIPE_IMG.exists():
        ip = doc.add_paragraph()
        ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
        ip.add_run().add_picture(str(PIPE_IMG), width=Inches(5.0))
        cp = doc.add_paragraph("Fig. 1. End-to-end client-server workflow and hybrid AI evaluation pipeline.")
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.runs[0].italic = True
        cp.runs[0].font.size = Pt(9.0)
    for p in METHOD_A:
        add_body(p)

    add_sub_hdr("B. Modular Codebase Architecture")
    for p in METHOD_B:
        add_body(p)

    add_sub_hdr("C. Mathematical Formulation, Calibration, and Off-Topic Gating")
    for p in METHOD_C:
        add_body(p)
    add_eq_table_docx(EQUATIONS_C)
    for p in METHOD_C_AFTER_EQ12:
        add_body(p)
    add_eq_table_docx(EQUATIONS_C34)
    for p in METHOD_C_TAIL:
        add_body(p)

    add_sec_hdr("IV. IMPLEMENTATION DETAILS")
    for p in IMPL_PARAS:
        add_body(p)

    add_sec_hdr("V. RESULTS AND DISCUSSION")
    add_sub_hdr("A. Scenario-Based Prototype Evaluation")
    for p in RESULTS_A:
        add_body(p)

    t2p = doc.add_paragraph("TABLE II: PROTOTYPE ASSESSMENT ACROSS BENCHMARK TEST CASES")
    t2p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t2p.paragraph_format.space_before = Pt(8)
    t2p.paragraph_format.space_after = Pt(4)
    t2p.paragraph_format.keep_with_next = True
    t2p.runs[0].bold = True
    t2p.runs[0].font.size = Pt(9.5)
    dt2 = doc.add_table(rows=len(TABLE_2), cols=4)
    style_data_table(dt2, TABLE_2, [1.55, 1.75, 1.65, 1.95])

    if RES_IMG.exists() and INSIGHTS_IMG.exists():
        sp2 = doc.add_paragraph()
        sp2.paragraph_format.space_before = Pt(6)
        it = doc.add_table(rows=1, cols=2)
        it.alignment = WD_TABLE_ALIGNMENT.CENTER
        remove_table_borders(it)
        for ci, imgp in enumerate([RES_IMG, INSIGHTS_IMG]):
            it.rows[0].cells[ci].width = Inches(2.4)
            p = it.rows[0].cells[ci].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(str(imgp), width=Inches(1.8))
        cp2 = doc.add_paragraph("Fig. 2. Pre-calibration live Android smartphone outputs (8:41 PM): (left) Results & Whisper transcript; (right) Insights bar graph & session history.")
        cp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp2.runs[0].italic = True
        cp2.runs[0].font.size = Pt(9.0)

    add_sub_hdr("B. Critical Discussion and Methodological Limitations")
    for p in RESULTS_B:
        add_body(p)

    add_sec_hdr("VI. CONCLUSION AND FUTURE SCOPE")
    for p in CONCLUSION_PARAS:
        add_body(p)

    add_sec_hdr("REFERENCES")
    for r in REFERENCES:
        p = doc.add_paragraph(clean_tags(r))
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_after = Pt(4)
        for run in p.runs:
            run.font.size = Pt(9.5)

    doc.save(DOCX_OUT)


if __name__ == "__main__":
    build_compact_pipeline_diagram()
    build_ieee_pdf()
    build_ieee_docx()
    print("Generated 1-Column PDF:", PDF_OUT)
    print("Generated 1-Column DOCX:", DOCX_OUT)

"""Structured JSON coaching feedback via Groq, Gemini, or LanguageTool + spaCy + FastEmbed."""

import json
import re
from typing import Any, Dict, List
import httpx

from app.core.config import settings
from app.services.grammar_service import check_grammar
from app.services.nlp_service import compute_topic_relevance

SYSTEM_PROMPT = """You are an encouraging English speaking coach evaluating a student's spontaneous extempore transcript.
Return ONLY valid JSON (no markdown fences) with this exact schema:
{
  "grammar_score": <int 0-100>,
  "clarity_score": <int 0-100>,
  "vocabulary_score": <int 0-100>,
  "relevance_score": <int 0-100>,
  "grammar_issues": [
    {"original": "<phrase from transcript>", "corrected": "<natural fix>", "explanation": "<brief rule>"}
  ],
  "vocabulary_suggestions": [
    {"used_phrase": "<simple word/phrase used>", "better_alternatives": ["<alt1>", "<alt2>"], "example_sentence": "<short natural example>"}
  ],
  "key_suggestion": "<1 concise, actionable tip based on their actual speech>"
}
Limit grammar_issues to at most 4 and vocabulary_suggestions to at most 3."""


async def generate_coaching_feedback(
    topic_title: str,
    transcript: str,
    wpm: int,
    pause_count: int,
    category: str = "",
) -> Dict[str, Any]:
    """Evaluate transcript quality and return structured feedback JSON."""
    clean_text = transcript.strip()
    if not clean_text or clean_text == "No clear speech detected.":
        return _empty_speech_feedback()

    user_prompt = (
        f"Topic: {topic_title} ({category})\n"
        f"Speaking pace: {wpm} WPM, Pauses: {pause_count}\n"
        f"Transcript: \"{clean_text}\""
    )

    provider = settings.llm_provider.lower().strip()
    try:
        if provider == "groq" and settings.groq_api_key.strip():
            return await _call_groq_llm(user_prompt)
        if provider == "gemini" and settings.gemini_api_key.strip():
            return await _call_gemini_llm(user_prompt)
        if settings.groq_api_key.strip():
            return await _call_groq_llm(user_prompt)
        if settings.gemini_api_key.strip():
            return await _call_gemini_llm(user_prompt)
    except Exception:
        pass

    return await _local_nlp_feedback(topic_title, category, clean_text, wpm, pause_count)


async def _call_groq_llm(user_prompt: str) -> Dict[str, Any]:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {settings.groq_api_key.strip()}"}
    body = {
        "model": "llama-3.3-70b-versatile",
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    }
    async with httpx.AsyncClient(timeout=45.0) as client:
        resp = await client.post(url, headers=headers, json=body)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        return _parse_json_payload(content)


async def _call_gemini_llm(user_prompt: str) -> Dict[str, Any]:
    key = settings.gemini_api_key.strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
    body = {
        "contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{user_prompt}"}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3},
    }
    async with httpx.AsyncClient(timeout=45.0) as client:
        resp = await client.post(url, json=body)
        resp.raise_for_status()
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        return _parse_json_payload(text)


def _parse_json_payload(raw: str) -> Dict[str, Any]:
    cleaned = re.sub(r"^```json\s*|\s*```$", "", raw.strip())
    data = json.loads(cleaned)
    return {
        "grammar_score": int(max(0, min(100, data.get("grammar_score", 75)))),
        "clarity_score": int(max(0, min(100, data.get("clarity_score", 78)))),
        "vocabulary_score": int(max(0, min(100, data.get("vocabulary_score", 74)))),
        "relevance_score": int(max(0, min(100, data.get("relevance_score", 80)))),
        "grammar_issues": data.get("grammar_issues", [])[:4],
        "vocabulary_suggestions": data.get("vocabulary_suggestions", [])[:3],
        "key_suggestion": str(data.get("key_suggestion", "Keep structuring ideas with a clear opening and takeaway.")),
    }


async def _local_nlp_feedback(
    topic_title: str,
    category: str,
    text: str,
    wpm: int,
    pause_count: int,
) -> Dict[str, Any]:
    """Real semantic relevance (all-MiniLM-L6-v2) + LanguageTool + spaCy grammar check."""
    words = re.findall(r"[A-Za-z']+", text.lower())
    word_count = len(words)
    fillers = [w for w in words if w in {"um", "uh", "like", "basically", "actually", "literally", "so"}]

    # 1. Semantic Topic Relevance via all-MiniLM-L6-v2 embeddings (0 / partial / on-topic)
    relevance, sim, rel_status = compute_topic_relevance(topic_title, category, text)

    # 2. Grammar check via LanguageTool API + spaCy dependency rules
    grammar_result = await check_grammar(text)
    grammar_score = grammar_result["grammar_score"]
    grammar_issues = grammar_result["issues"]
    if not grammar_issues:
        grammar_issues = [{
            "original": "No major grammar errors detected",
            "corrected": "Clean sentence structure!",
            "explanation": f"Spoke {word_count} words cleanly at {wpm} WPM.",
        }]

    # 3. Root TTR vocabulary richness + Clarity
    root_ttr = len(set(words)) / (max(word_count, 1) ** 0.5)
    vocab = max(55, min(100, int(44 + root_ttr * 6.8)))
    clarity = max(55, min(100, 96 - min(22, len(fillers) * 4) - (6 if wpm > 175 or wpm < 80 else 0) + (4 if word_count >= 50 and not fillers else 0)))

    vocab_bank = [
        ("good", ["impactful", "effective", "compelling"], "Clear storytelling is an effective way to hold attention."),
        ("bad", ["counterproductive", "detrimental", "limiting"], "Skipping structure can be counterproductive under time pressure."),
        ("important", ["essential", "pivotal", "vital"], "Confidence is pivotal when speaking on unfamiliar topics."),
        ("very", ["remarkably", "exceptionally", "deeply"], "That experience was remarkably transformative."),
        ("things", ["factors", "elements", "priorities"], "Three key factors shaped my perspective on this issue."),
        ("big", ["substantial", "significant", "major"], "Daily practice creates a significant boost in fluency."),
        ("think", ["believe", "maintain", "would argue"], "I would argue that spontaneous practice builds real confidence."),
        ("help", ["empower", "enable", "support"], "Mentors empower students to tackle harder challenges."),
        ("like", ["such as", "for instance", "admire"], "For instance, community mentoring shapes confident leaders."),
    ]
    vocab_suggestions: List[Dict[str, Any]] = []
    word_set = set(words)
    for target_word, alts, ex in vocab_bank:
        if target_word in word_set and len(vocab_suggestions) < 3:
            vocab_suggestions.append({
                "used_phrase": target_word,
                "better_alternatives": alts,
                "example_sentence": ex,
            })
    if not vocab_suggestions:
        vocab_suggestions.append({
            "used_phrase": "in my opinion",
            "better_alternatives": ["from my perspective", "I firmly believe"],
            "example_sentence": "From my perspective, staying calm matters more than speaking fast.",
        })

    if rel_status == "off_topic" or relevance == 0:
        tip = f"Completely off-topic (Relevance 0%): your speech did not address '{topic_title}'. Stick to the prompt to score higher."
    elif rel_status == "partial_drift":
        tip = f"Partial relevance ({relevance}%): you touched on '{topic_title}' briefly but drifted away. Keep every example tied to the topic."
    elif len(grammar_result["issues"]) >= 3:
        tip = f"Good energy at {wpm} WPM! Review the {len(grammar_result['issues'])} grammar fixes below—especially subject-verb agreement and tense consistency."
    elif word_count < 15:
        tip = f"Spoke {word_count} words ({wpm} WPM). Try expanding with a quick 'Why + Example' structure."
    elif len(fillers) >= 3:
        tip = f"Spoke {word_count} words at {wpm} WPM. Replace fillers like '{fillers[0]}' with a brief silent pause."
    else:
        tip = f"Strong delivery: {word_count} words at {wpm} WPM with {pause_count} pauses (Topic match {relevance}%)."

    return {
        "grammar_score": grammar_score,
        "clarity_score": clarity,
        "vocabulary_score": vocab,
        "relevance_score": relevance,
        "grammar_issues": grammar_issues,
        "vocabulary_suggestions": vocab_suggestions,
        "key_suggestion": tip,
    }


def _empty_speech_feedback() -> Dict[str, Any]:
    return {
        "grammar_score": 0,
        "clarity_score": 0,
        "vocabulary_score": 0,
        "relevance_score": 0,
        "grammar_issues": [],
        "vocabulary_suggestions": [],
        "key_suggestion": "No clear words were detected. Try speaking closer to the phone mic.",
    }

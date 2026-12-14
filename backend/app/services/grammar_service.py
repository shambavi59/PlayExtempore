"""Hybrid grammar checker combining LanguageTool API and spaCy dependency/POS rules."""

import re
from typing import Any, Dict, List
import httpx

from app.services.nlp_service import get_spacy_nlp

# Ignore punctuation/US-UK spelling rules that create noise on raw speech transcripts
IGNORED_LT_RULES = {
    "MORFOLOGIK_RULE_EN_US",
    "COMMA_COMPOUND_SENTENCE",
    "UPPERCASE_SENTENCE_START",
    "WHITESPACE_RULE",
    "EN_QUOTES",
    "PUNCTUATION_PARAGRAPH_END",
}


async def check_grammar(transcript: str) -> Dict[str, Any]:
    """Run LanguageTool + spaCy dependency grammar rules and return (grammar_score, issues)."""
    clean = transcript.strip()
    if not clean:
        return {"grammar_score": 0, "issues": []}

    issues: List[Dict[str, str]] = []
    seen_originals = set()

    def add_issue(original: str, corrected: str, explanation: str) -> None:
        key = original.strip().lower()
        if key and key not in seen_originals:
            seen_originals.add(key)
            issues.append({
                "original": original.strip(),
                "corrected": corrected.strip(),
                "explanation": explanation.strip(),
            })

    # 1. spaCy dependency & spoken-English grammar rules (fast, offline)
    for item in _check_spacy_rules(clean):
        add_issue(item["original"], item["corrected"], item["explanation"])

    # 2. LanguageTool REST check (catches additional verb/agreement/article errors)
    for item in await _check_languagetool(clean):
        add_issue(item["original"], item["corrected"], item["explanation"])

    word_count = len(re.findall(r"[A-Za-z']+", clean))
    # Score based on error density per 100 words so a 140-word speech with 7 errors drops meaningfully
    errors_per_100 = (len(issues) / max(word_count, 15)) * 100.0
    if len(issues) == 0:
        grammar_score = 98 if word_count >= 40 else 93
    else:
        grammar_score = int(max(35, min(95, round(96 - errors_per_100 * 6.0 - len(issues) * 2.5))))

    return {
        "grammar_score": grammar_score,
        "issues": issues[:5],
    }


async def _check_languagetool(text: str) -> List[Dict[str, str]]:
    found: List[Dict[str, str]] = []
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(
                "https://api.languagetool.org/v2/check",
                data={"text": text, "language": "en-US"},
            )
            if resp.status_code != 200:
                return found
            for match in resp.json().get("matches", []):
                rule_id = match.get("rule", {}).get("id", "")
                if rule_id in IGNORED_LT_RULES:
                    continue
                replacements = match.get("replacements", [])
                if not replacements:
                    continue
                offset = match.get("offset", 0)
                length = match.get("length", 0)
                orig = text[offset:offset + length]
                # Include surrounding context word for clarity
                ctx_start = max(0, text.rfind(" ", 0, max(0, offset - 1)) + 1)
                ctx_end = text.find(" ", offset + length)
                ctx_end = len(text) if ctx_end == -1 else ctx_end
                snippet = text[ctx_start:ctx_end].strip()
                corr_snippet = snippet.replace(orig, replacements[0]["value"], 1) if orig in snippet else replacements[0]["value"]
                found.append({
                    "original": snippet or orig,
                    "corrected": corr_snippet,
                    "explanation": match.get("message", "Grammar correction suggested."),
                })
    except Exception:
        pass
    return found


def _check_spacy_rules(text: str) -> List[Dict[str, str]]:
    nlp = get_spacy_nlp()
    doc = nlp(text)
    issues: List[Dict[str, str]] = []

    singular_pronouns = {"he", "she", "it", "this", "that"}
    plural_pronouns = {"they", "we", "these", "those"}

    for token in doc:
        # Rule A: Subject-verb agreement (including relative 'who/which/that')
        if token.dep_ in {"nsubj", "nsubjpass"} and token.head.pos_ in {"VERB", "AUX"}:
            subj = token
            # Resolve relative clause pronoun ("Gatsby who have", "movie which were")
            if subj.lower_ in {"who", "which", "that"} and subj.head.dep_ == "relcl":
                subj = subj.head.head

            verb = token.head
            v_low = verb.lower_

            is_singular_subj = (
                subj.tag_ in {"NN", "NNP"}
                or subj.lower_ in singular_pronouns
            )
            is_plural_subj = (
                subj.tag_ in {"NNS", "NNPS"}
                or subj.lower_ in plural_pronouns
            )

            # Singular subject + plural verb ('movie were', 'who have', 'he do')
            if is_singular_subj and v_low in {"were", "are", "have", "do"}:
                fix_map = {"were": "was", "are": "is", "have": "has", "do": "does / did"}
                issues.append({
                    "original": f"{token.text} {verb.text}",
                    "corrected": f"{token.text} {fix_map[v_low]}",
                    "explanation": f"Singular subject '{subj.text}' requires '{fix_map[v_low]}' instead of '{verb.text}'.",
                })
            # Singular 3rd-person subject + base plural verb ('person who believe' -> 'believes', skip 'will/can/would/should')
            elif is_singular_subj and verb.tag_ == "VBP" and verb.pos_ == "VERB" and subj.lower_ != "you":
                has_modal = any(c.dep_ == "aux" for c in verb.children)
                if not has_modal and verb.lemma_ not in {"be", "have", "do"}:
                    issues.append({
                        "original": f"{token.text} {verb.text}",
                        "corrected": f"{token.text} {verb.lemma_}s",
                        "explanation": f"Singular subject '{subj.text}' takes a third-person singular verb.",
                    })

            # Plural subject + singular verb ('characters was', 'people believes')
            if is_plural_subj and v_low in {"was", "is", "has", "does"}:
                fix_map = {"was": "were", "is": "are", "has": "have", "does": "do"}
                issues.append({
                    "original": f"{token.text} {verb.text}",
                    "corrected": f"{token.text} {fix_map[v_low]}",
                    "explanation": f"Plural subject '{subj.text}' requires '{fix_map[v_low]}' instead of '{verb.text}'.",
                })
            elif is_plural_subj and verb.tag_ == "VBZ" and verb.pos_ == "VERB":
                issues.append({
                    "original": f"{token.text} {verb.text}",
                    "corrected": f"{token.text} {verb.lemma_}",
                    "explanation": f"Plural subject '{subj.text}' uses base verb '{verb.lemma_}'.",
                })

            # First-person 'I' + 3rd-person singular verb ('I talks', 'I really likes')
            if subj.lower_ == "i" and verb.tag_ == "VBZ" and v_low not in {"is", "was"}:
                issues.append({
                    "original": f"{subj.text} ... {verb.text}",
                    "corrected": f"I {verb.lemma_}",
                    "explanation": "First-person 'I' does not take '-s' on the verb.",
                })

        # Rule B: Active-passive confusion ('was really liked watching' -> 'really liked watching')
        if token.lower_ in {"was", "were", "is", "am", "are"} and token.dep_ in {"aux", "auxpass"}:
            head = token.head
            if head.lemma_ in {"like", "love", "hate", "want", "enjoy", "prefer"} and head.tag_ == "VBN":
                has_obj = any(c.dep_ in {"dobj", "xcomp", "ccomp"} for c in head.children)
                if has_obj:
                    issues.append({
                        "original": f"{token.text} {head.text}",
                        "corrected": f"{head.text}",
                        "explanation": f"Remove '{token.text}' when using active past verb '{head.text}'.",
                    })

            # Rule C: Stative verbs in continuous ('was loving', 'was having')
            if head.lemma_ in {"love", "know", "believe", "understand", "own"} and head.tag_ == "VBG":
                issues.append({
                    "original": f"{token.text} {head.text}",
                    "corrected": f"{head.lemma_}d" if head.lemma_.endswith("e") else f"{head.lemma_}ed",
                    "explanation": f"Stative verb '{head.lemma_}' is normally used in simple form rather than '{token.text} {head.text}'.",
                })

    # Rule D: Spoken phrasing patterns missed by taggers
    regex_rules = [
        (r"\bvery\s+much\s+(interesting|exciting|good|nice|happy|sad|beautiful|amazing)\b", "very much \\1", "very \\1", "Use 'very' (not 'very much') directly before an adjective."),
        (r"\btoo\s+much\s+(attached|happy|sad|tired|excited|confused)\b", "too much \\1", "too \\1", "Use 'too' instead of 'too much' before an adjective."),
        (r"\bit\s+is\s+(beautiful|amazing|good|great|nice)\s+([a-z]+s)\b", "it is \\1 \\2", "its \\1 \\2", "Use possessive 'its' instead of 'it is' before a noun phrase."),
        (r"\bmore\s+better\b", "more better", "much better", "'Better' is already comparative; avoid 'more better'."),
        (r"\bi\s+is\b", "I is", "I am", "Use 'am' with 'I'."),
        (r"\b([a-z]+)\s+\1\b", "\\1 \\1", "\\1", "Avoid accidental word repetition."),
    ]
    for pattern, orig_tmpl, corr_tmpl, exp in regex_rules:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            issues.append({
                "original": m.group(0),
                "corrected": m.expand(corr_tmpl),
                "explanation": exp,
            })

    return issues

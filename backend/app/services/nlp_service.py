"""Linguistic features (spaCy) and semantic topic relevance (all-MiniLM-L6-v2 via FastEmbed)."""

from functools import lru_cache
import re
from typing import List, Tuple
import numpy as np


@lru_cache(maxsize=1)
def get_embedding_model():
    from fastembed import TextEmbedding

    return TextEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")


@lru_cache(maxsize=1)
def get_spacy_nlp():
    import spacy

    return spacy.load("en_core_web_sm")


def _split_speech_chunks(text: str) -> List[str]:
    """Split spoken transcript into sentences / ~18-word chunks to detect mid-speech topic drift."""
    raw_sents = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    chunks: List[str] = []
    for sent in raw_sents:
        words = sent.split()
        if len(words) <= 22:
            if len(words) >= 3:
                chunks.append(sent)
        else:
            for i in range(0, len(words), 18):
                piece = " ".join(words[i:i + 18])
                if len(piece.split()) >= 3:
                    chunks.append(piece)
    return chunks or [text]


def compute_topic_relevance(topic_title: str, category: str, transcript: str) -> Tuple[int, float, str]:
    """
    Return (relevance_score_0_to_100, raw_similarity, status_tag) where status_tag is
    'off_topic' (0), 'partial_drift' (15-58), or 'on_topic' (60-100).
    """
    clean = transcript.strip()
    if not clean:
        return 0, 0.0, "off_topic"

    prompt = f"{topic_title} ({category})" if category else topic_title
    chunks = _split_speech_chunks(clean)

    model = get_embedding_model()
    embs = list(model.embed([prompt, clean, *chunks]))
    prompt_emb = embs[0]
    full_sim = float(np.dot(prompt_emb, embs[1]))
    chunk_sims = [float(np.dot(prompt_emb, e)) for e in embs[2:]]

    max_chunk_sim = max(chunk_sims) if chunk_sims else full_sim
    on_topic_chunks = sum(1 for s in chunk_sims if s >= 0.30)
    on_topic_ratio = on_topic_chunks / max(len(chunk_sims), 1)

    # 1. Completely off-topic: neither overall speech nor any sentence touches the topic
    if full_sim <= 0.24 and max_chunk_sim <= 0.30:
        return 0, round(full_sim, 3), "off_topic"

    # 2. Partial / drifted relevance: touched topic briefly then wandered away
    if full_sim < 0.35 or on_topic_ratio < 0.45:
        partial_score = int(round(18 + on_topic_ratio * 35 + max(0.0, full_sim - 0.15) * 35))
        return max(12, min(58, partial_score)), round(full_sim, 3), "partial_drift"

    # 3. Consistently on-topic
    score = int(min(100, round(62 + ((full_sim - 0.35) / 0.25) * 38)))
    return score, round(full_sim, 3), "on_topic"

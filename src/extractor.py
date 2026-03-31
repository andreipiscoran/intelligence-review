import logging
import os
import re

import requests

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL = "llama3.2:1b"

PROMPT = """\
You are a hotel review analyst. Extract highlights and pain points from the review below.

Rules:
- HIGHLIGHT lines: ONLY genuinely positive aspects — things praised, enjoyed, or satisfying.
- PAIN lines: ONLY genuinely negative aspects — things complained about, disliked, or frustrating.
- Never put a negative in HIGHLIGHT or a positive in PAIN.
- Extract complete, self-contained phrases, not single words.
  Good: "Breakfast buffet had excellent variety" | Bad: "breakfast"
- Output one item per line. No extra text, no numbering, no explanation.

Output format (use exactly these prefixes):
HIGHLIGHT: <positive phrase>
PAIN: <negative phrase>

Review: {review}"""

CHUNK_SIZE = 500

logger = logging.getLogger(__name__)


def _chunk_by_sentences(text: str) -> list[str]:
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    chunks, current = [], ""
    for sentence in sentences:
        if len(current) + len(sentence) + 1 > CHUNK_SIZE and current:
            chunks.append(current.strip())
            current = sentence
        else:
            current = current + " " + sentence if current else sentence
    if current:
        chunks.append(current.strip())
    return chunks or [text]


def _parse_response(text: str) -> dict:
    highlights, pain_points = [], []
    for line in text.splitlines():
        line = line.strip()
        if line.upper().startswith("HIGHLIGHT:"):
            item = line[len("HIGHLIGHT:"):].strip()
            if item:
                highlights.append(item)
        elif line.upper().startswith("PAIN:"):
            item = line[len("PAIN:"):].strip()
            if item:
                pain_points.append(item)
    return {"highlights": highlights, "pain_points": pain_points}


def _extract_chunk(chunk: str) -> dict:
    try:
        resp = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={"model": MODEL, "prompt": PROMPT.format(review=chunk), "stream": False},
            timeout=120,
        )
        resp.raise_for_status()
        return _parse_response(resp.json().get("response", ""))
    except requests.RequestException as exc:
        logger.warning("Extraction failed: %s", exc)
        return {"highlights": [], "pain_points": []}


def extract_from_review(review: str) -> dict:
    chunks = _chunk_by_sentences(review)
    highlights, pain_points = [], []
    for chunk in chunks:
        result = _extract_chunk(chunk)
        highlights.extend(result["highlights"])
        pain_points.extend(result["pain_points"])
    return {"highlights": highlights, "pain_points": pain_points}

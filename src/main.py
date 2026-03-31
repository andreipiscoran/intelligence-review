import logging
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .deduplicator import deduplicate
from .embeddings import get_embeddings
from .extractor import extract_from_review

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Review Intelligence System",
    description="Processes hotel reviews into deduplicated highlights and pain points.",
    version="1.0.0",
)

REVIEWS_FILE = Path(os.getenv("REVIEWS_FILE", "/app/data/reviews.txt"))


class InsightItem(BaseModel):
    item: str
    count: int


class ProcessResponse(BaseModel):
    highlights: list[InsightItem]
    pain_points: list[InsightItem]


@app.post("/process_file", response_model=ProcessResponse)
def process_file() -> ProcessResponse:
    if not REVIEWS_FILE.exists():
        raise HTTPException(status_code=404, detail=f"Reviews file not found: {REVIEWS_FILE}")

    # read the reviews file and strip the lines
    reviews = [ln.strip() for ln in REVIEWS_FILE.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not reviews:
        raise HTTPException(status_code=400, detail="Reviews file is empty.")

    logger.info("Processing %d reviews...", len(reviews))

    # extract the highlights and pain points from the reviews
    highlights: list[str] = []
    pain_points: list[str] = []
    for i, review in enumerate(reviews, 1):
        logger.info("Extracting %d/%d", i, len(reviews))
        extracted = extract_from_review(review)
        highlights.extend(extracted["highlights"])
        pain_points.extend(extracted["pain_points"])

    # deduplicate the highlights and pain points
    deduped_h = deduplicate(highlights, get_embeddings(highlights))
    deduped_p = deduplicate(pain_points, get_embeddings(pain_points))

    logger.info("Done: %d highlights, %d pain points.", len(deduped_h), len(deduped_p))
    return ProcessResponse(highlights=deduped_h, pain_points=deduped_p)

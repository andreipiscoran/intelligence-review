# Review Intelligence System

Processes hotel reviews into structured, deduplicated insights using a local LLM and semantic embeddings — fully offline, no external APIs.

## How it works

| Step | What happens |
|------|-------------|
| **Extract** | Each review is sent to `llama3.2:1b` via Ollama, which returns highlights and pain points as JSON |
| **Embed** | Every extracted phrase is encoded with `all-MiniLM-L6-v2` (sentence-transformers) |
| **Deduplicate** | Phrases with cosine similarity > 0.8 are grouped via Union-Find; one representative is kept per group with a merged count |

## Quickstart

**Prerequisites:** Docker and Docker Compose.

**1. Add reviews** — edit `data/reviews.txt`, one review per line:

```
The room was clean and the breakfast was excellent, but check-in took too long.
Amazing location near the beach. Staff were friendly, although the waiting time at check-in was frustrating.
Great breakfast and very clean rooms. The reception process was slow.
```

**2. Start services:**

```bash
docker compose up --build
```

> First run pulls `llama3.2:1b` (~800 MB). Subsequent starts are instant.

**3. Run:**

```bash
curl -X POST http://localhost:8000/process_file
```

**Response:**

```json
{
  "highlights": [
    { "item": "Room was clean", "count": 2 },
    { "item": "Breakfast was excellent", "count": 2 },
    { "item": "Amazing location near the beach", "count": 1 },
    { "item": "Staff were friendly", "count": 1 }
  ],
  "pain_points": [
    { "item": "Check-in took too long", "count": 3 }
  ]
}
```

**4. Stop:**

```bash
docker compose down        # keep models
docker compose down -v     # also remove downloaded models
```

## Project structure

```
.
├── src/
│   ├── main.py           # FastAPI app — POST /process_file
│   ├── extractor.py      # LLM extraction via Ollama
│   ├── embeddings.py     # Sentence embeddings (all-MiniLM-L6-v2)
│   └── deduplicator.py   # Cosine deduplication (Union-Find)
├── data/
│   └── reviews.txt       # Input — one review per line
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh         # Waits for Ollama, pulls model, starts server
└── requirements.txt
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server URL |
| `REVIEWS_FILE` | `/app/data/reviews.txt` | Path to input file |

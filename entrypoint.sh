#!/bin/bash
# entrypoint.sh — Waits for Ollama to be ready, pulls the LLM model if needed,
# then starts the FastAPI server.

set -e

OLLAMA_HOST="${OLLAMA_HOST:-http://localhost:11434}"
MODEL="llama3.2:1b"

echo "Waiting for Ollama at ${OLLAMA_HOST}..."
until curl -sf "${OLLAMA_HOST}/api/tags" > /dev/null; do
    sleep 2
done
echo "Ollama is ready."

# Pull the model only if it is not already present
if curl -sf "${OLLAMA_HOST}/api/tags" | grep -q "${MODEL}"; then
    echo "Model ${MODEL} already available."
else
    echo "Pulling model ${MODEL} (this may take a few minutes)..."
    curl -sf -X POST "${OLLAMA_HOST}/api/pull" \
        -H "Content-Type: application/json" \
        -d "{\"name\": \"${MODEL}\"}" \
        --no-buffer | while IFS= read -r line; do
            # Print progress status lines from the streaming response
            echo "$line" | python3 -c "
import sys, json
try:
    d = json.loads(sys.stdin.read())
    if 'status' in d:
        print(d['status'])
except:
    pass
" 2>/dev/null || true
        done
    echo "Model pull complete."
fi

echo "Starting Review Intelligence API..."
exec uvicorn src.main:app --host 0.0.0.0 --port 8000

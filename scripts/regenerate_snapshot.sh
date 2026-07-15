#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LIMIT_PER_SOURCE="${1:-10}"

cd "$ROOT_DIR"
echo "Regenerando snapshot live con Scrapy y el orden Groq -> Ollama -> heuristica..."
uv run python -m src.powerbi.export --live --limit "$LIMIT_PER_SOURCE"
echo "Snapshot listo en: $ROOT_DIR/data/powerbi/panama_news_powerbi.xlsx"

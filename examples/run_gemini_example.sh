#!/usr/bin/env bash
# Usage: ./run_gemini_example.sh "<URL>"
set -e
URL="$1"
if [ -z "$URL" ]; then
  echo "Please provide a URL"
  exit 1
fi
python -m translator.gemini_agent --url "$URL" --out output

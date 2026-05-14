#!/bin/bash
python chapters/price_developments/build_source_manifest.py        \
  --output chapters/price_developments/config/source_manifest.json

if [ -z "$1" ]; then
  echo "Usage: $0 <chapter_subdirectory>"
  exit 1
fi

CHAPTER="$1"

python chapters/${CHAPTER}/build_source_manifest.py      \
  --output chapters/${CHAPTER}/config/source_manifest.json

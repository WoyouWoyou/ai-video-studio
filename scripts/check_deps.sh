#!/usr/bin/env bash
set -euo pipefail

echo "Checking Node.js..."
node_version="$(node -v 2>/dev/null || true)"
if [[ -z "$node_version" ]]; then
  echo "node is missing"
  exit 1
fi
node_major="${node_version#v}"
node_major="${node_major%%.*}"
if (( node_major < 22 )); then
  echo "node >= 22 is required, found $node_version"
  exit 1
fi
echo "node $node_version"

echo "Checking FFmpeg..."
ffmpeg -version >/dev/null
echo "ffmpeg ok"

echo "Checking HyperFrames..."
if [[ -n "${HYPERFRAMES_BIN:-}" ]]; then
  read -r -a hf_cmd <<< "$HYPERFRAMES_BIN"
  "${hf_cmd[@]}" --version || true
elif [[ -d "../hyperframes_case/hyperframes" ]] && command -v bun >/dev/null 2>&1; then
  echo "local HyperFrames repo detected"
else
  npx hyperframes --version || true
fi

echo "Dependency check finished."


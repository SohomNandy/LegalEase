#!/usr/bin/env bash
set -e
B=http://127.0.0.1:8000

echo "Running No-Key Smoke Test (§12.4 Proof)..."
curl -s $B/ | grep -c 'id="app-root"'
curl -s $B/health
curl -s $B/setup/status
curl -s $B/languages
curl -s $B/compliance/allowlist
curl -s $B/datasets/manual-manifest
curl -s $B/scrape/sources
curl -s $B/constitution/articles/21
curl -s $B/compliance/report
echo "No-key smoke test passed!"

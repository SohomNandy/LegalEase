#!/usr/bin/env bash
set -e
B=http://127.0.0.1:8000

echo "Running smoke tests against $B..."
curl -s $B/health
echo ""
curl -s $B/compliance/allowlist
echo ""
curl -s $B/models/available
echo ""
curl -s -X POST $B/models/select -H 'Content-Type: application/json' -d '{"force_refresh":false,"allow_out_of_list":false,"benchmark_size":"small"}'
echo ""
curl -s $B/models/selected
echo ""
curl -s $B/datasets/candidates
echo ""
curl -s -X POST $B/datasets/select -H 'Content-Type: application/json' -d '{"force_refresh":false}'
echo ""
curl -s $B/datasets/selected
echo ""
curl -s -X POST $B/ingest/constitution -H 'Content-Type: application/json' -d '{"max_rows":20}'
echo ""
curl -s -X POST $B/ingest/cases -H 'Content-Type: application/json' -d '{"max_chunks":50}'
echo ""
curl -s $B/ingest/status
echo ""
curl -s $B/languages
echo ""
curl -s -X POST $B/language/detect -H 'Content-Type: application/json' -d '{"text":"माझी जमीन जबरदस्तीने घेतली आहे"}'
echo ""
curl -s -X POST $B/search/constitution -H 'Content-Type: application/json' -d '{"query":"police detention grounds","lang":"auto","mode":"hybrid","top_k":5,"min_score":0.45,"verified_only":true}'
echo ""
curl -s $B/constitution/articles/21
echo ""
curl -s -X POST $B/verify/article -H 'Content-Type: application/json' -d '{"article_no":"21","claimed_text":"No person shall be deprived of his life or personal liberty except according to procedure established by law."}'
echo ""
curl -s -X POST $B/analyze-issue -H 'Content-Type: application/json' -d '{"user_id":"u_smoke","text":"माझी जमीन जबरदस्तीने घेतली आहे","input_lang":"auto","output_lang":"same"}'
echo ""
curl -s $B/compliance/report
echo ""
echo "Smoke test complete!"

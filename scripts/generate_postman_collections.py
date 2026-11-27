import json
from pathlib import Path

def build_postman_collection():
    collection = {
        "info": {
            "name": "LegalEase Assistant API - Full Suite",
            "_postman_id": "c1f7b8e2-9d3a-4e2b-b8a1-876543210abc",
            "description": "56 endpoints + negative tests for LegalEase Multilingual RAG Assistant",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
        },
        "item": []
    }

    # Folder 0: Setup & Health
    f0 = {
        "name": "0 Setup & Health",
        "item": [
            {
                "name": "#1 Health Check",
                "request": {"method": "GET", "url": "{{base_url}}/health"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Healthy status', function () { pm.expect(pm.response.json().status).to.eql('ok'); });"
                ]}}]
            },
            {
                "name": "#2 Compliance Allowlist",
                "request": {"method": "GET", "url": "{{base_url}}/compliance/allowlist"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Allowlist has Groq', function () { pm.expect(pm.response.json().allowed_hosts).to.include('api.groq.com'); });"
                ]}}]
            },
            {
                "name": "#4 Models Available",
                "request": {"method": "GET", "url": "{{base_url}}/models/available"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#5 Models Select",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/models/select",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"force_refresh": False, "allow_out_of_list": False})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#6 Models Selected",
                "request": {"method": "GET", "url": "{{base_url}}/models/selected"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#7 Datasets Candidates",
                "request": {"method": "GET", "url": "{{base_url}}/datasets/candidates"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#8 Datasets Select",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/datasets/select",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"force_refresh": False})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#9 Datasets Selected",
                "request": {"method": "GET", "url": "{{base_url}}/datasets/selected"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#10 Ingest Constitution",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/ingest/constitution",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"max_rows": 20})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#11 Ingest Cases",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/ingest/cases",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"max_chunks": 50})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#12 Ingest Status",
                "request": {"method": "GET", "url": "{{base_url}}/ingest/status"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#40 TTS Select",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/tts/select",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"force_refresh": False, "allow_noncommercial": False})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#41 TTS Selected",
                "request": {"method": "GET", "url": "{{base_url}}/tts/selected"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f0)

    # Folder 0b: Bootstrap & Main Screen
    f0b = {
        "name": "0b Bootstrap & Main screen",
        "item": [
            {
                "name": "#48 Main Screen HTML",
                "request": {"method": "GET", "url": "{{base_url}}/"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Has app-root div', function () { pm.expect(pm.response.text()).to.include('id=\"app-root\"'); });"
                ]}}]
            },
            {
                "name": "#49 Setup Status",
                "request": {"method": "GET", "url": "{{base_url}}/setup/status"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Keys structure', function () { pm.expect(pm.response.json()).to.have.property('keys'); });"
                ]}}]
            },
            {
                "name": "#50 Setup Bootstrap",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/setup/bootstrap",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"max_case_chunks": 100})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 202 or 409', function () { pm.expect([202, 409]).to.include(pm.response.code); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f0b)

    # Folder 0c: Manual Data & Scraping
    f0c = {
        "name": "0c Manual data & scraping",
        "item": [
            {
                "name": "#52 Manual Datasets Manifest",
                "request": {"method": "GET", "url": "{{base_url}}/datasets/manual-manifest"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Manifest has datasets', function () { pm.expect(pm.response.json().datasets.length).to.be.above(0); });"
                ]}}]
            },
            {
                "name": "#55 Scrape Sources Registry",
                "request": {"method": "GET", "url": "{{base_url}}/scrape/sources"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f0c)

    # Folder 1: Pipeline
    f1 = {
        "name": "1 Pipeline",
        "item": [
            {
                "name": "#14 Translate To English",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/translate/to-english",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"text": "আমার জমি জোর করে নেওয়া হয়েছে", "input_lang": "bn"})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#15 Retrieve Constitution",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/retrieve/constitution",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"query_en": "police detained me without telling reasons", "top_k": 3})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#16 Retrieve Cases",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/retrieve/cases",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"query_en": "illegal detention without grounds", "articles": ["21", "22"], "top_k": 3})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#17 Validate Constitutional",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/validate/constitutional",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"query_en": "police detained me without telling grounds", "articles": None})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#18 Validate Precedent",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/validate/precedent",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"query_en": "police detained me without grounds", "constitutional_findings": {}})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#19 Translate From English",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/translate/from-english",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"text": "You have the right to be informed of grounds of arrest (Article 22).", "output_lang": "hi"})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#20 Analyze Issue",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/analyze-issue",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"user_id": "u_postman", "text": "माझी जमीन जबरदस्तीने घेतली आहे", "input_lang": "auto", "output_lang": "same"})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "var res = pm.response.json();",
                    "pm.environment.set('analysis_id', res.analysis_id);"
                ]}}]
            },
            {
                "name": "#21 Receipt Generate",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/receipt",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": "{\"analysis_id\": \"{{analysis_id}}\"}"}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 201', function () { pm.response.to.have.status(201); });",
                    "var res = pm.response.json();",
                    "pm.environment.set('receipt_id', res.receipt_id);"
                ]}}]
            },
            {
                "name": "#22 Receipt Download",
                "request": {"method": "GET", "url": "{{base_url}}/receipt/{{receipt_id}}/download"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Content-Type is PDF', function () { pm.expect(pm.response.headers.get('Content-Type')).to.include('application/pdf'); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f1)

    # Folder 2: Languages
    f2 = {
        "name": "2 Languages",
        "item": [
            {
                "name": "#23 Languages List",
                "request": {"method": "GET", "url": "{{base_url}}/languages"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Has 6 languages', function () { pm.expect(pm.response.json().count).to.eql(6); });"
                ]}}]
            },
            {
                "name": "#24 Language Detect",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/language/detect",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"text": "माझी जमीन जबरदस्तीने घेतली आहे"})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Language is Marathi', function () { pm.expect(pm.response.json().language).to.eql('mr'); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f2)

    # Folder 3: Search & Verification
    f3 = {
        "name": "3 Search & Verification",
        "item": [
            {
                "name": "#25 Search Constitution",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/search/constitution",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"query": "police detention grounds", "lang": "en", "mode": "hybrid", "top_k": 5})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#26 Search Cases",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/search/cases",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"query": "detention without grounds", "lang": "en", "mode": "hybrid", "top_k": 5})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#27 Exact Article Lookup",
                "request": {"method": "GET", "url": "{{base_url}}/constitution/articles/21"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Article 21 returned', function () { pm.expect(pm.response.json().article_no).to.eql('21'); });"
                ]}}]
            },
            {
                "name": "#29 Verify Article",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/verify/article",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"article_no": "21", "claimed_text": "No person shall be deprived of his life or personal liberty except according to procedure established by law."})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Verified verbatim', function () { pm.expect(pm.response.json().status).to.eql('VERIFIED'); });"
                ]}}]
            },
            {
                "name": "#30 Verify Case",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/verify/case",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"case_title": "Maneka Gandhi v. Union of India", "year": 1978})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#31 Verify Citations",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/verify/citations",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"articles": ["21"], "cases": [], "quotes": [], "text": "Under Article 999 you can do anything."})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Catches Article 999', function () { pm.expect(pm.response.json().unverified_mentions).to.include('Article 999'); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f3)

    # Folder 4: Voice
    f4 = {
        "name": "4 Voice",
        "item": [
            {
                "name": "#32 Voices List",
                "request": {"method": "GET", "url": "{{base_url}}/voices?lang=hi"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#33 Voice Sample",
                "request": {"method": "GET", "url": "{{base_url}}/voices/piper-hi_IN-priyamvada-medium/sample"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('Content-Type audio/wav', function () { pm.expect(pm.response.headers.get('Content-Type')).to.include('audio/wav'); });"
                ]}}]
            },
            {
                "name": "#34 User Preferences Get",
                "request": {"method": "GET", "url": "{{base_url}}/users/u_postman/preferences"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#35 User Preferences Put",
                "request": {
                    "method": "PUT",
                    "url": "{{base_url}}/users/u_postman/preferences",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"voice_by_lang": {"hi": "piper-hi_IN-priyamvada-medium", "en": "groq-troy"}, "speaking_rate": 1.0, "voice_output_enabled": True, "auto_play": True, "default_lang": "hi", "consent_to_store": True})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#36 TTS Synthesize",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/tts",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"text": "आपके पास गिरफ्तारी के कारण जानने का अधिकार है।", "lang": "hi", "user_id": "u_postman"})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#38 Voice Command",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/voice/command",
                    "header": [{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
                    "body": {"mode": "urlencoded", "urlencoded": [
                        {"key": "text", "value": "थोड़ा धीरे बोलिए"},
                        {"key": "user_id", "value": "u_postman"}
                    ]}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });",
                    "pm.test('SLOWER intent recognized', function () { pm.expect(pm.response.json().intent).to.eql('SLOWER'); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f4)

    # Folder 5: Metadata & User
    f5 = {
        "name": "5 Metadata",
        "item": [
            {
                "name": "#42 Record Metadata",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/metadata/record",
                    "header": [{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
                    "body": {"mode": "urlencoded", "urlencoded": [
                        {"key": "user_id", "value": "u_postman"},
                        {"key": "text", "value": "Police arrested me without grounds phone 9876543210"},
                        {"key": "consent_to_store", "value": "true"}
                    ]}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 201', function () { pm.response.to.have.status(201); });",
                    "var res = pm.response.json();",
                    "pm.environment.set('metadata_id', res.metadata_id);"
                ]}}]
            },
            {
                "name": "#43 Get One Metadata",
                "request": {"method": "GET", "url": "{{base_url}}/metadata/{{metadata_id}}"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#44 List Metadata",
                "request": {"method": "GET", "url": "{{base_url}}/metadata?user_id=u_postman&limit=20"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            },
            {
                "name": "#47 Delete User Data",
                "request": {"method": "DELETE", "url": "{{base_url}}/users/u_postman/data"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 200', function () { pm.response.to.have.status(200); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f5)

    # Folder 6: Negative Tests
    f6 = {
        "name": "6 Negative Tests",
        "item": [
            {
                "name": "N1 Unsupported Language (French)",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/translate/to-english",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"text": "bonjour", "input_lang": "fr"})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 422', function () { pm.response.to.have.status(422); });"
                ]}}]
            },
            {
                "name": "N2 Analyze Empty Text",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/analyze-issue",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"text": ""})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 422', function () { pm.response.to.have.status(422); });"
                ]}}]
            },
            {
                "name": "N3 Unknown Article 9999",
                "request": {"method": "GET", "url": "{{base_url}}/constitution/articles/9999"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 404', function () { pm.response.to.have.status(404); });"
                ]}}]
            },
            {
                "name": "N4 Unknown Receipt Download",
                "request": {"method": "GET", "url": "{{base_url}}/receipt/rc_nope/download"},
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 404', function () { pm.response.to.have.status(404); });"
                ]}}]
            },
            {
                "name": "N5 Metadata No Consent",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/metadata/record",
                    "header": [{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
                    "body": {"mode": "urlencoded", "urlencoded": [
                        {"key": "user_id", "value": "u_test"},
                        {"key": "text", "value": "legal problem"},
                        {"key": "consent_to_store", "value": "false"}
                    ]}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 422', function () { pm.response.to.have.status(422); });"
                ]}}]
            },
            {
                "name": "N6 Ingest Reset No Confirm",
                "request": {
                    "method": "POST",
                    "url": "{{base_url}}/ingest/reset",
                    "header": [{"key": "Content-Type", "value": "application/json"}],
                    "body": {"mode": "raw", "raw": json.dumps({"collection": "cases_db", "confirm": False})}
                },
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
                    "pm.test('Status is 422', function () { pm.response.to.have.status(422); });"
                ]}}]
            }
        ]
    }
    collection["item"].append(f6)

    out_file = Path("postman/legal_assistant.postman_collection.json")
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(collection, indent=2), encoding="utf-8")
    print(f"Generated {out_file}")

    # Key-free collection for testing §12.4
    nokey_items = [
        {"name": "#48 Main Screen", "request": {"method": "GET", "url": "{{base_url}}/"}},
        {"name": "#1 Health", "request": {"method": "GET", "url": "{{base_url}}/health"}},
        {"name": "#49 Setup Status", "request": {"method": "GET", "url": "{{base_url}}/setup/status"}},
        {"name": "#23 Languages", "request": {"method": "GET", "url": "{{base_url}}/languages"}},
        {"name": "#24 Language Detect", "request": {"method": "POST", "url": "{{base_url}}/language/detect", "header": [{"key": "Content-Type", "value": "application/json"}], "body": {"mode": "raw", "raw": "{\"text\": \"माझी जमीन\"}"}}},
        {"name": "#2 Allowlist", "request": {"method": "GET", "url": "{{base_url}}/compliance/allowlist"}},
        {"name": "#7 Datasets Candidates", "request": {"method": "GET", "url": "{{base_url}}/datasets/candidates"}},
        {"name": "#52 Datasets Manual Manifest", "request": {"method": "GET", "url": "{{base_url}}/datasets/manual-manifest"}},
        {"name": "#55 Scrape Sources", "request": {"method": "GET", "url": "{{base_url}}/scrape/sources"}},
        {"name": "#27 Constitution Article 21", "request": {"method": "GET", "url": "{{base_url}}/constitution/articles/21"}},
        {"name": "#29 Verify Article", "request": {"method": "POST", "url": "{{base_url}}/verify/article", "header": [{"key": "Content-Type", "value": "application/json"}], "body": {"mode": "raw", "raw": "{\"article_no\": \"21\"}"}}},
        {"name": "#31 Verify Citations", "request": {"method": "POST", "url": "{{base_url}}/verify/citations", "header": [{"key": "Content-Type", "value": "application/json"}], "body": {"mode": "raw", "raw": "{\"articles\": [\"21\"]}"}}},
        {"name": "#32 Voices List", "request": {"method": "GET", "url": "{{base_url}}/voices"}},
        {"name": "#34 Preferences", "request": {"method": "GET", "url": "{{base_url}}/users/u_nokey/preferences"}},
        {"name": "#38 Voice Command Lexical", "request": {"method": "POST", "url": "{{base_url}}/voice/command", "header": [{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}], "body": {"mode": "urlencoded", "urlencoded": [{"key": "text", "value": "stop"}]}}},
        {"name": "#44 Metadata", "request": {"method": "GET", "url": "{{base_url}}/metadata?user_id=u_nokey"}},
        {"name": "#47 Delete User Data", "request": {"method": "DELETE", "url": "{{base_url}}/users/u_nokey/data"}},
        {"name": "#3 Compliance Report", "request": {"method": "GET", "url": "{{base_url}}/compliance/report"}},
        {"name": "N7 Transcribe Key Not Set (503)", "request": {"method": "POST", "url": "{{base_url}}/transcribe", "body": {"mode": "formdata", "formdata": []}}},
    ]

    nokey_coll = {
        "info": {
            "name": "LegalEase Assistant API - No Key Gate",
            "_postman_id": "d2e8c9f3-1a4b-5c6d-7e8f-901234567def",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
        },
        "item": nokey_items
    }
    nokey_file = Path("postman/legal_assistant_nokey.postman_collection.json")
    nokey_file.write_text(json.dumps(nokey_coll, indent=2), encoding="utf-8")
    print(f"Generated {nokey_file}")

if __name__ == "__main__":
    build_postman_collection()

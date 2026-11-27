import io
import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.verify.records import (
    get_connection,
    init_db,
    insert_constitution_record,
    insert_case_record,
)

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_test_records():
    init_db()
    # Insert baseline verified records
    insert_constitution_record(
        record_id="con_art_21",
        article_no="21",
        title="Protection of life and personal liberty",
        part="III",
        text="No person shall be deprived of his life or personal liberty except according to procedure established by law.",
        source_repo="nisaar/Constitution_Of_India_Instruction_Set",
        revision="90ee0e0ab7ed6190d671d2279ab26301e4755bab",
        row_ref="core_21",
        citable=True,
    )
    insert_case_record(
        record_id="case_maneka_1978",
        case_title="Maneka Gandhi v. Union of India",
        year=1978,
        court="Supreme Court of India",
        text="In Maneka Gandhi v. Union of India (1978), the Supreme Court ruled that Article 21's procedure established by law must be just, fair and reasonable, and not arbitrary, fanciful or oppressive.",
        source_repo="vihaannnn/Chunked-Indian-Supreme-Court-Judgements",
        revision="25db0c9c48c514155768c559c76a64e85d7db3b8",
        row_ref="core_maneka",
        chunk_idx=0,
        citable=True,
    )


# 1. Health & Compliance Tests
def test_endpoint_01_health():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert "collections" in data
    assert data["record_store"]["ok"] is True
    assert "fonts_present" in data
    assert "tts_ready" in data
    assert res.headers.get("X-Request-ID") is not None


def test_endpoint_02_allowlist():
    res = client.get("/compliance/allowlist")
    assert res.status_code == 200
    data = res.json()
    assert "api.groq.com" in data["allowed_hosts"]
    assert data["scraping_flag"] == "ALLOW_PUBLIC_SCRAPING"


def test_endpoint_03_compliance_report():
    res = client.get("/compliance/report")
    assert res.status_code == 200
    data = res.json()
    assert "calls" in data
    assert "violations" in data


# 2. Languages Tests
def test_endpoint_23_languages():
    res = client.get("/languages")
    assert res.status_code == 200
    data = res.json()
    assert data["count"] == 6
    codes = [l["code"] for l in data["languages"]]
    assert set(codes) == {"en", "hi", "bn", "mr", "kn", "ml"}


def test_endpoint_24_language_detect_and_negative():
    # Marathi text
    res = client.post("/language/detect", json={"text": "माझी जमीन जबरदस्तीने घेतली आहे"})
    assert res.status_code == 200
    assert res.json()["language"] == "mr"
    assert res.json()["script"] == "Devanagari"

    # Bengali text
    res = client.post("/language/detect", json={"text": "আমার জমি জোর করে নেওয়া হয়েছে"})
    assert res.status_code == 200
    assert res.json()["language"] == "bn"

    # Negative test: Tamil text must return 422 UNSUPPORTED_LANGUAGE
    res_tamil = client.post("/language/detect", json={"text": "என் நிலம் வலுக்கட்டாயமாக எடுக்கப்பட்டது"})
    assert res_tamil.status_code == 422
    assert res_tamil.json()["error"]["code"] == "UNSUPPORTED_LANGUAGE"


# 3. Search & Verification Tests
def test_endpoint_27_article_lookup_and_negative():
    # Valid Article 21
    res = client.get("/constitution/articles/21")
    assert res.status_code == 200
    assert res.json()["article_no"] == "21"
    assert len(res.json()["records"]) > 0

    # Negative test: Article 9999 -> 404 ARTICLE_NOT_FOUND
    res_fake = client.get("/constitution/articles/9999")
    assert res_fake.status_code == 404
    assert res_fake.json()["error"]["code"] == "ARTICLE_NOT_FOUND"


def test_endpoint_29_verify_article():
    # Exact verbatim quote
    res = client.post("/verify/article", json={
        "article_no": "21",
        "claimed_text": "No person shall be deprived of his life or personal liberty except according to procedure established by law."
    })
    assert res.status_code == 200
    data = res.json()
    assert data["exists"] is True
    assert data["status"] == "VERIFIED"
    assert data["quote_match"]["verbatim"] is True

    # Altered quote -> verbatim: false
    res_altered = client.post("/verify/article", json={
        "article_no": "21",
        "claimed_text": "Every person can do whatever they want with complete freedom."
    })
    assert res_altered.status_code == 200
    assert res_altered.json()["quote_match"]["verbatim"] is False

    # Non-existent article 9999
    res_fake = client.post("/verify/article", json={"article_no": "9999"})
    assert res_fake.status_code == 200
    assert res_fake.json()["exists"] is False
    assert res_fake.json()["status"] == "UNVERIFIED"


def test_endpoint_30_verify_case():
    # Valid existing case
    res = client.post("/verify/case", json={"case_title": "Maneka Gandhi v. Union of India", "year": 1978})
    assert res.status_code == 200
    data = res.json()
    assert data["exists"] is True
    assert data["status"] == "VERIFIED"

    # Non-existent made-up case
    res_fake = client.post("/verify/case", json={"case_title": "Totally Invented v. Union of Nowhere", "year": 1999})
    assert res_fake.status_code == 200
    assert res_fake.json()["exists"] is False


def test_endpoint_31_verify_citations_with_article_999():
    res = client.post("/verify/citations", json={
        "articles": ["21"],
        "cases": [],
        "quotes": [],
        "text": "Under Article 999 you may do anything without any law."
    })
    assert res.status_code == 200
    data = res.json()
    assert data["all_verified"] is False
    assert "Article 999" in data["unverified_mentions"]


# 4. Pipeline & Analysis Tests
def test_endpoint_20_analyze_issue_marathi_in_marathi_out():
    res = client.post("/analyze-issue", json={
        "user_id": "u_test_qa",
        "text": "माझी जमीन जबरदस्तीने घेतली आहे",
        "input_lang": "auto",
        "output_lang": "same",
        "consent_to_store": True,
    })
    assert res.status_code == 200
    data = res.json()
    assert data["reply_lang"] == "mr"
    assert "analysis_id" in data
    assert "sources" in data
    assert "disclaimer" in data


def test_endpoint_20_negative_reply_lang_mismatch():
    res = client.post("/analyze-issue", json={
        "user_id": "u_test_qa",
        "text": "माझी जमीन जबरदस्तीने घेतली आहे",
        "input_lang": "mr",
        "output_lang": "en",
        "force_output_lang": False,
    })
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "REPLY_LANG_MISMATCH"


def test_endpoint_20_negative_nonsense_refusal():
    res = client.post("/analyze-issue", json={
        "user_id": "u_test_qa",
        "text": "xyzzy plugh quantum banana",
        "input_lang": "en",
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "NO_VERIFIED_CONTEXT"
    assert data["constitutional"] is None


def test_endpoint_21_and_22_receipt_pdf():
    # Analyze first
    an_res = client.post("/analyze-issue", json={
        "user_id": "u_test_qa",
        "text": "Police detained me without informing me of the grounds of arrest",
        "input_lang": "en",
    })
    an_id = an_res.json()["analysis_id"]

    # Generate receipt
    rec_res = client.post("/receipt", json={"analysis_id": an_id})
    assert rec_res.status_code == 201
    rec_data = rec_res.json()
    rec_id = rec_data["receipt_id"]

    # Download receipt
    down_res = client.get(f"/receipt/{rec_id}/download")
    assert down_res.status_code == 200
    assert down_res.headers["content-type"] == "application/pdf"
    content = down_res.content
    assert content.startswith(b"%PDF-")
    assert len(content) > 5000  # Size > 5 KB


def test_receipt_negative_not_found():
    res = client.post("/receipt", json={"analysis_id": "an_nonexistent_123"})
    assert res.status_code == 404
    res_dl = client.get("/receipt/rc_nope/download")
    assert res_dl.status_code == 404


# 5. Voice & Preferences Tests
def test_endpoint_32_and_33_voices():
    res = client.get("/voices?lang=hi")
    assert res.status_code == 200
    data = res.json()
    assert data["count"] > 0
    first_voice = data["voices"][0]["voice_id"]

    # Sample preview
    samp = client.get(f"/voices/{first_voice}/sample")
    assert samp.status_code == 200
    assert samp.headers["content-type"] == "audio/wav"


def test_preferences_voice_lang_mismatch_negative():
    # Assigning Hindi voice to Malayalam must return 422 VOICE_LANG_MISMATCH
    res = client.put("/users/u_test_qa/preferences", json={
        "voice_by_lang": {"ml": "piper-hi_IN-priyamvada-medium"},
    })
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VOICE_LANG_MISMATCH"


# 6. Metadata Tests
def test_endpoint_42_metadata_record_and_consent_negative():
    # Negative: consent_to_store=false -> 422 CONSENT_REQUIRED
    res_no_consent = client.post("/metadata/record", data={
        "user_id": "u_test_qa",
        "text": "My phone is 9876543210 and I need help with my land",
        "consent_to_store": False,
    })
    assert res_no_consent.status_code == 422
    assert res_no_consent.json()["error"]["code"] == "CONSENT_REQUIRED"

    # Valid: Phone number redacted, always in English
    res_valid = client.post("/metadata/record", data={
        "user_id": "u_test_qa",
        "text": "माझी जमीन जबरदस्तीने घेतली आहे आणि फोन 9876543210 आहे",
        "consent_to_store": True,
    })
    assert res_valid.status_code == 201
    m_data = res_valid.json()
    assert m_data["detected_language"] == "mr"
    assert "[REDACTED_PHONE]" in m_data["english_transcript"] or "9876543210" not in m_data["english_transcript"]
    assert m_data["topic_category"] == "property_land"


def test_endpoint_44_metadata_list_and_negative():
    # Negative: missing user_id -> 422
    res_no_user = client.get("/metadata")
    assert res_no_user.status_code == 422

    res_user = client.get("/metadata?user_id=u_test_qa")
    assert res_user.status_code == 200
    assert "records" in res_user.json()


# 7. Setup & Main Screen Tests
def test_endpoint_48_main_screen():
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert 'id="app-root"' in res.text


def test_endpoint_49_setup_status():
    res = client.get("/setup/status")
    assert res.status_code == 200
    data = res.json()
    assert "keys" in data
    assert "features" in data
    assert "kb" in data


# 8. Reset & Delete Tests
def test_endpoint_46_reset_negative_and_positive():
    # Negative: confirm=false -> 422
    res_neg = client.post("/ingest/reset", json={"collection": "cases_db", "confirm": False})
    assert res_neg.status_code == 422

    # Positive: confirm=true
    res_pos = client.post("/ingest/reset", json={"collection": "cases_db", "confirm": True})
    assert res_pos.status_code == 200
    assert "cases_db" in res_pos.json()["reset"]


def test_endpoint_47_delete_user_data():
    res = client.delete("/users/u_test_qa/data")
    assert res.status_code == 200
    assert "deleted" in res.json()

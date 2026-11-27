from fastapi import APIRouter
from app.compliance import get_compliance_allowlist, get_compliance_report
from app.config import GROQ_API_KEY, FONTS_DIR
from app.rag.embed import get_or_create_collection
from app.verify.records import check_sqlite_integrity, get_record_counts

router = APIRouter()


@router.get("/health")
def health_check():
    groq_present = bool(GROQ_API_KEY)
    
    # Check collections
    try:
        con_col = get_or_create_collection("constitution_db")
        c_count = con_col.count()
    except Exception:
        c_count = 0

    try:
        case_col = get_or_create_collection("cases_db")
        case_count = case_col.count()
    except Exception:
        case_count = 0

    # Record store
    counts = get_record_counts()
    sqlite_ok = check_sqlite_integrity()

    # Fonts check
    fonts_status = {
        "latin": (FONTS_DIR / "NotoSans-Regular.ttf").exists(),
        "devanagari": (FONTS_DIR / "NotoSansDevanagari-Regular.ttf").exists(),
        "bengali": (FONTS_DIR / "NotoSansBengali-Regular.ttf").exists(),
        "kannada": (FONTS_DIR / "NotoSansKannada-Regular.ttf").exists(),
        "malayalam": (FONTS_DIR / "NotoSansMalayalam-Regular.ttf").exists(),
    }

    tts_ready = {
        "en": groq_present,
        "hi": True,
        "bn": True,
        "mr": True,
        "kn": False,
        "ml": True,
    }

    return {
        "status": "ok",
        "version": "1.1.0",
        "groq_key_present": groq_present,
        "embedding_loaded": True,
        "collections": {
            "constitution_db": c_count,
            "cases_db": case_count,
        },
        "record_store": {
            "ok": sqlite_ok,
            "constitution_records": counts["constitution_records"],
            "case_records": counts["case_records"],
        },
        "fonts_present": fonts_status,
        "tts_ready": tts_ready,
    }


@router.get("/compliance/allowlist")
def compliance_allowlist():
    return get_compliance_allowlist()


@router.get("/compliance/report")
def compliance_report():
    return get_compliance_report()

import os
from pathlib import Path
from dotenv import load_dotenv

# Load local .env if present (never fails if missing)
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Directories
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma"
RECEIPTS_DIR = DATA_DIR / "receipts"
ANALYSES_DIR = DATA_DIR / "analyses"
AUDIO_DIR = DATA_DIR / "audio"
SQLITE_PATH = DATA_DIR / "legal.sqlite"
CONFIG_DIR = BASE_DIR / "config"
FONTS_DIR = BASE_DIR / "fonts"
MANUAL_DATA_DIR = BASE_DIR / "data" / "manual"
LEGACY_MANUAL_DIR = BASE_DIR / "manual_data"
STATIC_DIR = BASE_DIR / "app" / "static"

for d in [DATA_DIR, CHROMA_DIR, RECEIPTS_DIR, ANALYSES_DIR, AUDIO_DIR, CONFIG_DIR, FONTS_DIR, MANUAL_DATA_DIR, LEGACY_MANUAL_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# API Keys & Secrets
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
HF_TOKEN = os.getenv("HF_TOKEN", "").strip()
KAGGLE_USERNAME = os.getenv("KAGGLE_USERNAME", "").strip()
KAGGLE_KEY = os.getenv("KAGGLE_KEY", "").strip()
QDRANT_URL = os.getenv("QDRANT_URL", "").strip()
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "").strip()

# Feature toggles & settings
def get_bool(var_name: str, default: bool = False) -> bool:
    val = os.getenv(var_name, "").strip().lower()
    if val in ("true", "1", "yes"):
        return True
    if val in ("false", "0", "no"):
        return False
    return default

ALLOW_PUBLIC_SCRAPING = get_bool("ALLOW_PUBLIC_SCRAPING", False)
SCRAPE_ALLOWED_HOSTS = [h.strip() for h in os.getenv("SCRAPE_ALLOWED_HOSTS", "").split(",") if h.strip()]
SCRAPE_DELAY_SECONDS = float(os.getenv("SCRAPE_DELAY_SECONDS", "2"))
ALLOW_OUT_OF_LIST_MODELS = get_bool("ALLOW_OUT_OF_LIST_MODELS", False)
ALLOW_NONCOMMERCIAL_MODELS = get_bool("ALLOW_NONCOMMERCIAL_MODELS", False)
ALLOW_UNLICENSED = get_bool("ALLOW_UNLICENSED", False)
METADATA_RETENTION_DAYS = int(os.getenv("METADATA_RETENTION_DAYS", "90"))
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "").strip().rstrip("/")
EMBEDDING_BACKEND = os.getenv("EMBEDDING_BACKEND", "sentence-transformers").strip()
EMBEDDING_MODEL_DIR = os.getenv("EMBEDDING_MODEL_DIR", "").strip()
PIPER_VOICE_DIR = os.getenv("PIPER_VOICE_DIR", "data/voices/piper").strip()
HF_HUB_OFFLINE = get_bool("HF_HUB_OFFLINE", False)
INSTALL_TTS_EXTRAS = get_bool("INSTALL_TTS_EXTRAS", False)

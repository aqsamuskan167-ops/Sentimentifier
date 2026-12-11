import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
MEDIA_DIR = (PROJECT_ROOT / "media").resolve()
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "sentiment.db"

MODEL_NAME = os.environ.get(
    "SENTIMENT_MODEL",
    "nlptown/bert-base-multilingual-uncased-sentiment",
)

HISTORY_PAGE_SIZE = int(os.environ.get("HISTORY_PAGE_SIZE", "10"))
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-sentimentifier-change-in-production")

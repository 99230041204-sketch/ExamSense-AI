import os
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv()

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'examsense.db'}")
    COLLECTION_INTERVAL_HOURS: int = int(os.getenv("COLLECTION_INTERVAL_HOURS", "6"))
    NEO4J_URI: str = os.getenv("NEO4J_URI", "")
    NEO4J_USER: str = os.getenv("NEO4J_USER", "")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    NEWS_SOURCES = {
        "PIB": {
            "type": "rss_session",
            "url": "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
            "homepage": "https://pib.gov.in",
        },
        "The Hindu": {
            "type": "rss",
            "url": "https://www.thehindu.com/news/national/feeder/default.rss",
        },
        "RBI": {
            "type": "scrape",
            "url": "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx",
        },
        "Indian Express": {
            "type": "rss",
            "url": "https://indianexpress.com/section/india/feed/",
        },
    }

    MIN_ARTICLE_WORDS: int = 100

settings = Settings()
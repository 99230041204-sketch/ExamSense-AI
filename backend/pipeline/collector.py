
import logging
from datetime import datetime, date
from typing import Optional
import time
from urllib.parse import urljoin
import feedparser
import requests
import re
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from concurrent.futures import ThreadPoolExecutor, as_completed
from backend.database.models import Article
from backend.config import settings
from backend.database.connection import SessionLocal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("collector")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://pib.gov.in/",
}
REQUEST_TIMEOUT = 15


def _parse_feed_entries(feed, source_name: str) -> list[dict]:
    """Turns a parsed feedparser object into our article dicts. Shared by all sources."""
    articles = []
    for entry in feed.entries:
        title = entry.get("title", "").strip()

        if "content" in entry and entry.content:
            body = entry.content[0].get("value", "")
        else:
            body = entry.get("summary", "") or entry.get("description", "")
        body = BeautifulSoup(body, "lxml").get_text(separator=" ").strip()

        url = entry.get("link", "").strip()
        published = _parse_date(entry.get("published_parsed") or entry.get("updated_parsed"))

        if not title or not url:
            continue

        articles.append({
            "title": title, "body": body, "source": source_name,
            "url": url, "published_date": published,
        })

    logger.info(f"[{source_name}] Parsed {len(articles)} entries")
    return articles


def fetch_rss(source_name: str, feed_url: str) -> list[dict]:
    try:
        feed = feedparser.parse(feed_url)
        articles = _parse_feed_entries(feed, source_name)

        # Indian Express RSS provides empty bodies — fetch the real article page
        return articles
    except Exception as e:
        logger.error(f"[{source_name}] RSS fetch failed: {e}")
        return []

def fetch_rss_with_session(source_name: str, feed_url: str, homepage_url: str,max_retries:int=2) -> list[dict]:
    """
    For sites like PIB that block cold requests. Visits the homepage
    first to collect cookies, then requests the feed using that same
    session — same trick you tested manually in the shell.
    """
    session = requests.Session()
    for attempt in range(1, max_retries + 1):
        try:
            session.get(homepage_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            time.sleep(2)
            resp = session.get(feed_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            feed = feedparser.parse(resp.content)
            articles = _parse_feed_entries(feed, source_name)

# PIB's RSS gives us title+link only — fetch the real body for each one
            if source_name == "PIB":
                for article in articles:
                    details = fetch_pib_article_details(article["url"])
                    article["body"] = details["body"]
                    article["published_date"] = details["published_date"]
                    time.sleep(1)  # small pause between article fetches

            return articles
        except Exception as e:
            logger.warning(f"[{source_name}] Attempt {attempt}/{max_retries} failed: {e}")
            if attempt < max_retries:
                time.sleep(5)

    logger.error(f"[{source_name}] Session-based RSS fetch failed: {e}")
    return []
    
def _parse_date(time_struct) -> Optional[date]:
    if not time_struct:
        return None
    try:
        return datetime(*time_struct[:6]).date()
    except Exception:
        return None


def fetch_scrape(source_name: str, page_url: str) -> list[dict]:
    if source_name == "RBI":
        return _scrape_rbi(page_url)
    logger.warning(f"[{source_name}] No scraper implemented — skipping.")
    return []


def _scrape_rbi(page_url: str) -> list[dict]:
    """
    RBI has no RSS feed, so we scrape their press release page.
    NOTE: the selector below is a STARTING GUESS. RBI's HTML structure
    may not match "table tr" — inspect the live page (right-click ->
    Inspect) and adjust before trusting this.
    """
    articles = []
    try:
        resp = requests.get(page_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        rows = soup.select("table tr")
        for row in rows:
            link_tag = row.find("a", href=True)
            if not link_tag:
                continue
            title = link_tag.get_text(strip=True)
            href = link_tag["href"]
            url = urljoin("https://www.rbi.org.in/Scripts/", href)
            if not title:
                continue
            articles.append({
                "title": title, "body": "", "source": "RBI",
                "url": url, "published_date": None,
            })

        logger.info(f"[RBI] Scraped {len(articles)} entries")
    except Exception as e:
        logger.error(f"[RBI] Scrape failed: {e}")

    return articles


def save_articles(db: Session, articles: list[dict]) -> int:
    """Inserts new articles only, skips ones already in the DB (by URL)."""
    inserted = 0
    for a in articles:
        exists = db.query(Article).filter(Article.url == a["url"]).first()
        if exists:
            continue
        record = Article(**a)
        db.add(record)
        try:
            db.commit()
            inserted += 1
        except IntegrityError:
            db.rollback()
    return inserted


def run_collection() -> dict:
    logger.info("=== Starting news collection cycle ===")
    db = SessionLocal()
    summary = {}
    try:
        for source_name, cfg in settings.NEWS_SOURCES.items():

            if source_name == "Indian Express":
                # Special path: get the article list first (fast), then
                # fetch bodies concurrently + save incrementally
                raw = fetch_rss(source_name, cfg["url"])
                inserted = fetch_and_save_ie_bodies(raw, db)
                summary[source_name] = {"fetched": len(raw), "inserted_new": inserted}
                continue

            if source_name == "The Hindu":
                raw = fetch_rss(source_name, cfg["url"])
                inserted = fetch_and_save_hindu_bodies(raw, db)
                summary[source_name] = {"fetched": len(raw), "inserted_new": inserted}
                continue
            if source_name == "RBI":
                raw = fetch_scrape(source_name, cfg["url"])
                inserted = fetch_and_save_rbi_bodies(raw, db)
                summary[source_name] = {"fetched": len(raw), "inserted_new": inserted}
                continue

            if cfg["type"] == "rss":
                raw = fetch_rss(source_name, cfg["url"])
            elif cfg["type"] == "rss_session":
                raw = fetch_rss_with_session(source_name, cfg["url"], cfg["homepage"])
            elif cfg["type"] == "scrape":
                raw = fetch_scrape(source_name, cfg["url"])
            else:
                raw = []

            inserted = save_articles(db, raw)
            summary[source_name] = {"fetched": len(raw), "inserted_new": inserted}
    finally:
        db.close()

    logger.info(f"=== Done: {summary} ===")
    return summary

def fetch_pib_article_details(url: str) -> dict:
    """
    PIB's RSS feed only provides title + link — no body, no date. This
    visits the actual article page ONCE and extracts both the body
    (#PdfDiv) and the publish date (#PrDateTime) together, avoiding a
    second redundant request for the same page.
    """
    result = {"body": "", "published_date": None}
    try:
        session = requests.Session()
        session.get("https://pib.gov.in/", headers=HEADERS, timeout=REQUEST_TIMEOUT)
        time.sleep(1)
        resp = session.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "lxml")

        # --- Body ---
        body_div = soup.find("div", id="PdfDiv")
        if body_div:
            result["body"] = body_div.get_text(separator=" ", strip=True)
        else:
            logger.warning(f"[PIB] #PdfDiv not found on {url}")

        # --- Date ---
        date_div = soup.find("div", id="PrDateTime")
        if date_div:
            date_text = date_div.get_text(strip=True)
            # Text looks like: "प्रविष्टि तिथि:02 JUL 2026 11:22AMby PIB Delhi"
            # Extract just the "02 JUL 2026" part using a regex
            match = re.search(r"(\d{1,2}\s+[A-Z]{3}\s+\d{4})", date_text)
            if match:
                try:
                    result["published_date"] = datetime.strptime(match.group(1), "%d %b %Y").date()
                except ValueError:
                    logger.warning(f"[PIB] Could not parse date '{match.group(1)}' on {url}")
            else:
                logger.warning(f"[PIB] Date pattern not found in '{date_text}' on {url}")
        else:
            logger.warning(f"[PIB] #PrDateTime not found on {url}")

    except Exception as e:
        logger.error(f"[PIB] Failed to fetch article details from {url}: {e}")

    return result

def fetch_hindu_article_details(url: str) -> dict:
    """
    The Hindu's RSS feed only gives short summaries (15-47 words), not
    full articles. Visits the actual article page and extracts both the
    full body (.articlebodycontent) and the real publish date
    (.publish-time-new), confirmed via manual inspection.
    """
    result = {"body": "", "published_date": None}
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # --- Body ---
        body_div = soup.find("div", class_="articlebodycontent")
        if body_div:
            result["body"] = body_div.get_text(separator=" ", strip=True)
        else:
            logger.warning(f"[The Hindu] .articlebodycontent not found on {url}")

        # --- Date ---
        date_tag = soup.find("p", class_="publish-time-new")
        if date_tag:
            date_text = date_tag.get_text(strip=True)
            # Text looks like: "Published- July 03, 2026 02:43 pm IST"
            match = re.search(r"([A-Za-z]+ \d{1,2}, \d{4})", date_text)
            if match:
                try:
                    result["published_date"] = datetime.strptime(match.group(1), "%B %d, %Y").date()
                except ValueError:
                    logger.warning(f"[The Hindu] Could not parse date '{match.group(1)}' on {url}")
            else:
                logger.warning(f"[The Hindu] Date pattern not found in '{date_text}' on {url}")
        else:
            logger.warning(f"[The Hindu] .publish-time-new not found on {url}")

    except Exception as e:
        logger.error(f"[The Hindu] Failed to fetch article details from {url}: {e}")

    return result

def fetch_and_save_hindu_bodies(articles: list[dict], db: Session, max_workers: int = 5) -> int:
    """
    Fetches The Hindu article bodies+dates concurrently and saves each
    one immediately, same pattern as fetch_and_save_ie_bodies() —
    applying what we learned from the Indian Express interruption issue
    from the start, instead of retrofitting it after the fact.
    """
    inserted = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_article = {
            executor.submit(fetch_hindu_article_details, a["url"]): a
            for a in articles
        }

        for future in as_completed(future_to_article):
            article = future_to_article[future]
            try:
                details = future.result()
                article["body"] = details["body"]
                article["published_date"] = details["published_date"]
            except Exception as e:
                logger.error(f"[The Hindu] Body fetch failed for {article['url']}: {e}")
                article["body"] = ""

            inserted += save_articles(db, [article])

    return inserted

def fetch_ie_article_body(url: str) -> str:
    """
    Indian Express's RSS feed provides only title+link, empty body.
    Fetches the actual article page and extracts text from #pcl-full-content
    (confirmed via manual inspection — NOT the 'ev-meter-content' divs,
    which are paywall-truncated fragments, not the full article).
    """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "lxml")
        body_div = soup.find("div", id="pcl-full-content")

        if not body_div:
            logger.warning(f"[Indian Express] #pcl-full-content not found on {url}")
            return ""

        return body_div.get_text(separator=" ", strip=True)

    except Exception as e:
        logger.error(f"[Indian Express] Failed to fetch article body from {url}: {e}")
        return ""
    
def fetch_and_save_ie_bodies(articles: list[dict], db: Session, max_workers: int = 5) -> int:
    """
    Fetches Indian Express article bodies CONCURRENTLY (multiple requests
    in flight at once — safe here since IE hasn't shown bot-blocking,
    unlike PIB) and saves each one to the DB immediately after it's
    fetched, rather than waiting for all of them to finish first.

    This means: if the process is interrupted partway through, whatever
    was already fetched is safely saved, not lost.

    Note: DB writes happen one at a time in the main thread. SQLAlchemy
    sessions aren't thread-safe, so only the network fetching (the slow,
    I/O-bound part) is parallelized — saving stays sequential and safe.
    """
    inserted = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Kick off all fetch requests — they run concurrently in the background
        future_to_article = {
            executor.submit(fetch_ie_article_body, a["url"]): a
            for a in articles
        }

        # as_completed() gives us each result AS SOON AS it's ready,
        # not necessarily in the original order
        for future in as_completed(future_to_article):
            article = future_to_article[future]
            try:
                article["body"] = future.result()
            except Exception as e:
                logger.error(f"[Indian Express] Body fetch failed for {article['url']}: {e}")
                article["body"] = ""

            # Save THIS ONE article right now, before moving to the next result
            inserted += save_articles(db, [article])

    return inserted

def fetch_rbi_article_details(url: str, max_retries: int = 2) -> dict:
    """
    RBI's scraped listing page gives us title + link only, no body/date.
    Visits the actual press release page and extracts both the body
    (tr.tablecontent1) and the publish date. Includes retry logic since
    RBI's server occasionally returns 504 Gateway Timeout — same pattern
    used for PIB's flaky-server handling.
    """
    result = {"body": "", "published_date": None}

    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "lxml")

            # --- Body ---
            body_row = soup.find("tr", class_="tablecontent1")
            if body_row:
                result["body"] = body_row.get_text(separator=" ", strip=True)
            else:
                logger.warning(f"[RBI] tr.tablecontent1 not found on {url}")

            # --- Date ---
            date_container = soup.find(id="doublescroll")
            if date_container:
                date_text = date_container.get_text(strip=True)
                match = re.search(r"Date\s*:\s*([A-Za-z]{3}\s+\d{1,2},\s+\d{4})", date_text)
                if match:
                    try:
                        result["published_date"] = datetime.strptime(match.group(1), "%b %d, %Y").date()
                    except ValueError:
                        logger.warning(f"[RBI] Could not parse date '{match.group(1)}' on {url}")
                else:
                    logger.warning(f"[RBI] Date pattern not found on {url}")
            else:
                logger.warning(f"[RBI] #doublescroll not found on {url}")

            return result  # success — no need to retry

        except Exception as e:
            logger.warning(f"[RBI] Attempt {attempt}/{max_retries} failed for {url}: {e}")
            if attempt < max_retries:
                time.sleep(5)  # brief pause before retrying, same as PIB's pattern

    logger.error(f"[RBI] All {max_retries} attempts failed for {url}")
    return result
def fetch_and_save_rbi_bodies(articles: list[dict], db: Session, max_workers: int = 5) -> int:
    """
    Fetches RBI article bodies+dates concurrently and saves incrementally,
    same pattern as The Hindu and Indian Express.
    """
    inserted = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_article = {
            executor.submit(fetch_rbi_article_details, a["url"]): a
            for a in articles
        }

        for future in as_completed(future_to_article):
            article = future_to_article[future]
            try:
                details = future.result()
                article["body"] = details["body"]
                article["published_date"] = details["published_date"]
            except Exception as e:
                logger.error(f"[RBI] Body fetch failed for {article['url']}: {e}")
                article["body"] = ""

            inserted += save_articles(db, [article])

    return inserted

if __name__ == "__main__":
    from backend.database.connection import init_db
    init_db()
    run_collection()
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from backend.config import settings
from backend.pipeline.collector import run_collection

logger = logging.getLogger("scheduler")
_scheduler = BackgroundScheduler()

def start_scheduler():
    if _scheduler.running:
        return _scheduler
    _scheduler.add_job(
        run_collection,
        trigger="interval",
        hours=settings.COLLECTION_INTERVAL_HOURS,
        id="news_collection_job",
        replace_existing=True,
    )
    _scheduler.start()
    logger.info(f"Scheduler started — every {settings.COLLECTION_INTERVAL_HOURS}h")
    return _scheduler

def stop_scheduler():
    if _scheduler.running:
        _scheduler.shutdown(wait=False)
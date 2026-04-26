from apscheduler.schedulers.background import BackgroundScheduler
from app.utils.news_fetcher import fetch_and_save_tech_news


scheduler = BackgroundScheduler()


def start_scheduler():
    scheduler.add_job(
        fetch_and_save_tech_news,
        "interval",
        weeks=1,
        id="weekly_news_fetch",
        replace_existing=True
    )
    scheduler.start()
    print("Scheduler started: fetching tech news every week")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
        print("Scheduler stopped")
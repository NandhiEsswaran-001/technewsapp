import os
import requests
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import News


GNEWS_API_KEY = os.getenv("GNEWS_API_KEY", "")
GNEWS_BASE_URL = "https://gnews.io/api/v4/top-headlines"


def fetch_tech_news():
    if not GNEWS_API_KEY:
        print("GNEWS_API_KEY not set! Set GNEWS_API_KEY environment variable.")
        return []
    
    try:
        params = {
            "topic": "technology",
            "lang": "en",
            "max": 10,
            "apikey": GNEWS_API_KEY
        }
        response = requests.get(GNEWS_BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("articles", [])
    except Exception as e:
        print(f"Error fetching news: {e}")
        return []


def save_news_to_db(articles: list[dict]):
    db: Session = SessionLocal()
    saved_count = 0
    try:
        for article in articles:
            url = article.get("url")
            existing = db.query(News).filter(News.url == url).first()
            if existing:
                continue

            published_at_str = article.get("publishedAt")
            published_at = None
            if published_at_str:
                try:
                    published_at = datetime.fromisoformat(published_at_str.replace("Z", "+00:00"))
                except:
                    published_at = datetime.utcnow()

            source_name = article.get("source", {}).get("name", "Unknown")

            new_news = News(
                title=article.get("title", ""),
                description=article.get("description", ""),
                url=url,
                image=article.get("image", ""),
                source=source_name,
                published_at=published_at
            )
            db.add(new_news)
            saved_count += 1

        db.commit()
        print(f"Saved {saved_count} new articles")
    except Exception as e:
        db.rollback()
        print(f"Error saving news: {e}")
    finally:
        db.close()


def fetch_and_save_tech_news():
    articles = fetch_tech_news()
    if articles:
        save_news_to_db(articles)
    else:
        print("No articles fetched or API error")
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from app.database import get_db
from app.models import News, Comment, User
from app.schemas import NewsCreate, NewsResponse
from app.utils.news_fetcher import fetch_and_save_tech_news
from app.utils.auth import decode_access_token

router = APIRouter(prefix="/news", tags=["news"])

templates = Jinja2Templates(directory="templates")


def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return None
    payload = decode_access_token(token)
    if not payload:
        return None
    email = payload.get("sub")
    if not email:
        return None
    return db.query(User).filter(User.email == email).first()


@router.get("/trending", response_class=HTMLResponse)
def trending_page(request: Request, db: Session = Depends(get_db)):
    current_user = get_current_user(request, db)
    comment_count_subquery = db.query(
        Comment.news_id,
        func.count(Comment.id).label("comment_count")
    ).group_by(Comment.news_id).subquery()
    
    news_items = db.query(
        News,
        func.coalesce(comment_count_subquery.c.comment_count, 0).label("comment_count")
    ).outerjoin(
        comment_count_subquery,
        News.id == comment_count_subquery.c.news_id
    ).all()
    
    scored_news = []
    for news, comment_count in news_items:
        comments_score = comment_count * 2
        hours_since_posted = (datetime.utcnow() - news.published_at).total_seconds() / 3600
        freshness_score = max(0, 100 - (hours_since_posted * 2))
        score = comments_score + freshness_score
        scored_news.append((news, score))
    
    scored_news.sort(key=lambda x: x[1], reverse=True)
    
    result = []
    for news, score in scored_news[:10]:
        result.append({
            "id": news.id,
            "title": news.title,
            "description": news.description,
            "url": news.url,
            "image": news.image,
            "source": news.source,
            "published_at": news.published_at.isoformat() if news.published_at else None,
            "score": score
        })
    
    return templates.TemplateResponse(request, "trending.html", {"news_list": result, "current_user": current_user})


@router.get("/{news_id}")
def news_detail(request: Request, news_id: int, db: Session = Depends(get_db)):
    news = db.query(News).filter(News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="News not found")
    
    current_user = get_current_user(request, db)
    return templates.TemplateResponse(request, "news_detail.html", {"news": news, "current_user": current_user})


@router.post("/", response_model=NewsResponse)
def create_news(news: NewsCreate, db: Session = Depends(get_db)):
    db_news = News(**news.dict())
    db.add(db_news)
    db.commit()
    db.refresh(db_news)
    return db_news


@router.get("/", response_model=list[NewsResponse])
def list_news(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(News).order_by(News.published_at.desc()).offset(skip).limit(limit).all()


@router.post("/fetch")
def trigger_fetch_news():
    fetch_and_save_tech_news()
    return {"message": "News fetch triggered"}


@router.get("/trending")
def get_trending_news(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    comment_count_subquery = db.query(
        Comment.news_id,
        func.count(Comment.id).label("comment_count")
    ).group_by(Comment.news_id).subquery()
    
    news_items = db.query(
        News,
        func.coalesce(comment_count_subquery.c.comment_count, 0).label("comment_count")
    ).outerjoin(
        comment_count_subquery,
        News.id == comment_count_subquery.c.news_id
    ).all()
    
    scored_news = []
    for news, comment_count in news_items:
        comments_score = comment_count * 2
        hours_since_posted = (datetime.utcnow() - news.published_at).total_seconds() / 3600
        freshness_score = max(0, 100 - (hours_since_posted * 2))
        score = comments_score + freshness_score
        scored_news.append((news, score))
    
    scored_news.sort(key=lambda x: x[1], reverse=True)
    
    result = []
    for news, score in scored_news[skip:skip+limit]:
        result.append({
            "id": news.id,
            "title": news.title,
            "description": news.description,
            "url": news.url,
            "image": news.image,
            "source": news.source,
            "published_at": news.published_at.isoformat() if news.published_at else None
        })
    return result
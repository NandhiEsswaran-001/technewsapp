from jinja2 import Environment, FileSystemLoader

_custom_env = None

def _get_jinja_env():
    global _custom_env
    if _custom_env is None:
        _custom_env = Environment(loader=FileSystemLoader("templates"), auto_reload=False)
    return _custom_env

from contextlib import asynccontextmanager

from jinja2 import Environment, FileSystemLoader

_custom_env = None

def _get_jinja_env():
    global _custom_env
    if _custom_env is None:
        _custom_env = Environment(loader=FileSystemLoader("templates"), auto_reload=False)
    return _custom_env

from contextlib import asynccontextmanager

from jinja2 import Environment, FileSystemLoader

_custom_env = None

def _get_jinja_env():
    global _custom_env
    if _custom_env is None:
        _custom_env = Environment(loader=FileSystemLoader("templates"), auto_reload=False)
    return _custom_env

from contextlib import asynccontextmanager

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Request, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models import News, Comment, User
from app.routes import user, news, comment
from app.utils.scheduler import start_scheduler, stop_scheduler
from app.utils.auth import decode_access_token, verify_password, create_access_token, hash_password

Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="TechNews", version="1.0.0", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.exception_handler(404)
async def custom_404_handler(request: Request, exc: HTTPException):
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>404 - Page Not Found</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-dark-950 text-dark-100 min-h-screen">
        <nav class="border-b border-dark-800 bg-dark-900/50 backdrop-blur-sm sticky top-0 z-50">
            <div class="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
                <a href="/" class="text-2xl font-bold text-white tracking-tight">TechNews</a>
            </div>
        </nav>
        <main class="max-w-6xl mx-auto px-4 py-8">
            <div class="flex flex-col items-center justify-center min-h-[60vh] text-center">
                <h1 class="text-8xl font-bold text-teal-500 mb-4">404</h1>
                <h2 class="text-2xl font-semibold text-white mb-4">Page Not Found</h2>
                <p class="text-dark-400 mb-8 max-w-md">
                    Sorry, the page you're looking for doesn't not exist or has been moved.
                </p>
                <a href="/" class="bg-teal-500 text-dark-950 px-6 py-3 rounded-lg font-medium hover:bg-teal-400 transition-colors">
                    Go Home
                </a>
            </div>
        </main>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=404)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>404 - Page Not Found</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-dark-950 text-dark-100 min-h-screen">
        <nav class="border-b border-dark-800 bg-dark-900/50 backdrop-blur-sm sticky top-0 z-50">
            <div class="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
                <a href="/" class="text-2xl font-bold text-white tracking-tight">TechNews</a>
            </div>
        </nav>
        <main class="max-w-6xl mx-auto px-4 py-8">
            <div class="flex flex-col items-center justify-center min-h-[60vh] text-center">
                <h1 class="text-8xl font-bold text-teal-500 mb-4">404</h1>
                <h2 class="text-2xl font-semibold text-white mb-4">Page Not Found</h2>
                <p class="text-dark-400 mb-8 max-w-md">
                    Sorry, the page you're looking for doesn't exist or has been moved.
                </p>
                <a href="/" class="bg-teal-500 text-dark-950 px-6 py-3 rounded-lg font-medium hover:bg-teal-400 transition-colors">
                    Go Home
                </a>
            </div>
        </main>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=404)

app.include_router(user.router)
app.include_router(news.router)
app.include_router(comment.router)


def get_current_user_from_cookie(request: Request, db: Session = Depends(get_db)):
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


def serialize_news(news_obj):
    return {
        "id": news_obj.id,
        "title": news_obj.title,
        "description": news_obj.description,
        "url": news_obj.url,
        "image": news_obj.image,
        "source": news_obj.source,
        "published_at": news_obj.published_at.isoformat() if news_obj.published_at else "",
    }


@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    news_list = db.query(News).order_by(News.published_at.desc()).limit(20).all()
    news_data = [serialize_news(n) for n in news_list]
    current_user = get_current_user_from_cookie(request, db)
    return templates.TemplateResponse(request, "index.html", {"news_list": news_data, "current_user": current_user})


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
def catch_all(path: str, request: Request):
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>404 - Page Not Found</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-dark-950 text-dark-100 min-h-screen">
        <nav class="border-b border-dark-800 bg-dark-900/50 backdrop-blur-sm sticky top-0 z-50">
            <div class="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
                <a href="/" class="text-2xl font-bold text-white tracking-tight">TechNews</a>
            </div>
        </nav>
        <main class="max-w-6xl mx-auto px-4 py-8">
            <div class="flex flex-col items-center justify-center min-h-[60vh] text-center">
                <h1 class="text-8xl font-bold text-teal-500 mb-4">404</h1>
                <h2 class="text-2xl font-semibold text-white mb-4">Page Not Found</h2>
                <p class="text-dark-400 mb-8 max-w-md">
                    Sorry, the page you're looking for doesn't exist or has been moved.
                </p>
                <a href="/" class="bg-teal-500 text-dark-950 px-6 py-3 rounded-lg font-medium hover:bg-teal-400 transition-colors">
                    Go Home
                </a>
            </div>
        </main>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=404)
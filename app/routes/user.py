from fastapi import APIRouter, Depends, HTTPException, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Comment
from app.utils.auth import hash_password, verify_password, create_access_token, decode_access_token

router = APIRouter(prefix="/users", tags=["users"])
templates = Jinja2Templates(directory="templates")


def get_user_from_cookie(request: Request, db: Session = Depends(get_db)):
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


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, error: str = None):
    return templates.TemplateResponse(request, "login.html", {"error": error, "current_user": None})


@router.post("/login", response_class=HTMLResponse)
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == username).first()
    if not user or not verify_password(password, user.password):
        return templates.TemplateResponse(request, "login.html", {"error": "Incorrect email or password", "current_user": None})
    
    access_token = create_access_token(data={"sub": user.email})
    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(key="access_token", value=access_token, httponly=True, max_age=3600)
    return response


@router.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request, error: str = None):
    return templates.TemplateResponse(request, "signup.html", {"error": error, "current_user": None})


@router.post("/signup", response_class=HTMLResponse)
def signup(request: Request, email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == email).first()
    if db_user:
        return templates.TemplateResponse(request, "signup.html", {"error": "Email already registered", "current_user": None})
    
    hashed_pwd = hash_password(password)
    new_user = User(email=email, password=hashed_pwd)
    db.add(new_user)
    db.commit()
    
    access_token = create_access_token(data={"sub": email})
    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(key="access_token", value=access_token, httponly=True, max_age=3600)
    return response


@router.get("/logout", response_class=HTMLResponse)
def logout():
    response = RedirectResponse(url="/")
    response.delete_cookie("access_token")
    return response


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/users/login", status_code=302)
    
    payload = decode_access_token(token)
    if not payload:
        return RedirectResponse(url="/users/login", status_code=302)
    
    email = payload.get("sub")
    if not email:
        return RedirectResponse(url="/users/login", status_code=302)
    
    current_user = db.query(User).filter(User.email == email).first()
    if not current_user:
        return RedirectResponse(url="/users/login", status_code=302)
    
    comments_count = db.query(Comment).filter(Comment.user_id == current_user.id).count()
    
    return templates.TemplateResponse(request, "dashboard.html", {
        "current_user": current_user,
        "comments_count": comments_count
    })


@router.post("/dashboard/delete")
def delete_account_form(
    request: Request,
    confirm_email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/users/login", status_code=302)
    
    payload = decode_access_token(token)
    if not payload:
        return RedirectResponse(url="/users/login", status_code=302)
    
    email = payload.get("sub")
    if not email:
        return RedirectResponse(url="/users/login", status_code=302)
    
    current_user = db.query(User).filter(User.email == email).first()
    if not current_user:
        return RedirectResponse(url="/users/login", status_code=302)
    
    if confirm_email != current_user.email:
        return templates.TemplateResponse(request, "dashboard.html", {
            "current_user": current_user,
            "error": "Email confirmation does not match"
        })
    
    if not verify_password(password, current_user.password):
        return templates.TemplateResponse(request, "dashboard.html", {
            "current_user": current_user,
            "error": "Incorrect password"
        })
    
    db.query(Comment).filter(Comment.user_id == current_user.id).delete()
    db.delete(current_user)
    db.commit()
    
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie("access_token")
    return response
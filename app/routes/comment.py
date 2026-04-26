from fastapi import APIRouter, Depends, HTTPException, Request, Form, status
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Comment, User
from app.schemas import CommentCreate, CommentResponse, CommentCreateForm
from app.utils.auth import decode_access_token

router = APIRouter(prefix="/comments", tags=["comments"])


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


def serialize_comment(comment: Comment):
    return {
        "id": comment.id,
        "content": comment.content,
        "user_email": comment.user.email if comment.user else "Anonymous",
        "user_id": comment.user_id,
        "created_at": comment.created_at.isoformat() if comment.created_at else "",
    }


@router.get("/{news_id}", response_class=HTMLResponse)
def get_comments(news_id: int, db: Session = Depends(get_db)):
    comments = db.query(Comment).filter(Comment.news_id == news_id).order_by(Comment.created_at.desc()).all()
    comments_data = [serialize_comment(c) for c in comments]
    
    html = ""
    if not comments_data:
        html = '<p class="text-dark-500 text-center py-8">No comments yet. Be the first to comment!</p>'
    else:
        for comment in comments_data:
            html += f'''
            <div class="bg-dark-900 border border-dark-800 rounded-lg p-4 comment-card" id="comment-{comment['id']}">
                <div class="flex items-center justify-between mb-2">
                    <span class="text-sm font-medium text-white">{comment['user_email']}</span>
                    <span class="text-xs text-dark-500">{comment['created_at']}</span>
                </div>
                <p class="text-dark-300">{comment['content']}</p>
            </div>
            '''
    return html


@router.post("", response_class=HTMLResponse)
def create_comment(
    request: Request,
    content: str = Form(...),
    news_id: int = Form(...),
    db: Session = Depends(get_db)
):
    current_user = get_current_user(request, db)
    if not current_user:
        return '<p class="text-red-400">Please <a href="/users/login" class="underline">login</a> to comment.</p>'
    
    if not content.strip():
        return ''
    
    new_comment = Comment(
        content=content,
        user_id=current_user.id,
        news_id=news_id
    )
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    
    comment_data = serialize_comment(new_comment)
    
    return f'''
    <div class="bg-dark-900 border border-dark-800 rounded-lg p-4 comment-card" id="comment-{comment_data['id']}">
        <div class="flex items-center justify-between mb-2">
            <span class="text-sm font-medium text-white">{comment_data['user_email']}</span>
            <span class="text-xs text-dark-500">{comment_data['created_at']}</span>
        </div>
        <p class="text-dark-300">{comment_data['content']}</p>
    </div>
    '''


@router.delete("/{comment_id}", response_class=HTMLResponse)
def delete_comment(
    request: Request,
    comment_id: int,
    db: Session = Depends(get_db)
):
    current_user = get_current_user(request, db)
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    if comment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this comment")
    
    db.delete(comment)
    db.commit()
    
    return ""
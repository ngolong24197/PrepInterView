# routes/question_routes.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from database import get_db
from schemas import (
    QuestionGenerationRequest, QuestionGenerationResponse,
    QuestionResponse, QuestionSearch
)
from services.auth_service import AuthService
from services.question_service import QuestionService
import crud

router = APIRouter(prefix="/questions", tags=["Questions"])
security = HTTPBearer()


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> str:
    user = AuthService.get_current_user(credentials.credentials, db)
    return user.id


@router.post("/generate", response_model=QuestionGenerationResponse)
async def generate_questions(
    request: QuestionGenerationRequest,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Generate questions for a job description"""
    # Verify JD ownership
    jd = crud.get_job_description(db, request.jd_id)
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    profile = crud.get_profile(db, jd.profile_id)
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return await QuestionService.generate_questions_for_jd(db, request)


@router.get("/jd/{jd_id}", response_model=List[QuestionResponse])
def get_questions_for_jd(
    jd_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get all questions for a job description"""
    jd = crud.get_job_description(db, jd_id)
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    profile = crud.get_profile(db, jd.profile_id)
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return QuestionService.get_questions_for_jd(db, jd_id)


@router.post("/search", response_model=List[QuestionResponse])
def search_questions(
    search: QuestionSearch,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Search questions (public endpoint for reuse)"""
    return crud.search_questions(db, search, skip, limit)


@router.get("/{question_id}", response_model=QuestionResponse)
def get_question(
    question_id: str,
    db: Session = Depends(get_db)
):
    """Get specific question"""
    question = crud.get_question(db, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    return question

# routes/practice_routes.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from database import get_db
from schemas import (
    PracticeSessionCreate, PracticeSessionResponse,
    PracticeHistory, PracticeSessionWithQuestion, ProfileStatistics
)
from services.auth_service import AuthService
from services.practice_service import PracticeService
import crud

router = APIRouter(prefix="/practice", tags=["Practice"])
security = HTTPBearer()


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> str:
    user = AuthService.get_current_user(credentials.credentials, db)
    return user.id


@router.post("/start", response_model=PracticeSessionResponse, status_code=status.HTTP_201_CREATED)
def start_practice(
    session_data: PracticeSessionCreate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Start a new practice session"""
    # Override user_id with authenticated user
    session_data.user_id = user_id
    return PracticeService.start_practice_session(db, session_data)


@router.post("/{session_id}/submit", response_model=PracticeSessionResponse)
async def submit_answer(
    session_id: str,
    user_answer: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Submit answer and get grading"""
    session = crud.get_practice_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return await PracticeService.grade_answer(db, session_id, user_answer)


@router.get("/history", response_model=PracticeHistory)
def get_practice_history(
    skip: int = 0,
    limit: int = 20,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get practice history with statistics"""
    return PracticeService.get_practice_history(db, user_id, skip, limit)


@router.get("/review", response_model=List[PracticeSessionWithQuestion])
def get_questions_to_review(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get questions user got wrong (for review)"""
    return PracticeService.get_questions_to_review(db, user_id)


@router.get("/statistics", response_model=ProfileStatistics)
def get_user_statistics(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get detailed practice statistics"""
    profile = crud.get_current_profile(db, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="No current profile")
    
    stats = crud.get_user_statistics(db, user_id)
    jds = crud.get_job_descriptions_by_profile(db, profile.id)
    
    sessions = crud.get_practice_sessions_by_user(db, user_id, skip=0, limit=1000)
    topics_practiced = {}
    for session in sessions:
        topic = session.question.topic
        topics_practiced[topic] = topics_practiced.get(topic, 0) + 1
    
    total_questions = sum(len(crud.get_questions_for_jd(db, jd.id)) for jd in jds)
    
    return ProfileStatistics(
        profile_id=profile.id,
        total_jds=len(jds),
        total_questions_available=total_questions,
        total_practice_sessions=stats["total_sessions"],
        overall_accuracy=stats["accuracy"],
        average_score=stats["average_score"],
        topics_practiced=topics_practiced
    )


@router.get("/{session_id}", response_model=PracticeSessionResponse)
def get_practice_session(
    session_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get specific practice session"""
    session = crud.get_practice_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return session

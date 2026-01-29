# routes/jd_routes.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from database import get_db
from schemas import (
    JobDescriptionCreate, JobDescriptionUpdate, JobDescriptionResponse,
    JobDescriptionWithQuestions
)
from services.auth_service import AuthService
import crud

router = APIRouter(prefix="/job-descriptions", tags=["Job Descriptions"])
security = HTTPBearer()


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> str:
    user = AuthService.get_current_user(credentials.credentials, db)
    return user.id


@router.post("", response_model=JobDescriptionResponse, status_code=status.HTTP_201_CREATED)
def create_job_description(
    jd_data: JobDescriptionCreate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Create a new job description"""
    # Verify profile ownership
    profile = crud.get_profile(db, jd_data.profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return crud.create_job_description(db, jd_data)


@router.get("/profile/{profile_id}", response_model=List[JobDescriptionResponse])
def get_job_descriptions_by_profile(
    profile_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get all job descriptions for a profile"""
    profile = crud.get_profile(db, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return crud.get_job_descriptions_by_profile(db, profile_id)


@router.get("/{jd_id}", response_model=JobDescriptionWithQuestions)
def get_job_description(
    jd_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get specific job description with questions"""
    jd = crud.get_job_description(db, jd_id)
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    # Check ownership
    profile = crud.get_profile(db, jd.profile_id)
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Get questions
    questions = crud.get_questions_for_jd(db, jd_id)
    
    return {
        **jd.__dict__,
        "questions": questions,
        "question_count": len(questions)
    }


@router.put("/{jd_id}", response_model=JobDescriptionResponse)
def update_job_description(
    jd_id: str,
    jd_update: JobDescriptionUpdate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update job description"""
    jd = crud.get_job_description(db, jd_id)
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    profile = crud.get_profile(db, jd.profile_id)
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return crud.update_job_description(db, jd_id, jd_update)


@router.delete("/{jd_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job_description(
    jd_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Delete job description"""
    jd = crud.get_job_description(db, jd_id)
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    profile = crud.get_profile(db, jd.profile_id)
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    crud.delete_job_description(db, jd_id)
    return None

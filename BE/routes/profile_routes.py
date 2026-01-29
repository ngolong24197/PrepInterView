# routes/profile_routes.py
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from database import get_db
from schemas import ProfileCreate, ProfileUpdate, ProfileResponse, ProfileWithJDs, CVUploadResponse
from services.auth_service import AuthService
from services.profile_service import ProfileService
import crud

router = APIRouter(prefix="/profiles", tags=["Profiles"])
security = HTTPBearer()


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> str:
    """Dependency to get current user ID from token"""
    user = AuthService.get_current_user(credentials.credentials, db)
    return user.id


@router.post("/temp", response_model=ProfileResponse)
def create_temp_profile(db: Session = Depends(get_db)):
    """Create temporary profile for guest users (no authentication required)"""
    return ProfileService.create_temp_profile(db)


@router.post("", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def create_profile(
    profile_data: ProfileCreate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Create a new profile version"""
    return ProfileService.create_profile(user_id, profile_data, db)


@router.get("", response_model=List[ProfileResponse])
def get_my_profiles(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get all profiles for current user"""
    return ProfileService.get_user_profiles(user_id, db)


@router.get("/current", response_model=ProfileResponse)
def get_current_profile(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get current active profile"""
    profile = ProfileService.get_current_profile(user_id, db)
    if not profile:
        raise HTTPException(status_code=404, detail="No current profile found")
    return profile


@router.get("/{profile_id}", response_model=ProfileWithJDs)
def get_profile(
    profile_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get specific profile with job descriptions"""
    profile = crud.get_profile(db, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    # Check ownership
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return profile


@router.put("/{profile_id}", response_model=ProfileResponse)
def update_profile(
    profile_id: str,
    profile_update: ProfileUpdate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update profile"""
    profile = crud.get_profile(db, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return crud.update_profile(db, profile_id, profile_update)


@router.post("/{profile_id}/set-current", response_model=ProfileResponse)
def switch_to_profile(
    profile_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Switch to a different profile version"""
    return ProfileService.switch_profile(user_id, profile_id, db)


@router.post("/{profile_id}/upload-cv", response_model=CVUploadResponse)
async def upload_cv(
    profile_id: str,
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Upload CV and extract skills"""
    profile = crud.get_profile(db, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return await ProfileService.upload_cv(profile_id, file, db)


@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(
    profile_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Delete profile"""
    profile = crud.get_profile(db, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    if profile.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    crud.delete_profile(db, profile_id)
    return None

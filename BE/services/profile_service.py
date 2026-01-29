from typing import Optional, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, UploadFile
import os
from datetime import datetime, timedelta

import crud
from schemas import ProfileCreate, ProfileUpdate, CVUploadResponse
from models import Profile


class ProfileService:
    
    UPLOAD_DIR = "uploads/cvs"
    
    @staticmethod
    def create_profile(user_id: str, profile_data: ProfileCreate, db: Session) -> Profile:
        """Create a new profile version"""
        # Check if user exists
        user = crud.get_user(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Create profile
        profile = crud.create_profile(db, user_id, profile_data)
        
        return profile
    
    @staticmethod
    def get_user_profiles(user_id: str, db: Session) -> List[Profile]:
        """Get all profiles for a user"""
        return crud.get_profiles_by_user(db, user_id, include_temp=False)
    
    @staticmethod
    def get_current_profile(user_id: str, db: Session) -> Optional[Profile]:
        """Get user's current active profile"""
        return crud.get_current_profile(db, user_id)
    
    @staticmethod
    def switch_profile(user_id: str, profile_id: str, db: Session) -> Profile:
        """Switch to a different profile version"""
        profile = crud.set_current_profile(db, user_id, profile_id)
        
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found or doesn't belong to user")
        
        return profile
    
    @staticmethod
    async def upload_cv(profile_id: str, file: UploadFile, db: Session) -> CVUploadResponse:
        """Upload and process CV file"""
        from services.rag_service import RAGService
        
        # Get profile
        profile = crud.get_profile(db, profile_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        
        # Validate file type
        if not file.filename.endswith(('.pdf', '.docx', '.doc')):
            raise HTTPException(status_code=400, detail="Only PDF and DOCX files allowed")
        
        # Save file
        os.makedirs(ProfileService.UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(ProfileService.UPLOAD_DIR, f"{profile_id}_{file.filename}")
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Extract skills using RAG
        skills = RAGService.extract_skills_from_cv(file_path)
        
        # Create vectorstore
        vectorstore_path = RAGService.create_cv_vectorstore(file_path, profile_id)
        
        # Update profile
        crud.update_profile(db, profile_id, ProfileUpdate(
            skills=skills,
            cv_path=file_path,
            cv_vectorstore_path=vectorstore_path
        ))
        
        return CVUploadResponse(
            profile_id=profile_id,
            cv_path=file_path,
            cv_vectorstore_path=vectorstore_path,
            extracted_skills=skills,
            message="CV uploaded and processed successfully"
        )
    
    @staticmethod
    def create_temp_profile(db: Session) -> Profile:
        """Create a temporary profile for guest users"""
        # Create a temp user first (or use a shared temp user)
        from schemas import UserCreate
        from services.auth_service import AuthService
        
        temp_email = f"temp_{datetime.utcnow().timestamp()}@temp.com"
        temp_user = crud.create_user(
            db,
            UserCreate(email=temp_email, password="temp123456"),
            AuthService.hash_password("temp123456")
        )
        
        # Create temp profile
        profile = crud.create_profile(
            db,
            temp_user.id,
            ProfileCreate(is_temp=True)
        )
        
        return profile
    
    @staticmethod
    def cleanup_expired_temp_profiles(db: Session):
        """Clean up expired temporary profiles"""
        expired_profiles = db.query(Profile).filter(
            Profile.is_temp == True,
            Profile.expires_at < datetime.utcnow()
        ).all()
        
        for profile in expired_profiles:
            crud.delete_profile(db, profile.id)
        
        return len(expired_profiles)

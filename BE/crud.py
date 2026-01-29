# crud.py
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_, or_
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

from models import User, Profile, JobDescription, Question, JDQuestion, PracticeSession
from schemas import (
    UserCreate, UserUpdate,
    ProfileCreate, ProfileUpdate,
    JobDescriptionCreate, JobDescriptionUpdate,
    QuestionCreate, QuestionUpdate, QuestionSearch,
    JDQuestionCreate,
    PracticeSessionCreate, PracticeSessionUpdate
)


# ============================================
# USER CRUD
# ============================================

def get_user(db: Session, user_id: str) -> Optional[User]:
    """Get user by ID"""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user: UserCreate, password_hash: str) -> User:
    """Create new user"""
    db_user = User(
        email=user.email,
        password_hash=password_hash
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: str, user_update: UserUpdate, password_hash: Optional[str] = None) -> Optional[User]:
    """Update user"""
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    if user_update.email:
        db_user.email = user_update.email
    if password_hash:
        db_user.password_hash = password_hash
    
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: str) -> bool:
    """Delete user (cascades to profiles, sessions)"""
    db_user = get_user(db, user_id)
    if not db_user:
        return False
    
    db.delete(db_user)
    db.commit()
    return True


# ============================================
# PROFILE CRUD
# ============================================

def get_profile(db: Session, profile_id: str) -> Optional[Profile]:
    """Get profile by ID"""
    return db.query(Profile).filter(Profile.id == profile_id).first()


def get_profiles_by_user(db: Session, user_id: str, include_temp: bool = False) -> List[Profile]:
    """Get all profiles for a user"""
    query = db.query(Profile).filter(Profile.user_id == user_id)
    
    if not include_temp:
        query = query.filter(Profile.is_temp == False)
    
    return query.order_by(Profile.created_at.desc()).all()


def get_current_profile(db: Session, user_id: str) -> Optional[Profile]:
    """Get user's current active profile"""
    return db.query(Profile).filter(
        Profile.user_id == user_id,
        Profile.is_current == True
    ).first()


def create_profile(db: Session, user_id: str, profile: ProfileCreate) -> Profile:
    """Create new profile"""
    # Get existing profiles to determine version
    existing = get_profiles_by_user(db, user_id, include_temp=True)
    version = f"v{len(existing) + 1}"
    
    # If this is the first profile, set as current
    is_current = len(existing) == 0
    
    db_profile = Profile(
        user_id=user_id,
        name=profile.name,
        email=profile.email,
        phone=profile.phone,
        level=profile.level,
        skills=profile.skills,
        version=version,
        is_temp=profile.is_temp,
        is_current=is_current,
        expires_at=datetime.utcnow() + timedelta(hours=24) if profile.is_temp else None
    )
    
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return db_profile


def update_profile(db: Session, profile_id: str, profile_update: ProfileUpdate) -> Optional[Profile]:
    """Update profile"""
    db_profile = get_profile(db, profile_id)
    if not db_profile:
        return None
    
    update_data = profile_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_profile, key, value)
    
    db.commit()
    db.refresh(db_profile)
    return db_profile


def set_current_profile(db: Session, user_id: str, profile_id: str) -> Optional[Profile]:
    """Set a profile as current (unset others)"""
    # Unset all current profiles for this user
    db.query(Profile).filter(Profile.user_id == user_id).update({"is_current": False})
    
    # Set the specified profile as current
    db_profile = get_profile(db, profile_id)
    if db_profile and db_profile.user_id == user_id:
        db_profile.is_current = True
        db.commit()
        db.refresh(db_profile)
        return db_profile
    
    return None


def delete_profile(db: Session, profile_id: str) -> bool:
    """Delete profile (cascades to job_descriptions)"""
    db_profile = get_profile(db, profile_id)
    if not db_profile:
        return False
    
    db.delete(db_profile)
    db.commit()
    return True


# ============================================
# JOB DESCRIPTION CRUD
# ============================================

def get_job_description(db: Session, jd_id: str) -> Optional[JobDescription]:
    """Get job description by ID"""
    return db.query(JobDescription).filter(JobDescription.id == jd_id).first()


def get_job_descriptions_by_profile(db: Session, profile_id: str) -> List[JobDescription]:
    """Get all job descriptions for a profile"""
    return db.query(JobDescription).filter(
        JobDescription.profile_id == profile_id
    ).order_by(JobDescription.created_at.desc()).all()


def create_job_description(db: Session, jd: JobDescriptionCreate) -> JobDescription:
    """Create new job description"""
    db_jd = JobDescription(
        profile_id=jd.profile_id,
        title=jd.title,
        company=jd.company,
        jd_text=jd.jd_text
    )
    db.add(db_jd)
    db.commit()
    db.refresh(db_jd)
    return db_jd


def update_job_description(db: Session, jd_id: str, jd_update: JobDescriptionUpdate) -> Optional[JobDescription]:
    """Update job description"""
    db_jd = get_job_description(db, jd_id)
    if not db_jd:
        return None
    
    update_data = jd_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_jd, key, value)
    
    db.commit()
    db.refresh(db_jd)
    return db_jd


def delete_job_description(db: Session, jd_id: str) -> bool:
    """Delete job description (cascades to jd_questions)"""
    db_jd = get_job_description(db, jd_id)
    if not db_jd:
        return False
    
    db.delete(db_jd)
    db.commit()
    return True


# ============================================
# QUESTION CRUD
# ============================================

def get_question(db: Session, question_id: str) -> Optional[Question]:
    """Get question by ID"""
    return db.query(Question).filter(Question.id == question_id).first()


def get_question_by_hash(db: Session, question_hash: str) -> Optional[Question]:
    """Get question by hash (for deduplication)"""
    return db.query(Question).filter(Question.question_hash == question_hash).first()


def search_questions(db: Session, search: QuestionSearch, skip: int = 0, limit: int = 20) -> List[Question]:
    """Search questions with filters"""
    query = db.query(Question)
    
    if search.topic:
        query = query.filter(Question.topic == search.topic)
    
    if search.difficulty:
        query = query.filter(Question.difficulty == search.difficulty)
    
    if search.skill_tags:
        query = query.filter(Question.skill_tags.contains(search.skill_tags))
    
    if search.min_reuse_count is not None:
        query = query.filter(Question.reuse_count >= search.min_reuse_count)
    
    if not search.include_deleted:
        query = query.filter(Question.is_deleted == False)
    
    return query.order_by(Question.reuse_count.desc()).offset(skip).limit(limit).all()


def create_question(db: Session, question: QuestionCreate) -> Question:
    """Create new question"""
    db_question = Question(
        question_json=question.question_json,
        topic=question.topic,
        difficulty=question.difficulty,
        skill_tags=question.skill_tags,
        question_hash=question.question_hash
    )
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question


def update_question(db: Session, question_id: str, question_update: QuestionUpdate) -> Optional[Question]:
    """Update question"""
    db_question = get_question(db, question_id)
    if not db_question:
        return None
    
    update_data = question_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_question, key, value)
    
    if question_update.is_deleted:
        db_question.deleted_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_question)
    return db_question


def increment_question_reuse(db: Session, question_id: str) -> Optional[Question]:
    """Increment question reuse count"""
    db_question = get_question(db, question_id)
    if not db_question:
        return None
    
    db_question.reuse_count += 1
    db_question.last_used_at = datetime.utcnow()
    db.commit()
    db.refresh(db_question)
    return db_question


# ============================================
# JD_QUESTION CRUD (Junction table)
# ============================================

def link_question_to_jd(db: Session, jd_question: JDQuestionCreate) -> JDQuestion:
    """Link a question to a job description"""
    db_link = JDQuestion(
        jd_id=jd_question.jd_id,
        question_id=jd_question.question_id,
        order_index=jd_question.order_index
    )
    db.add(db_link)
    db.commit()
    db.refresh(db_link)
    
    # Increment question reuse count
    increment_question_reuse(db, jd_question.question_id)
    
    return db_link


def get_questions_for_jd(db: Session, jd_id: str) -> List[Question]:
    """Get all questions for a job description (ordered)"""
    return db.query(Question).join(JDQuestion).filter(
        JDQuestion.jd_id == jd_id
    ).order_by(JDQuestion.order_index).all()


def unlink_question_from_jd(db: Session, jd_id: str, question_id: str) -> bool:
    """Remove question link from JD"""
    db_link = db.query(JDQuestion).filter(
        JDQuestion.jd_id == jd_id,
        JDQuestion.question_id == question_id
    ).first()
    
    if not db_link:
        return False
    
    db.delete(db_link)
    db.commit()
    return True


# ============================================
# PRACTICE SESSION CRUD
# ============================================

def get_practice_session(db: Session, session_id: str) -> Optional[PracticeSession]:
    """Get practice session by ID"""
    return db.query(PracticeSession).filter(PracticeSession.id == session_id).first()


def get_practice_sessions_by_user(
    db: Session, 
    user_id: str, 
    skip: int = 0, 
    limit: int = 20
) -> List[PracticeSession]:
    """Get practice sessions for a user"""
    return db.query(PracticeSession).options(
        joinedload(PracticeSession.question)
    ).filter(
        PracticeSession.user_id == user_id
    ).order_by(
        PracticeSession.created_at.desc()
    ).offset(skip).limit(limit).all()


def create_practice_session(db: Session, session: PracticeSessionCreate) -> PracticeSession:
    """Create new practice session"""
    db_session = PracticeSession(
        user_id=session.user_id,
        question_id=session.question_id,
        jd_id=session.jd_id,
        mode=session.mode,
        user_answer=session.user_answer
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session


def update_practice_session(
    db: Session, 
    session_id: str, 
    session_update: PracticeSessionUpdate
) -> Optional[PracticeSession]:
    """Update practice session (typically after grading)"""
    db_session = get_practice_session(db, session_id)
    if not db_session:
        return None
    
    update_data = session_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_session, key, value)
    
    db.commit()
    db.refresh(db_session)
    return db_session


def get_user_statistics(db: Session, user_id: str) -> Dict[str, Any]:
    """Get user's practice statistics"""
    total = db.query(PracticeSession).filter(PracticeSession.user_id == user_id).count()
    
    correct = db.query(PracticeSession).filter(
        PracticeSession.user_id == user_id,
        PracticeSession.is_correct == True
    ).count()
    
    avg_score = db.query(func.avg(PracticeSession.score)).filter(
        PracticeSession.user_id == user_id
    ).scalar() or 0
    
    return {
        "total_sessions": total,
        "correct_answers": correct,
        "wrong_answers": total - correct,
        "accuracy": (correct / total * 100) if total > 0 else 0,
        "average_score": round(avg_score, 2)
    }

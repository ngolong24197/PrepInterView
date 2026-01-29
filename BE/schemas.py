# schemas.py
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime


# ============================================
# USER SCHEMAS
# ============================================

class UserCreate(BaseModel):
    """Schema for creating a new user"""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")


class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for user data in responses"""
    id: str
    email: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    """Schema for updating user data"""
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=8)


# ============================================
# PROFILE SCHEMAS
# ============================================

class ProfileCreate(BaseModel):
    """Schema for creating a new profile"""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    level: Optional[str] = Field(None, description="Junior, Mid, Senior")
    skills: Optional[Dict[str, int]] = None  # {"React": 4, "Python": 5}
    is_temp: bool = False


class ProfileUpdate(BaseModel):
    """Schema for updating profile"""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    level: Optional[str] = None
    skills: Optional[Dict[str, int]] = None
    is_current: Optional[bool] = None


class ProfileResponse(BaseModel):
    """Schema for profile data in responses"""
    id: str
    user_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    version: Optional[str] = None
    cv_path: Optional[str] = None
    cv_vectorstore_path: Optional[str] = None
    skills: Optional[Dict[str, int]] = None
    level: Optional[str] = None
    is_temp: bool
    expires_at: Optional[datetime] = None
    is_current: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================
# JOB DESCRIPTION SCHEMAS
# ============================================

class JobDescriptionCreate(BaseModel):
    """Schema for creating a job description"""
    profile_id: str
    title: Optional[str] = None
    company: Optional[str] = None
    jd_text: str = Field(..., min_length=10, description="Job description text")


class JobDescriptionUpdate(BaseModel):
    """Schema for updating job description"""
    title: Optional[str] = None
    company: Optional[str] = None
    jd_text: Optional[str] = None


class JobDescriptionResponse(BaseModel):
    """Schema for job description in responses"""
    id: str
    profile_id: str
    title: Optional[str] = None
    company: Optional[str] = None
    jd_text: str
    jd_path: Optional[str] = None
    jd_vectorstore_path: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================
# QUESTION SCHEMAS
# ============================================

class QuestionCreate(BaseModel):
    """Schema for creating a question"""
    question_json: Dict[str, Any] = Field(..., description="Full question content as JSON")
    topic: str = Field(..., min_length=1)
    difficulty: str = Field(..., description="Easy, Medium, Hard")
    skill_tags: Optional[str] = None  # "java,rest-api,microservices"
    question_hash: str = Field(..., description="Unique hash for deduplication")


class QuestionUpdate(BaseModel):
    """Schema for updating a question"""
    question_json: Optional[Dict[str, Any]] = None
    topic: Optional[str] = None
    difficulty: Optional[str] = None
    skill_tags: Optional[str] = None
    is_deleted: Optional[bool] = None


class QuestionResponse(BaseModel):
    """Schema for question in responses"""
    id: str
    question_json: Dict[str, Any]
    topic: str
    difficulty: str
    skill_tags: Optional[str] = None
    question_hash: str
    reuse_count: int
    last_used_at: Optional[datetime] = None
    is_deleted: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class QuestionSearch(BaseModel):
    """Schema for searching questions"""
    topic: Optional[str] = None
    difficulty: Optional[str] = None
    skill_tags: Optional[str] = None
    min_reuse_count: Optional[int] = None
    include_deleted: bool = False


# ============================================
# JD_QUESTION SCHEMAS (Junction table)
# ============================================

class JDQuestionCreate(BaseModel):
    """Schema for linking a question to a JD"""
    jd_id: str
    question_id: str
    order_index: Optional[int] = None


class JDQuestionResponse(BaseModel):
    """Schema for JD-Question link in responses"""
    id: str
    jd_id: str
    question_id: str
    order_index: Optional[int] = None
    added_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================
# PRACTICE SESSION SCHEMAS
# ============================================

class PracticeSessionCreate(BaseModel):
    """Schema for creating a practice session"""
    user_id: Optional[str] = None  # Nullable for temp users
    question_id: str
    jd_id: Optional[str] = None
    mode: str = Field(..., description="practice, mock_test")
    user_answer: Optional[str] = None


class PracticeSessionUpdate(BaseModel):
    """Schema for updating practice session (after grading)"""
    is_correct: Optional[bool] = None
    score: Optional[int] = Field(None, ge=0, le=100)
    feedback: Optional[str] = None


class PracticeSessionResponse(BaseModel):
    """Schema for practice session in responses"""
    id: str
    user_id: Optional[str] = None
    question_id: str
    jd_id: Optional[str] = None
    mode: str
    user_answer: Optional[str] = None
    is_correct: Optional[bool] = None
    score: Optional[int] = None
    feedback: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class PracticeSessionWithQuestion(PracticeSessionResponse):
    """Practice session with full question data"""
    question: QuestionResponse


# ============================================
# NESTED SCHEMAS (For complex responses)
# ============================================

class ProfileWithJDs(ProfileResponse):
    """Profile with all job descriptions"""
    job_descriptions: List[JobDescriptionResponse] = []


class JobDescriptionWithQuestions(JobDescriptionResponse):
    """Job description with all questions"""
    questions: List[QuestionResponse] = []
    question_count: int = 0


class UserWithProfiles(UserResponse):
    """User with all profiles"""
    profiles: List[ProfileResponse] = []
    current_profile: Optional[ProfileResponse] = None


class PracticeHistory(BaseModel):
    """User's practice history summary"""
    total_sessions: int
    correct_answers: int
    wrong_answers: int
    accuracy: float
    average_score: float
    sessions: List[PracticeSessionWithQuestion] = []



# ============================================
# FILE UPLOAD SCHEMAS
# ============================================

class CVUploadResponse(BaseModel):
    """Response after CV upload"""
    profile_id: str
    cv_path: str
    cv_vectorstore_path: Optional[str] = None
    extracted_skills: Optional[Dict[str, int]] = None
    message: str


class JDUploadResponse(BaseModel):
    """Response after JD upload"""
    jd_id: str
    jd_path: str
    jd_vectorstore_path: Optional[str] = None
    extracted_topics: Optional[List[str]] = None
    message: str


# ============================================
# AUTH SCHEMAS
# ============================================

class Token(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600


class TokenData(BaseModel):
    """Data stored in JWT token"""
    user_id: str
    email: str


# ============================================
# QUESTION GENERATION SCHEMAS
# ============================================

class QuestionGenerationRequest(BaseModel):
    """Request to generate questions for a JD"""
    jd_id: str
    num_questions: int = Field(10, ge=1, le=50)
    difficulty_distribution: Optional[Dict[str, int]] = None


class QuestionGenerationResponse(BaseModel):
    """Response after generating questions"""
    jd_id: str
    total_generated: int
    reused_count: int
    newly_created: int
    questions: List[QuestionResponse] = []


# ============================================
# PAGINATION SCHEMAS
# ============================================

class PaginationParams(BaseModel):
    """Query parameters for pagination"""
    skip: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=100)


class PaginatedProfiles(BaseModel):
    """Paginated profiles response"""
    total: int
    skip: int
    limit: int
    items: List[ProfileResponse] = []


class PaginatedSessions(BaseModel):
    """Paginated practice sessions"""
    total: int
    skip: int
    limit: int
    items: List[PracticeSessionWithQuestion] = []


# ============================================
# STATISTICS SCHEMAS
# ============================================

class QuestionStatistics(BaseModel):
    """Statistics for a specific question"""
    question_id: str
    times_practiced: int
    correct_rate: float
    average_score: float


class ProfileStatistics(BaseModel):
    """Statistics for user's profile"""
    profile_id: str
    total_jds: int
    total_questions_available: int
    total_practice_sessions: int
    overall_accuracy: float
    average_score: float
    topics_practiced: Dict[str, int]


# ============================================
# ERROR SCHEMAS
# ============================================

class ErrorResponse(BaseModel):
    """Standard error response"""
    detail: str
    error_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
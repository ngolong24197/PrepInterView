from sqlalchemy import Column, String, Text, Boolean, Integer, DateTime, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid
from database import Base


# Base = declarative_base()


def generate_uuid():
    return str(uuid.uuid4())


# ============================================
# USER TABLE
# ============================================
class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    profiles = relationship("Profile", back_populates="user", cascade="all, delete-orphan")
    practice_sessions = relationship("PracticeSession", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id[:8]}, email={self.email})>"


# ============================================
# PROFILE TABLE
# ============================================
class Profile(Base):
    __tablename__ = "profiles"
    __table_args__ = (
        Index('ix_profile_user_current', 'user_id', 'is_current'),  # Fast lookup of current profile
    )
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Basic info
    name = Column(String)
    email = Column(String)
    phone = Column(String)
    version = Column(String)  # "v1", "v2", "v3"
    
    # CV data
    cv_path = Column(String)
    cv_vectorstore_path = Column(String)
    skills = Column(JSON)  # {"React": 4, "Python": 5}
    level = Column(String)  # "Junior", "Mid", "Senior"
    
    # Temp profile handling
    is_temp = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=True)
    is_current = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="profiles")
    job_descriptions = relationship("JobDescription", back_populates="profile", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Profile(id={self.id[:8]}, name={self.name}, version={self.version})>"


# ============================================
# JOB DESCRIPTION TABLE
# ============================================
class JobDescription(Base):
    __tablename__ = "job_descriptions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    profile_id = Column(String, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    
    title = Column(String)
    company = Column(String)
    jd_text = Column(Text, nullable=False)
    jd_path = Column(String)
    jd_vectorstore_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    profile = relationship("Profile", back_populates="job_descriptions")
    jd_questions = relationship("JDQuestion", back_populates="job_description", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<JobDescription(id={self.id[:8]}, title={self.title}, company={self.company})>"


# ============================================
# QUESTION TABLE (Reusable pool - Single source of truth)
# ============================================
class Question(Base):
    __tablename__ = "questions"
    __table_args__ = (
        Index('ix_question_topic_difficulty', 'topic', 'difficulty'),  # Fast question matching
        Index('ix_question_reuse_count', 'reuse_count'),  # Popular questions first
    )
    
    id = Column(String, primary_key=True, default=generate_uuid)
    question_json = Column(JSON, nullable=False)  # Full question content
    
    # Matching/search fields
    topic = Column(String, index=True)  # "Spring Boot", "React"
    difficulty = Column(String, index=True)  # "Easy", "Medium", "Hard"
    skill_tags = Column(String, index=True)  # "java,rest-api,microservices"
    question_hash = Column(String, unique=True, index=True)  # Deduplication key
    
    # Tracking
    reuse_count = Column(Integer, default=0)
    last_used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Soft delete (optional - keeps history when "deleting" questions)
    is_deleted = Column(Boolean, default=False)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    jd_questions = relationship("JDQuestion", back_populates="question", cascade="all, delete-orphan")
    practice_sessions = relationship("PracticeSession", back_populates="question")  # NO cascade delete
    
    def __repr__(self):
        return f"<Question(id={self.id[:8]}, topic={self.topic}, difficulty={self.difficulty}, reuse={self.reuse_count})>"


# ============================================
# JD_QUESTIONS TABLE (Junction: Many-to-Many Link Table)
# ============================================
class JDQuestion(Base):
    __tablename__ = "jd_questions"
    __table_args__ = (
        Index('ix_jd_question_composite', 'jd_id', 'question_id'),  # Fast lookups
    )
    
    id = Column(String, primary_key=True, default=generate_uuid)
    jd_id = Column(String, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False)
    question_id = Column(String, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    
    order_index = Column(Integer)  # Order in test (1, 2, 3...)
    added_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    job_description = relationship("JobDescription", back_populates="jd_questions")
    question = relationship("Question", back_populates="jd_questions")
    
    def __repr__(self):
        return f"<JDQuestion(jd_id={self.jd_id[:8]}, question_id={self.question_id[:8]}, order={self.order_index})>"


# ============================================
# PRACTICE SESSION TABLE
# ============================================
class PracticeSession(Base):
    __tablename__ = "practice_sessions"
    __table_args__ = (
        Index('ix_session_user_created', 'user_id', 'created_at'),  # User practice history
        Index('ix_session_question', 'question_id'),  # Question analytics
    )
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)  # Delete with user
    question_id = Column(String, ForeignKey("questions.id", ondelete="RESTRICT"), nullable=False)  # Protect questions
    jd_id = Column(String, ForeignKey("job_descriptions.id", ondelete="SET NULL"), nullable=True)  # Track context
    
    mode = Column(String)  # "practice", "mock_test"
    user_answer = Column(Text)
    is_correct = Column(Boolean)
    score = Column(Integer)
    feedback = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="practice_sessions")
    question = relationship("Question", back_populates="practice_sessions")
    
    def __repr__(self):
        return f"<PracticeSession(id={self.id[:8]}, mode={self.mode}, score={self.score}, correct={self.is_correct})>"

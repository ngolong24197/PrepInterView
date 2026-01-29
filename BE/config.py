# BE/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # Environment
    ENVIRONMENT: str = "development"
    
    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    
    # File Uploads
    UPLOAD_DIR_CV: str = "uploads/cvs"
    UPLOAD_DIR_JD: str = "uploads/jds"
    VECTORSTORE_DIR: str = "vectorstores"
    
    # API Configuration
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "PrepInterview API"
    
    # ============================================
    # AI Configuration (Added for RAG integration)
    # ============================================
    
    # LLM Provider: "ollama" or "huggingface"
    LLM_PROVIDER: str = "ollama"
    
    # Ollama Settings
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5-coder:7b"
    
    # HuggingFace Settings (Optional)
    HUGGINGFACE_API_KEY: Optional[str] = None
    HUGGINGFACE_MODEL: str = "Qwen/Qwen2.5-Coder-7B-Instruct"
    
    # Embedding Model (Local)
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Vector Store Settings
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    CHROMA_COLLECTION_NAME: str = "interview_prep"
    
    # Generation Parameters
    TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 2000
    TOP_P: float = 0.9
    
    # RAG Parameters
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RETRIEVAL: int = 5
    
    class Config:
        env_file = ".env.local"
        case_sensitive = True
        extra = "ignore" 

@lru_cache()
def get_settings():
    return Settings()

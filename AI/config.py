"""
Configuration for AI module - Ollama settings and model parameters
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path


def get_env_file():
    """Determine which .env file to use based on environment"""
    env = os.getenv("ENV", "local") 
    
    be_folder = Path(__file__).parent.parent / "BE"
    
    env_files = {
        "local": be_folder / ".env.local",
        "production": be_folder / ".env.production",
        "example": be_folder / ".env.example"
    }
    
    env_file = env_files.get(env, be_folder / ".env.local")
    
    return str(env_file) if env_file.exists() else None


class AIConfig(BaseSettings):
    """AI Module Configuration"""
    
    # LLM Provider: "ollama" or "huggingface"
    LLM_PROVIDER: str = "ollama"  
    
    # Ollama Settings
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5-coder:7b"
    
    # HuggingFace Settings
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
        env_file = get_env_file()
        case_sensitive = True
        extra = "ignore" 


# Global config instance
ai_config = AIConfig()

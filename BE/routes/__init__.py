# routes/__init__.py
from .auth_routes import router as auth_router
from .profile_routes import router as profile_router
from .jd_routes import router as jd_router
from .question_routes import router as question_router
from .practice_routes import router as practice_router

__all__ = [
    "auth_router",
    "profile_router",
    "jd_router",
    "question_router",
    "practice_router"
]

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException

import crud
from schemas import (
    PracticeSessionCreate, PracticeSessionUpdate,
    PracticeHistory, PracticeSessionWithQuestion
)
from models import PracticeSession


class PracticeService:
    
    @staticmethod
    def start_practice_session(
        db: Session,
        session_data: PracticeSessionCreate
    ) -> PracticeSession:
        """Start a new practice session"""
        # Verify question exists
        question = crud.get_question(db, session_data.question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Create session
        session = crud.create_practice_session(db, session_data)
        return session
    
    @staticmethod
    async def grade_answer(
        db: Session,
        session_id: str,
        user_answer: str
    ) -> PracticeSession:
        """Grade a practice session answer using AI"""
        from services.rag_service import RAGService
        
        # Get session
        session = crud.get_practice_session(db, session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get question
        question = crud.get_question(db, session.question_id)
        
        # Grade using RAG/LLM
        grading_result = await RAGService.grade_answer(
            question_json=question.question_json,
            user_answer=user_answer
        )
        
        # Update session
        updated_session = crud.update_practice_session(
            db,
            session_id,
            PracticeSessionUpdate(
                is_correct=grading_result["is_correct"],
                score=grading_result["score"],
                feedback=grading_result["feedback"]
            )
        )
        
        return updated_session
    
    @staticmethod
    def get_practice_history(
        db: Session,
        user_id: str,
        skip: int = 0,
        limit: int = 20
    ) -> PracticeHistory:
        """Get user's practice history with statistics"""
        # Get sessions
        sessions = crud.get_practice_sessions_by_user(db, user_id, skip, limit)
        
        # Get statistics
        stats = crud.get_user_statistics(db, user_id)
        
        return PracticeHistory(
            total_sessions=stats["total_sessions"],
            correct_answers=stats["correct_answers"],
            wrong_answers=stats["wrong_answers"],
            accuracy=stats["accuracy"],
            average_score=stats["average_score"],
            sessions=sessions
        )
    
    @staticmethod
    def get_questions_to_review(db: Session, user_id: str) -> List[PracticeSession]:
        """Get questions user got wrong (for review)"""
        return db.query(PracticeSession).filter(
            PracticeSession.user_id == user_id,
            PracticeSession.is_correct == False
        ).order_by(PracticeSession.created_at.desc()).limit(20).all()

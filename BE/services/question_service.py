from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
import hashlib
import json

import crud
from schemas import (
    QuestionCreate, QuestionSearch, QuestionGenerationRequest,
    QuestionGenerationResponse, JDQuestionCreate
)
from models import Question


class QuestionService:
    
    @staticmethod
    def generate_question_hash(topic: str, difficulty: str, question_type: str) -> str:
        """Generate unique hash for question deduplication"""
        key = f"{topic.lower()}_{difficulty.lower()}_{question_type.lower()}"
        return hashlib.md5(key.encode()).hexdigest()
    
    @staticmethod
    def find_reusable_questions(
        db: Session,
        topic: str,
        difficulty: str,
        limit: int = 10
    ) -> List[Question]:
        """Find existing questions that can be reused"""
        search = QuestionSearch(
            topic=topic,
            difficulty=difficulty,
            include_deleted=False
        )
        return crud.search_questions(db, search, skip=0, limit=limit)
    
    @staticmethod
    async def generate_questions_for_jd(
        db: Session,
        request: QuestionGenerationRequest
    ) -> QuestionGenerationResponse:
        """Generate questions for a JD (with reuse optimization)"""
        from services.rag_service import RAGService
        
        # Get JD
        jd = crud.get_job_description(db, request.jd_id)
        if not jd:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Extract required topics from JD
        topics = RAGService.extract_topics_from_jd(jd.jd_text)
        
        # Determine difficulty distribution
        if request.difficulty_distribution:
            distribution = request.difficulty_distribution
        else:
            # Default: 30% Easy, 50% Medium, 20% Hard
            total = request.num_questions
            distribution = {
                "Easy": int(total * 0.3),
                "Medium": int(total * 0.5),
                "Hard": total - int(total * 0.3) - int(total * 0.5)
            }
        
        all_questions = []
        reused_count = 0
        newly_created = 0
        order_index = 1
        
        # For each topic and difficulty
        for topic in topics[:3]:  # Limit to top 3 topics
            for difficulty, count in distribution.items():
                if count == 0:
                    continue
                
                # Try to find existing questions
                existing = QuestionService.find_reusable_questions(
                    db, topic, difficulty, limit=count
                )
                
                # Link existing questions
                for question in existing:
                    crud.link_question_to_jd(
                        db,
                        JDQuestionCreate(
                            jd_id=request.jd_id,
                            question_id=question.id,
                            order_index=order_index
                        )
                    )
                    all_questions.append(question)
                    reused_count += 1
                    order_index += 1
                
                # Generate missing questions
                missing_count = count - len(existing)
                if missing_count > 0:
                    new_questions = await RAGService.generate_questions_with_llm(
                        jd_text=jd.jd_text,
                        topic=topic,
                        difficulty=difficulty,
                        count=missing_count
                    )
                    
                    for q_json in new_questions:
                        # Create question hash
                        q_hash = QuestionService.generate_question_hash(
                            topic, difficulty, q_json.get("type", "mcq")
                        )
                        
                        # Check if already exists (dedupe)
                        existing_q = crud.get_question_by_hash(db, q_hash)
                        
                        if existing_q:
                            question = existing_q
                            reused_count += 1
                        else:
                            # Create new question
                            question = crud.create_question(
                                db,
                                QuestionCreate(
                                    question_json=q_json,
                                    topic=topic,
                                    difficulty=difficulty,
                                    skill_tags=",".join(q_json.get("skills", [])),
                                    question_hash=q_hash
                                )
                            )
                            newly_created += 1
                        
                        # Link to JD
                        crud.link_question_to_jd(
                            db,
                            JDQuestionCreate(
                                jd_id=request.jd_id,
                                question_id=question.id,
                                order_index=order_index
                            )
                        )
                        all_questions.append(question)
                        order_index += 1
        
        return QuestionGenerationResponse(
            jd_id=request.jd_id,
            total_generated=len(all_questions),
            reused_count=reused_count,
            newly_created=newly_created,
            questions=[crud.get_question(db, q.id) for q in all_questions]
        )
    
    @staticmethod
    def get_questions_for_jd(db: Session, jd_id: str) -> List[Question]:
        """Get all questions for a JD"""
        return crud.get_questions_for_jd(db, jd_id)

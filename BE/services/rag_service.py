# BE/services/rag_service.py
from typing import Dict, List, Any
import os
import sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from AI import CVAnalyzer, JDAnalyzer, QuestionGenerator, AnswerGrader


class RAGService:
    """
    Bridge service connecting AI modules with backend services
    """
    
    # Singleton instances
    _cv_analyzer = None
    _jd_analyzer = None
    _question_generator = None
    _answer_grader = None
    
    
    @classmethod
    def _get_cv_analyzer(cls):
        if cls._cv_analyzer is None:
            cls._cv_analyzer = CVAnalyzer()
        return cls._cv_analyzer
    
    @classmethod
    def _get_jd_analyzer(cls):
        if cls._jd_analyzer is None:
            cls._jd_analyzer = JDAnalyzer()
        return cls._jd_analyzer
    
    @classmethod
    def _get_question_generator(cls):
        if cls._question_generator is None:
            cls._question_generator = QuestionGenerator()
        return cls._question_generator
    
    @classmethod
    def _get_answer_grader(cls):
        if cls._answer_grader is None:
            cls._answer_grader = AnswerGrader()
        return cls._answer_grader
    
    # === CV ANALYSIS ===
    
    @staticmethod
    def extract_skills_from_cv(cv_path: str) -> Dict[str, int]:
        """Extract skills from CV using AI"""
        analyzer = RAGService._get_cv_analyzer()
        cv_data = analyzer.analyze_cv(cv_path)
        
        # Convert skills to Dict[str, int] format expected by backend
        skills = cv_data.get('skills', {})
        technical_skills = skills.get('technical_skills', [])
        
        # Assign proficiency levels (default to 3)
        skill_dict = {}
        for skill in technical_skills:
            skill_dict[skill] = 3  # You can enhance this logic later
        
        return skill_dict
    
    @staticmethod
    def create_cv_vectorstore(cv_path: str, profile_id: str) -> str:
        """Create vectorstore from CV for RAG retrieval"""
        analyzer = RAGService._get_cv_analyzer()
        
        # analyze_cv already creates the vector store internally
        analyzer.analyze_cv(cv_path)
        
        # Return the vectorstore path
        vectorstore_path = f"chroma_db/cv_{profile_id}"
        return vectorstore_path
    
    @staticmethod
    def analyze_full_cv(cv_path: str) -> Dict[str, Any]:
        """Full CV analysis including personal info, experience, education"""
        analyzer = RAGService._get_cv_analyzer()
        return analyzer.analyze_cv(cv_path)
    
    # === JOB DESCRIPTION ANALYSIS ===
    
    @staticmethod
    def extract_topics_from_jd(jd_text: str) -> List[str]:
        """Extract key topics/skills from job description"""
        generator = RAGService._get_question_generator()
        topics = generator.extract_topics_from_jd(jd_text, max_topics=5)
        return topics
    
    @staticmethod
    def analyze_full_jd(jd_text: str) -> Dict[str, Any]:
        """Full JD analysis"""
        analyzer = RAGService._get_jd_analyzer()
        return analyzer.analyze_job_description(jd_text)
    
    @staticmethod
    def match_cv_with_jd(cv_path: str, jd_text: str) -> Dict[str, Any]:
        """Match CV against JD and provide compatibility score"""
        cv_analyzer = RAGService._get_cv_analyzer()
        cv_data = cv_analyzer.analyze_cv(cv_path)
        
        jd_analyzer = RAGService._get_jd_analyzer()
        jd_data = jd_analyzer.analyze_job_description(jd_text)
        
        match_result = jd_analyzer.match_with_cv(cv_data)
        return match_result
    
    # === QUESTION GENERATION ===
    
    @staticmethod
    async def generate_questions_with_llm(
        jd_text: str,
        topic: str,
        difficulty: str,
        count: int
    ) -> List[Dict[str, Any]]:
        """Generate questions using LLM"""
        generator = RAGService._get_question_generator()
        questions = generator.generate_questions_by_topic_and_difficulty(
            jd_text=jd_text,
            topic=topic,
            difficulty=difficulty,
            count=count
        )
        return questions
    
    @staticmethod
    def generate_questions_from_cv_and_jd(
        cv_path: str,
        jd_text: str,
        num_questions: int = 10,
        difficulty_level: str = "mixed"
    ) -> List[Dict[str, Any]]:
        """Generate tailored questions based on CV and JD match"""
        cv_analyzer = RAGService._get_cv_analyzer()
        jd_analyzer = RAGService._get_jd_analyzer()
        generator = RAGService._get_question_generator()
        
        cv_data = cv_analyzer.analyze_cv(cv_path)
        jd_data = jd_analyzer.analyze_job_description(jd_text)
        
        questions = generator.generate_questions_from_context(
            cv_data=cv_data,
            jd_data=jd_data,
            num_questions=num_questions,
            difficulty_level=difficulty_level
        )
        return questions
    
    # === ANSWER GRADING ===
    
    @staticmethod
    async def grade_answer(
        question_json: Dict,
        user_answer: str
    ) -> Dict[str, Any]:
        """Grade user answer using LLM"""
        grader = RAGService._get_answer_grader()
        
        result = grader.grade_answer(
            question=question_json.get('question', ''),
            candidate_answer=user_answer,
            expected_topics=question_json.get('expected_topics'),
            question_type=question_json.get('type', 'technical'),
            difficulty=question_json.get('difficulty', 'Medium')
        )
        return result
    
    @staticmethod
    def grade_multiple_answers(
        qa_pairs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Grade multiple answers and provide overall assessment"""
        grader = RAGService._get_answer_grader()
        return grader.grade_multiple_answers(qa_pairs)
    
    @staticmethod
    def compare_answer_with_model(
        question: str,
        candidate_answer: str,
        model_answer: str
    ) -> Dict[str, Any]:
        """Compare candidate answer with model answer"""
        grader = RAGService._get_answer_grader()
        return grader.compare_with_model_answer(question, candidate_answer, model_answer)

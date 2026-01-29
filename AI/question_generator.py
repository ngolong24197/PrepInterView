"""
Question Generator - Generate interview questions based on CV and JD
Uses AI/LLM to generate questions, while QuestionService handles DB operations
"""
from typing import Dict, Any, List, Optional
from .rag_engine import RAGEngine
import json
from difflib import SequenceMatcher
from .utils import extract_json_from_text


class QuestionGenerator:
    """Generate tailored interview questions using LLM"""
    
    def __init__(self):
        """Initialize question generator with RAG engine"""
        self.rag_engine = RAGEngine()
    
    def generate_questions_from_context(
        self,
        cv_data: Dict[str, Any],
        jd_data: Dict[str, Any],
        num_questions: int = 10,
        difficulty_level: str = "mixed"
    ) -> List[Dict[str, Any]]:
        """
        Generate interview questions based on CV and JD context
        Note: This generates raw questions. Your QuestionService handles DB operations.
        
        Args:
            cv_data: Analyzed CV data from CVAnalyzer
            jd_data: Analyzed JD data from JDAnalyzer
            num_questions: Number of questions to generate
            difficulty_level: "easy", "medium", "hard", or "mixed"
            
        Returns:
            List of question dictionaries (not saved to DB yet)
        """
        # Prepare context
        context = self._prepare_context(cv_data, jd_data)
        
        # Calculate distribution
        distribution = self._calculate_distribution(num_questions, difficulty_level)
        
        all_questions = []
        
        # Generate technical questions
        if distribution.get('technical', 0) > 0:
            technical_q = self._generate_technical_questions(
                context, 
                distribution['technical']
            )
            all_questions.extend(technical_q)
        
        # Generate behavioral questions
        if distribution.get('behavioral', 0) > 0:
            behavioral_q = self._generate_behavioral_questions(
                context,
                distribution['behavioral']
            )
            all_questions.extend(behavioral_q)
        
        # Generate scenario questions
        if distribution.get('scenario', 0) > 0:
            scenario_q = self._generate_scenario_questions(
                context,
                distribution['scenario']
            )
            all_questions.extend(scenario_q)
        
        return all_questions[:num_questions]
    
    def generate_questions_by_topic_and_difficulty(
        self,
        jd_text: str,
        topic: str,
        difficulty: str,
        count: int = 5,
        question_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate questions for specific topic and difficulty
        This method is called by your QuestionService
        
        Args:
            jd_text: Job description text for context
            topic: Topic/skill to focus on
            difficulty: "Easy", "Medium", or "Hard"
            count: Number of questions to generate
            question_type: Optional question type filter
            
        Returns:
            List of question dictionaries
        """
        prompt = f"""Job Description Context:
{jd_text}

Generate {count} UNIQUE interview questions with these specifications:
- Topic/Skill: {topic}
- Difficulty: {difficulty}
{f"- Question Type: {question_type}" if question_type else ""}

Requirements:
1. Questions must test knowledge of {topic}
2. Difficulty level must be {difficulty}
3. Questions should be relevant to the job description
4. Avoid repetition and generic questions
5. Each question should have clear evaluation criteria

For each question provide:
- question: The question text
- type: Question type (technical/behavioral/scenario)
- category: Specific subcategory or skill area
- difficulty: "{difficulty}"
- purpose: What this question evaluates
- expected_topics: Array of key points for evaluation
- skills: Array of skills tested (including "{topic}")

Format as JSON array of objects.
Respond ONLY with the JSON array, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        print(f"\n=== DEBUG: LLM Response for {topic}/{difficulty} ===")
        print(response[:500])
        print("=== END DEBUG ===\n")
        
        # USE extract_json_from_text ← FIXED
        questions = extract_json_from_text(response)
        
        if questions and isinstance(questions, list):
            # Ensure all questions have required fields
            for q in questions:
                q.setdefault('topic', topic)
                q.setdefault('difficulty', difficulty)
                q.setdefault('skills', [topic])
                q.setdefault('type', question_type or 'technical')
            
            return questions
        
        print(f"Failed to parse LLM response for {topic}/{difficulty}")
        return []
    
    def _calculate_distribution(self, total: int, difficulty_level: str) -> Dict[str, int]:
        """Calculate question type distribution"""
        if difficulty_level == "mixed":
            # 40% technical, 30% behavioral, 30% scenario
            return {
                'technical': int(total * 0.4),
                'behavioral': int(total * 0.3),
                'scenario': total - int(total * 0.4) - int(total * 0.3)
            }
        else:
            # All same difficulty, distributed by type
            return {
                'technical': int(total * 0.4),
                'behavioral': int(total * 0.3),
                'scenario': total - int(total * 0.4) - int(total * 0.3)
            }
    
    def _prepare_context(self, cv_data: Dict[str, Any], jd_data: Dict[str, Any]) -> str:
        """Prepare context string from CV and JD data"""
        context = f"""
CANDIDATE PROFILE:
Skills: {cv_data.get('skills', {})}
Experience: {cv_data.get('experience', [])}
Summary: {cv_data.get('summary', '')}

JOB REQUIREMENTS:
Position: {jd_data.get('job_info', {}).get('job_title', 'Unknown')}
Required Skills: {jd_data.get('required_skills', {})}
Responsibilities: {jd_data.get('responsibilities', [])}

Generate diverse, non-repetitive questions.
"""
        return context
    
    def _generate_technical_questions(self, context: str, count: int) -> List[Dict[str, Any]]:
        """Generate technical questions"""
        prompt = f"""{context}

Generate {count} UNIQUE technical interview questions that:
1. Test technical skills from CV and JD
2. Vary in difficulty
3. Are specific and actionable
4. Cover different technical areas

For each question provide:
- question: The question text
- type: "technical"
- category: Technical area
- difficulty: "Easy", "Medium", or "Hard"
- purpose: Why this question is relevant
- expected_topics: Key topics for evaluation (array)
- skills: Skills tested (array)

Format as JSON array.
Respond ONLY with JSON array, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        # USE extract_json_from_text ← ALREADY CORRECT
        questions = extract_json_from_text(response)
        
        if questions and isinstance(questions, list):
            for q in questions:
                q['type'] = 'technical'
            return questions
        
        return []
    
    def _generate_behavioral_questions(self, context: str, count: int) -> List[Dict[str, Any]]:
        """Generate behavioral questions"""
        prompt = f"""{context}

Generate {count} UNIQUE behavioral interview questions that:
1. Assess soft skills for the role
2. Use STAR method
3. Are open-ended
4. Cover different behavioral aspects

For each question provide:
- question: The question text
- type: "behavioral"
- category: Skill being assessed
- difficulty: "Easy", "Medium", or "Hard"
- purpose: What you're evaluating
- expected_topics: Key aspects to demonstrate (array)
- skills: Skills tested (array)

Format as JSON array.
Respond ONLY with JSON array, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        # USE extract_json_from_text ← FIXED
        questions = extract_json_from_text(response)
        
        if questions and isinstance(questions, list):
            for q in questions:
                q['type'] = 'behavioral'  # ← FIXED (was 'technical')
            return questions
        
        return []
    
    def _generate_scenario_questions(self, context: str, count: int) -> List[Dict[str, Any]]:
        """Generate scenario-based questions"""
        prompt = f"""{context}

Generate {count} UNIQUE scenario-based questions that:
1. Present real-world problems
2. Test problem-solving
3. Are based on job responsibilities
4. Cover different scenarios

For each question provide:
- question: The scenario and question
- type: "scenario"
- category: Problem area
- difficulty: "Easy", "Medium", or "Hard"
- purpose: What skill is tested
- expected_topics: Key considerations (array)
- skills: Skills tested (array)

Format as JSON array.
Respond ONLY with JSON array, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        # USE extract_json_from_text ← FIXED
        questions = extract_json_from_text(response)
        
        if questions and isinstance(questions, list):
            for q in questions:
                q['type'] = 'scenario'  # ← FIXED (was 'technical')
            return questions
        
        return []
    
    def generate_followup_question(
        self,
        original_question: str,
        candidate_answer: str,
        context: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Generate a follow-up question based on candidate's answer
        
        Args:
            original_question: The original question
            candidate_answer: Candidate's answer
            context: Optional context
            
        Returns:
            Dict with follow-up question and reasoning
        """
        prompt = f"""Original Question: {original_question}

Candidate's Answer: {candidate_answer}

{f"Context: {context}" if context else ""}

Generate ONE intelligent follow-up question that:
1. Probes deeper
2. Tests understanding
3. Is specific to their answer
4. Is different from original

Provide:
- followup_question: The question text
- reasoning: Why you're asking this

Format as JSON with keys: followup_question, reasoning
Respond ONLY with JSON, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        # USE extract_json_from_text ← FIXED
        result = extract_json_from_text(response)
        
        if result and isinstance(result, dict):
            return result
        
        return {
            "followup_question": "Can you elaborate more on that?",
            "reasoning": "To get more details"
        }
    
    def extract_topics_from_jd(self, jd_text: str, max_topics: int = 5) -> List[str]:
        """
        Extract key topics/skills from job description
        Called by QuestionService to determine what to generate questions about
        
        Args:
            jd_text: Job description text
            max_topics: Maximum number of topics to extract
            
        Returns:
            List of topic strings
        """
        prompt = f"""Analyze this job description and extract the {max_topics} most important 
technical skills or topics that should be covered in an interview.

Job Description:
{jd_text}

Return ONLY a JSON array of topic strings, ordered by importance.
Example: ["Python", "System Design", "AWS", "REST APIs", "Docker"]

Respond ONLY with the JSON array, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        topics = extract_json_from_text(response)
        
        if topics and isinstance(topics, list):
            return topics[:max_topics]
        
        return ["Technical Skills", "Problem Solving", "Communication"]

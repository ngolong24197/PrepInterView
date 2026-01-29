"""
Answer Grader - Evaluate and grade candidate answers to interview questions
"""
from typing import Dict, Any, List, Optional
from .rag_engine import RAGEngine
import json
from .utils import extract_json_from_text



class AnswerGrader:
    """Grade and evaluate interview answers"""
    
    def __init__(self):
        """Initialize answer grader with RAG engine"""
        self.rag_engine = RAGEngine()
    
    def grade_answer(
        self,
        question: str,
        candidate_answer: str,
        expected_topics: Optional[List[str]] = None,
        question_type: str = "technical",
        difficulty: str = "Medium"
    ) -> Dict[str, Any]:
        """
        Grade a candidate's answer to an interview question
        
        Args:
            question: The interview question
            candidate_answer: Candidate's answer text
            expected_topics: Expected topics/points (optional)
            question_type: Type of question (technical/behavioral/scenario)
            difficulty: Question difficulty
            
        Returns:
            Dict containing score, feedback, and analysis
        """
        # Build grading prompt
        prompt = self._build_grading_prompt(
            question,
            candidate_answer,
            expected_topics,
            question_type,
            difficulty
        )
        
        # Get grading from LLM
        response = self.rag_engine.generate_response(prompt)
        
        
        grading_result = extract_json_from_text(response)
        if grading_result and isinstance(grading_result, dict):
        # Ensure all required fields exist
            grading_result.setdefault('overall_score', 0)
            grading_result.setdefault('breakdown', {})
            grading_result.setdefault('strengths', [])
            grading_result.setdefault('weaknesses', [])
            grading_result.setdefault('suggestions', [])
            grading_result.setdefault('feedback', '')
        
            return grading_result
        
    
        return self._create_fallback_grading()
    
    def _build_grading_prompt(
        self,
        question: str,
        answer: str,
        expected_topics: Optional[List[str]],
        question_type: str,
        difficulty: str
    ) -> str:
        """Build the grading prompt for LLM"""
        
        expected_section = ""
        if expected_topics:
            expected_section = f"\nExpected Topics to Cover:\n" + "\n".join(f"- {topic}" for topic in expected_topics)
        
        if question_type == "technical":
            criteria = """
Technical Accuracy: Correctness of technical concepts (0-25 points)
Completeness: Coverage of key points (0-25 points)
Depth: Level of detail and understanding (0-25 points)
Clarity: Clear explanation and structure (0-25 points)
"""
        elif question_type == "behavioral":
            criteria = """
STAR Structure: Situation, Task, Action, Result (0-25 points)
Relevance: Alignment with question (0-25 points)
Impact: Demonstrated results and outcomes (0-25 points)
Self-Awareness: Reflection and learning (0-25 points)
"""
        else:  # scenario
            criteria = """
Problem Analysis: Understanding of the problem (0-25 points)
Solution Quality: Effectiveness of proposed solution (0-25 points)
Trade-offs: Consideration of alternatives (0-25 points)
Communication: Clear explanation of approach (0-25 points)
"""
        
        prompt = f"""Grade this interview answer:

QUESTION: {question}
QUESTION TYPE: {question_type}
DIFFICULTY: {difficulty}
{expected_section}

CANDIDATE'S ANSWER:
{answer}

GRADING CRITERIA:
{criteria}

Provide a detailed evaluation with:
1. overall_score: Total score out of 100
2. breakdown: Object with scores for each criterion above
3. strengths: Array of 2-3 specific strengths in the answer
4. weaknesses: Array of 2-3 specific areas for improvement
5. suggestions: Array of 2-3 actionable suggestions to improve
6. feedback: 2-3 sentence summary feedback

Format as JSON object with the above keys.
Respond ONLY with the JSON object, no additional text."""

        return prompt
    
    def grade_multiple_answers(
        self,
        qa_pairs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Grade multiple question-answer pairs and provide overall assessment
        
        Args:
            qa_pairs: List of dicts with 'question', 'answer', 'expected_topics', etc.
            
        Returns:
            Dict with individual grades and overall assessment
        """
        individual_grades = []
        total_score = 0
        
        for qa in qa_pairs:
            grade = self.grade_answer(
                question=qa.get('question', ''),
                candidate_answer=qa.get('answer', ''),
                expected_topics=qa.get('expected_topics'),
                question_type=qa.get('type', 'technical'),
                difficulty=qa.get('difficulty', 'Medium')
            )
            
            individual_grades.append({
                'question': qa.get('question'),
                'grade': grade
            })
            
            total_score += grade.get('overall_score', 0)
        
        # Calculate overall performance
        num_questions = len(qa_pairs)
        average_score = total_score / num_questions if num_questions > 0 else 0
        
        # Generate overall assessment
        overall_assessment = self._generate_overall_assessment(
            individual_grades,
            average_score
        )
        
        return {
            'individual_grades': individual_grades,
            'average_score': round(average_score, 2),
            'total_questions': num_questions,
            'overall_assessment': overall_assessment
        }
    
    def _generate_overall_assessment(
        self,
        grades: List[Dict[str, Any]],
        average_score: float
    ) -> Dict[str, Any]:
        """Generate overall performance assessment"""
        
        # Collect all strengths and weaknesses
        all_strengths = []
        all_weaknesses = []
        
        for item in grades:
            grade = item.get('grade', {})
            all_strengths.extend(grade.get('strengths', []))
            all_weaknesses.extend(grade.get('weaknesses', []))
        
        # Build summary prompt
        prompt = f"""Based on an interview with {len(grades)} questions and an average score of {average_score:.1f}/100:

Common Strengths Observed:
{chr(10).join(f"- {s}" for s in all_strengths[:5])}

Common Weaknesses Observed:
{chr(10).join(f"- {w}" for w in all_weaknesses[:5])}

Provide an overall assessment:
1. performance_level: "Excellent" (90+), "Good" (75-89), "Satisfactory" (60-74), "Needs Improvement" (<60)
2. key_strengths: Top 3 strengths across all answers
3. areas_for_improvement: Top 3 areas to work on
4. recommendation: "Strong Hire", "Hire", "Maybe", or "No Hire"
5. summary: 2-3 sentence overall summary

Format as JSON object.
Respond ONLY with JSON, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Fallback
            return {
                'performance_level': 'Satisfactory' if average_score >= 60 else 'Needs Improvement',
                'key_strengths': all_strengths[:3],
                'areas_for_improvement': all_weaknesses[:3],
                'recommendation': 'Maybe',
                'summary': f'Average score: {average_score:.1f}/100'
            }
    
    def compare_with_model_answer(
        self,
        question: str,
        candidate_answer: str,
        model_answer: str
    ) -> Dict[str, Any]:
        """
        Compare candidate answer with a model/ideal answer
        
        Args:
            question: The question
            candidate_answer: Candidate's answer
            model_answer: Model/ideal answer
            
        Returns:
            Comparison analysis
        """
        prompt = f"""Compare the candidate's answer with the model answer:

QUESTION: {question}

MODEL ANSWER:
{model_answer}

CANDIDATE'S ANSWER:
{candidate_answer}

Provide comparison:
1. similarity_score: How similar (0-100)
2. covered_points: Points from model answer that candidate covered (array)
3. missed_points: Important points candidate missed (array)
4. additional_points: Good points candidate added (array)
5. quality_comparison: "Better", "Similar", or "Weaker" than model
6. feedback: 2-3 sentences comparing the answers

Format as JSON object.
Respond ONLY with JSON, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                'similarity_score': 0,
                'covered_points': [],
                'missed_points': [],
                'additional_points': [],
                'quality_comparison': 'Unknown',
                'feedback': 'Unable to compare answers'
            }
    
    def detect_red_flags(
        self,
        question: str,
        answer: str,
        question_type: str = "technical"
    ) -> Dict[str, Any]:
        """
        Detect potential red flags in an answer
        
        Args:
            question: The question
            answer: Candidate's answer
            question_type: Type of question
            
        Returns:
            Dict with red flags and concerns
        """
        prompt = f"""Analyze this interview answer for red flags:

QUESTION: {question}
QUESTION TYPE: {question_type}

ANSWER:
{answer}

Check for red flags such as:
- Factually incorrect information
- Lack of understanding of basic concepts
- Overconfident claims without substance
- Evasive or off-topic responses
- Negative attitude or blaming others (for behavioral)
- Unethical suggestions (for scenarios)

Provide:
1. has_red_flags: true/false
2. red_flags: Array of identified red flags (if any)
3. severity: "High", "Medium", "Low", or "None"
4. concerns: Array of specific concerns
5. recommendation: Brief recommendation

Format as JSON object.
Respond ONLY with JSON, no additional text."""

        response = self.rag_engine.generate_response(prompt)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                'has_red_flags': False,
                'red_flags': [],
                'severity': 'None',
                'concerns': [],
                'recommendation': 'No issues detected'
            }
    
    def _create_fallback_grading(self) -> Dict[str, Any]:
        """Create fallback grading when LLM response fails"""
        return {
            'overall_score': 50,
            'breakdown': {
                'criterion_1': 12,
                'criterion_2': 13,
                'criterion_3': 12,
                'criterion_4': 13
            },
            'strengths': ['Response provided'],
            'weaknesses': ['Unable to evaluate fully'],
            'suggestions': ['Please try again'],
            'feedback': 'Unable to grade answer at this time.'
        }

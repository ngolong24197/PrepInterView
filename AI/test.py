"""
Test script for AI modules
Run this to verify all modules work correctly
"""
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from AI.config import ai_config
from AI.rag_engine import RAGEngine
from AI.cv_analyzer import CVAnalyzer
from AI.jd_analyzer import JDAnalyzer
from AI.question_generator import QuestionGenerator
from AI.answer_grader import AnswerGrader


def test_config():
    """Test configuration"""
    print("\n=== Testing Configuration ===")
    print(f"✓ LLM Provider: {ai_config.LLM_PROVIDER}")
    print(f"✓ Ollama Model: {ai_config.OLLAMA_MODEL}")
    print(f"✓ Embedding Model: {ai_config.EMBEDDING_MODEL}")
    print(f"✓ Temperature: {ai_config.TEMPERATURE}")
    print("✅ Config loaded successfully!\n")


def test_rag_engine():
    """Test RAG engine"""
    print("\n=== Testing RAG Engine ===")
    
    try:
        engine = RAGEngine()
        print("✓ RAG Engine initialized")
        
        # Test simple generation
        response = engine.generate_response("Say 'Hello AI!'")
        print(f"✓ LLM Response: {response[:100]}...")
        
        print("✅ RAG Engine works!\n")
        return engine
        
    except Exception as e:
        print(f"❌ RAG Engine failed: {e}\n")
        return None


def test_question_generator():
    """Test question generator"""
    print("\n=== Testing Question Generator ===")
    
    try:
        generator = QuestionGenerator()
        print("✓ Question Generator initialized")
        
        # Test topic extraction
        jd_text = """
        We're looking for a Senior Python Developer with 5+ years experience.
        Must have expertise in Django, REST APIs, PostgreSQL, and Docker.
        """
        
        topics = generator.extract_topics_from_jd(jd_text, max_topics=3)
        print(f"✓ Extracted Topics: {topics}")
        
        # Test question generation
        questions = generator.generate_questions_by_topic_and_difficulty(
            jd_text=jd_text,
            topic="Python",
            difficulty="Medium",
            count=2
        )
        print("test", questions)
        print(f"✓ Generated {len(questions)} questions:")
        for i, q in enumerate(questions, 1):
            print(f"  {i}. {q.get('question', 'N/A')[:80]}...")
        
        print("✅ Question Generator works!\n")
        return generator
        
    except Exception as e:
        print(f"❌ Question Generator failed: {e}\n")
        return None


def test_answer_grader():
    """Test answer grader"""
    print("\n=== Testing Answer Grader ===")
    
    try:
        grader = AnswerGrader()
        print("✓ Answer Grader initialized")
        
        # Test grading
        grade = grader.grade_answer(
            question="What is Python?",
            candidate_answer="Python is a high-level programming language known for its simplicity and readability. It's widely used in web development, data science, and automation.",
            expected_topics=["Programming language", "Use cases"],
            question_type="technical",
            difficulty="Easy"
        )
        
        print(f"✓ Grading Result:")
        print(f"  - Overall Score: {grade.get('overall_score', 0)}/100")
        print(f"  - Strengths: {grade.get('strengths', [])}")
        print(f"  - Feedback: {grade.get('feedback', 'N/A')[:100]}...")
        
        print("✅ Answer Grader works!\n")
        return grader
        
    except Exception as e:
        print(f"❌ Answer Grader failed: {e}\n")
        return None


def test_cv_analyzer():
    """Test CV analyzer (requires a sample CV file)"""
    print("\n=== Testing CV Analyzer ===")
    print("⚠️  Skipped - Requires CV file")
    print("   To test: Create a sample CV and call:")
    print("   analyzer = CVAnalyzer()")
    print("   result = analyzer.analyze_cv('path/to/cv.pdf')\n")


def test_jd_analyzer():
    """Test JD analyzer"""
    print("\n=== Testing JD Analyzer ===")
    
    try:
        analyzer = JDAnalyzer()
        print("✓ JD Analyzer initialized")
        
        jd_text = """
        Senior Python Developer
        
        We are seeking an experienced Python developer to join our backend team.
        
        Requirements:
        - 5+ years of Python development experience
        - Strong knowledge of Django or Flask
        - Experience with PostgreSQL
        - Familiarity with Docker and CI/CD
        - Excellent problem-solving skills
        
        Responsibilities:
        - Design and implement REST APIs
        - Optimize database queries
        - Write clean, maintainable code
        - Mentor junior developers
        """
        
        jd_data = analyzer.analyze_job_description(jd_text)
        
        print(f"✓ Job Info: {jd_data.get('job_info', {})}")
        print(f"✓ Required Skills: {jd_data.get('required_skills', {})}")
        print(f"✓ Summary: {jd_data.get('summary', 'N/A')[:100]}...")
        
        print("✅ JD Analyzer works!\n")
        return analyzer
        
    except Exception as e:
        print(f"❌ JD Analyzer failed: {e}\n")
        return None


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("🧪 AI MODULES TEST SUITE")
    print("=" * 60)
    
    # Check if Ollama is running
    print("\n⚠️  Make sure Ollama is running: ollama serve")
    print("⚠️  Make sure model is pulled: ollama pull qwen2.5-coder:7b\n")
    
    input("Press Enter to start tests...")
    
    test_config()
    test_rag_engine()
    test_question_generator()
    test_answer_grader()
    test_jd_analyzer()
    test_cv_analyzer()
    
    print("=" * 60)
    print("✅ ALL TESTS COMPLETE!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()

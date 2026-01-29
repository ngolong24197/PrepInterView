# BE/test_rag_integration.py
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from services.rag_service import RAGService
import asyncio
import json

# Fix CV path to point to AI/test_data folder
CV_PATH = os.path.join(os.path.dirname(__file__), "..", "AI", "test_data", "CV_Ngo_Quoc_Long_Web Developer.pdf")

def test_cv_analysis():
    """Test CV analysis functionality"""
    print("\n" + "="*60)
    print("TEST 1: CV ANALYSIS")
    print("="*60)
    
    if not os.path.exists(CV_PATH):
        print(f"❌ CV file not found: {CV_PATH}")
        return False
    
    try:
        print(f"📄 Analyzing CV: {CV_PATH}")
        
        # Test skill extraction
        skills = RAGService.extract_skills_from_cv(CV_PATH)
        print(f"\n✅ Extracted Skills: {json.dumps(skills, indent=2)}")
        
        # Test vectorstore creation
        vectorstore_path = RAGService.create_cv_vectorstore(CV_PATH, "test_profile_123")
        print(f"✅ Vectorstore created at: {vectorstore_path}")
        
        # Test full CV analysis
        cv_data = RAGService.analyze_full_cv(CV_PATH)
        print(f"\n✅ Full CV Analysis:")
        print(f"   - Name: {cv_data.get('personal_info', {}).get('name')}")
        print(f"   - Email: {cv_data.get('personal_info', {}).get('email')}")
        print(f"   - Technical Skills: {len(cv_data.get('skills', {}).get('technical_skills', []))} skills")
        print(f"   - Experience Entries: {len(cv_data.get('experience', []))}")
        print(f"   - Education Entries: {len(cv_data.get('education', []))}")
        
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_jd_analysis():
    """Test Job Description analysis"""
    print("\n" + "="*60)
    print("TEST 2: JOB DESCRIPTION ANALYSIS")
    print("="*60)
    
    jd_text = """
    Senior Full Stack Developer
    
    We are looking for an experienced Full Stack Developer with strong skills in:
    - Python and FastAPI
    - React and TypeScript
    - PostgreSQL database design
    - Docker and AWS deployment
    - RESTful API design
    
    Requirements:
    - 5+ years of experience in web development
    - Bachelor's degree in Computer Science
    - Strong problem-solving skills
    - Experience with agile methodologies
    
    Responsibilities:
    - Design and develop scalable web applications
    - Lead technical discussions and code reviews
    - Mentor junior developers
    - Collaborate with product team
    """
    
    try:
        print("📋 Analyzing Job Description...")
        
        # Test topic extraction
        topics = RAGService.extract_topics_from_jd(jd_text)
        print(f"\n✅ Extracted Topics: {topics}")
        
        # Test full JD analysis
        jd_data = RAGService.analyze_full_jd(jd_text)
        print(f"\n✅ Full JD Analysis:")
        print(f"   - Job Title: {jd_data.get('job_info', {}).get('job_title')}")
        print(f"   - Required Skills: {len(jd_data.get('required_skills', {}).get('required_technical', []))} technical skills")
        print(f"   - Responsibilities: {len(jd_data.get('responsibilities', []))} items")
        
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_question_generation():
    """Test question generation"""
    print("\n" + "="*60)
    print("TEST 3: QUESTION GENERATION")
    print("="*60)
    
    jd_text = """
    Looking for a Python developer with FastAPI experience.
    Must know PostgreSQL, Docker, and REST APIs.
    """
    
    try:
        print("❓ Generating questions...")
        
        questions = await RAGService.generate_questions_with_llm(
            jd_text=jd_text,
            topic="Python",
            difficulty="Medium",
            count=3
        )
        
        print(f"\n✅ Generated {len(questions)} questions:")
        for i, q in enumerate(questions, 1):
            print(f"\n   Question {i}:")
            print(f"   - Type: {q.get('type')}")
            print(f"   - Difficulty: {q.get('difficulty')}")
            print(f"   - Question: {q.get('question', '')[:100]}...")
        
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_answer_grading():
    """Test answer grading"""
    print("\n" + "="*60)
    print("TEST 4: ANSWER GRADING")
    print("="*60)
    
    question_json = {
        "question": "Explain what FastAPI is and its main advantages.",
        "type": "technical",
        "difficulty": "Medium",
        "expected_topics": ["async support", "automatic documentation", "type hints", "performance"]
    }
    
    user_answer = """
    FastAPI is a modern Python web framework for building APIs. 
    Its main advantages include automatic API documentation with Swagger UI,
    built-in support for async/await for high performance, and it uses 
    Python type hints for data validation.
    """
    
    try:
        print("📝 Grading answer...")
        
        result = await RAGService.grade_answer(question_json, user_answer)
        
        print(f"\n✅ Grading Result:")
        print(f"   - Overall Score: {result.get('overall_score')}/100")
        print(f"   - Strengths: {result.get('strengths')}")
        print(f"   - Weaknesses: {result.get('weaknesses')}")
        print(f"   - Feedback: {result.get('feedback')}")
        
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_cv_jd_matching():
    """Test CV and JD matching"""
    print("\n" + "="*60)
    print("TEST 5: CV-JD MATCHING")
    print("="*60)
    
    jd_text = """
    Senior Python Developer
    Required: Python, FastAPI, PostgreSQL, Docker, React
    5+ years experience required
    """
    
    if not os.path.exists(CV_PATH):
        print(f"❌ CV file not found: {CV_PATH}")
        return False
    
    try:
        print("🔗 Matching CV with JD...")
        
        match_result = RAGService.match_cv_with_jd(CV_PATH, jd_text)
        
        print(f"\n✅ Match Result:")
        print(f"   - Overall Score: {match_result.get('overall_score')}/100")
        print(f"   - Matching Skills: {match_result.get('matching_skills')}")
        print(f"   - Missing Skills: {match_result.get('missing_skills')}")
        print(f"   - Strengths: {match_result.get('strengths')}")
        
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("🚀 STARTING RAG SERVICE INTEGRATION TESTS")
    print("="*60)
    
    results = []
    
    # Test 1: CV Analysis
    results.append(("CV Analysis", test_cv_analysis()))
    
    # Test 2: JD Analysis
    results.append(("JD Analysis", test_jd_analysis()))
    
    # Test 3: Question Generation
    results.append(("Question Generation", await test_question_generation()))
    
    # Test 4: Answer Grading
    results.append(("Answer Grading", await test_answer_grading()))
    
    # Test 5: CV-JD Matching
    results.append(("CV-JD Matching", test_cv_jd_matching()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    print("="*60)
    
    return passed == total

if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)

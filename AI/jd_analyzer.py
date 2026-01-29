"""
Job Description Analyzer - Extract and analyze job requirements
"""
from typing import Dict, Any, List
from .rag_engine import RAGEngine
from .utils import extract_json_from_text


class JDAnalyzer:
    """Analyze job descriptions and extract key requirements"""
    
    def __init__(self):
        """Initialize JD analyzer with RAG engine"""
        self.rag_engine = RAGEngine()
    
    def analyze_job_description(self, jd_text: str) -> Dict[str, Any]:
        """
        Analyze job description and extract structured information
        
        Args:
            jd_text: Job description text
            
        Returns:
            Dict containing extracted JD information
        """
        # Create simple document from JD text
        from langchain_core.documents import Document
        
        documents = [Document(page_content=jd_text)]
        
        # Process and store
        chunks = self.rag_engine.process_documents(documents)
        self.rag_engine.create_vector_store(chunks)
        
        # Extract information
        jd_data = {
            "job_info": self._extract_job_info(),
            "required_skills": self._extract_required_skills(),
            "responsibilities": self._extract_responsibilities(),
            "qualifications": self._extract_qualifications(),
            "company_info": self._extract_company_info(),
            "summary": self._generate_summary()
        }
        
        return jd_data
    
    def _extract_job_info(self) -> Dict[str, str]:
        """Extract basic job information"""
        prompt = """Extract the following job information:
- job_title: The job title/position
- employment_type: Full-time, Part-time, Contract, etc.
- location: Job location (Remote, City, etc.)
- salary_range: Salary range if mentioned (or null)
- experience_level: Junior, Mid-level, Senior, etc.

Format as JSON with the above keys.
Respond ONLY with the JSON object, no additional text."""
        
        response = self.rag_engine.rag_query(prompt)
        
        result = extract_json_from_text(response)
        if result and isinstance(result, dict):
            return result
        
        return {
            "job_title": None,
            "employment_type": None,
            "location": None,
            "salary_range": None,
            "experience_level": None
        }
    
    def _extract_required_skills(self) -> Dict[str, List[str]]:
        """Extract required and preferred skills"""
        prompt = """Extract all required skills from the job description and categorize them:
- required_technical: Must-have technical skills
- required_soft: Must-have soft skills
- preferred_technical: Nice-to-have technical skills
- preferred_soft: Nice-to-have soft skills

Format as JSON with arrays for each category.
Respond ONLY with the JSON object, no additional text."""
        
        response = self.rag_engine.rag_query(prompt)
        
        result = extract_json_from_text(response)
        if result and isinstance(result, dict):
            return result
        
        return {
            "required_technical": [],
            "required_soft": [],
            "preferred_technical": [],
            "preferred_soft": []
        }
    
    def _extract_responsibilities(self) -> List[str]:
        """Extract job responsibilities"""
        prompt = """Extract all key responsibilities and duties from the job description.
Return as a JSON array of strings, each being one responsibility.
Respond ONLY with the JSON array, no additional text."""
        
        response = self.rag_engine.rag_query(prompt)
        
        result = extract_json_from_text(response)
        if result and isinstance(result, list):
            return result
        
        return []
    
    def _extract_qualifications(self) -> Dict[str, Any]:
        """Extract required qualifications"""
        prompt = """Extract qualification requirements:
- education: Required education level/degrees
- years_of_experience: Required years of experience
- certifications: Required certifications (or empty array)
- languages: Required languages (or empty array)

Format as JSON with the above keys.
Respond ONLY with the JSON object, no additional text."""
        
        response = self.rag_engine.rag_query(prompt)
        
        result = extract_json_from_text(response)
        if result and isinstance(result, dict):
            return result
        
        return {
            "education": None,
            "years_of_experience": None,
            "certifications": [],
            "languages": []
        }
    
    def _extract_company_info(self) -> Dict[str, str]:
        """Extract company information"""
        prompt = """Extract company information if mentioned:
- company_name: Company name
- industry: Industry/sector
- company_size: Company size if mentioned
- about: Brief company description

Format as JSON with the above keys.
Respond ONLY with the JSON object, no additional text."""
        
        response = self.rag_engine.rag_query(prompt)
        
        result = extract_json_from_text(response)
        if result and isinstance(result, dict):
            return result
        
        return {
            "company_name": None,
            "industry": None,
            "company_size": None,
            "about": None
        }
    
    def _generate_summary(self) -> str:
        """Generate a concise summary of the job posting"""
        prompt = """Summarize this job posting in 2-3 sentences covering:
1. What the role involves
2. Key requirements
3. Ideal candidate profile

Keep it concise and professional."""
        
        return self.rag_engine.rag_query(prompt)
    
    def generate_interview_focus_areas(self) -> List[Dict[str, str]]:
        """
        Generate focus areas for interview questions based on JD
        
        Returns:
            List of focus areas with topics and reasoning
        """
        prompt = """Based on this job description, identify 5-7 key areas that should be 
covered in an interview. For each area, provide:
- topic: The focus area (e.g., "Python Programming", "System Design")
- importance: Why this area is important for this role
- depth: Recommended depth level (Basic, Intermediate, Advanced)

Format as JSON array of objects with keys: topic, importance, depth
Respond ONLY with the JSON array, no additional text."""
        
        response = self.rag_engine.rag_query(prompt)
        
        result = extract_json_from_text(response)
        if result and isinstance(result, list):
            return result
        
        return []
    
    def match_with_cv(self, cv_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Match job description with analyzed CV data
        
        Args:
            cv_data: Analyzed CV data from CVAnalyzer
            
        Returns:
            Dict containing match analysis
        """
        # Extract skills more clearly for better matching
        cv_skills = cv_data.get('skills', {})
        technical_skills = cv_skills.get('technical_skills', [])
        soft_skills = cv_skills.get('soft_skills', [])
        
        cv_summary = f"""
Candidate Technical Skills: {', '.join(technical_skills) if technical_skills else 'Not listed'}
Candidate Soft Skills: {', '.join(soft_skills) if soft_skills else 'Not listed'}
Candidate Experience: {len(cv_data.get('experience', []))} positions
Candidate Education: {len(cv_data.get('education', []))} degrees
"""
        
        prompt = f"""Compare this job description with the candidate profile:

{cv_summary}

Provide a detailed match analysis in JSON format with these EXACT fields:
- overall_score: Overall match score (0-100)
- skill_match: Percentage of required skills matched (0-100)
- matching_skills: Array of skills from JD that candidate HAS (e.g., ["Python", "FastAPI", "Docker"])
- missing_skills: Array of required skills from JD that candidate LACKS (e.g., ["AWS", "Kubernetes"])
- experience_match: "Excellent", "Good", "Fair", or "Poor"
- education_match: "Exceeds", "Meets", or "Below"
- strengths: Array of top 3 strengths for this role
- concerns: Array of top 3 concerns or gaps
- recommendation: "Strong Hire", "Hire", "Maybe", or "No Hire" with brief reason

IMPORTANT: 
- matching_skills and missing_skills must be arrays of specific skill names
- Compare JD required skills with candidate's technical skills listed above
- If all skills match, missing_skills should be empty array []

Respond ONLY with the JSON object, no additional text."""
        
        response = self.rag_engine.rag_query(prompt)
        
        print("\n=== DEBUG: LLM Match Response ===")
        print(response[:800])
        print("=== END DEBUG ===\n")
        
        result = extract_json_from_text(response)
        if result and isinstance(result, dict):
            # Ensure all required fields exist with proper defaults
            result.setdefault('overall_score', 0)
            result.setdefault('skill_match', 0)
            result.setdefault('matching_skills', [])
            result.setdefault('missing_skills', [])
            result.setdefault('experience_match', 'Unknown')
            result.setdefault('education_match', 'Unknown')
            result.setdefault('strengths', [])
            result.setdefault('concerns', [])
            result.setdefault('recommendation', 'Unable to determine')
            
            # Convert None to empty arrays if LLM still doesn't provide them
            if result['matching_skills'] is None:
                result['matching_skills'] = []
            if result['missing_skills'] is None:
                result['missing_skills'] = []
                
            return result
        
        # Fallback
        return {
            "overall_score": 0,
            "skill_match": 0,
            "matching_skills": [],
            "missing_skills": [],
            "experience_match": "Unknown",
            "education_match": "Unknown",
            "strengths": [],
            "concerns": [],
            "recommendation": "Unable to analyze"
        }

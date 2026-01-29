"""
CV Analyzer - Extract and analyze information from CV documents
"""
from typing import Dict, Any, List, Optional
from .rag_engine import RAGEngine
import json
from .utils import extract_json_from_text  # ← ADD THIS


class CVAnalyzer:
    """Analyze CV documents and extract key information"""
    
    def __init__(self):
        """Initialize CV analyzer with RAG engine"""
        self.rag_engine = RAGEngine()
    
    def analyze_cv(self, cv_path: str) -> Dict[str, Any]:
        """
        Analyze CV and extract structured information
        
        Args:
            cv_path: Path to CV file (PDF, DOCX, or TXT)
            
        Returns:
            Dict containing extracted CV information
        """
        # Load and process CV
        documents = self.rag_engine.load_document(cv_path)
        chunks = self.rag_engine.process_documents(documents)
        
        # Create vector store for this CV
        self.rag_engine.create_vector_store(chunks)
        
        # Extract information using structured prompts
        cv_data = {
            "personal_info": self._extract_personal_info(),
            "skills": self._extract_skills(),
            "experience": self._extract_experience(),
            "education": self._extract_education(),
            "summary": self._generate_summary()
        }
        
        return cv_data
    
    def _extract_personal_info(self) -> Dict[str, str]:
        """Extract personal information from CV"""
        prompt = """Extract the following personal information from the CV:
- Full Name
- Email
- Phone
- Location
- LinkedIn (if available)

Format the response as JSON with keys: name, email, phone, location, linkedin
If any field is not found, use null.
Respond ONLY with the JSON object, no additional text."""

        response = self.rag_engine.rag_query(prompt)
        
        # Use improved JSON extraction
        result = extract_json_from_text(response)
        
        if result and isinstance(result, dict):
            return result
        
        # Fallback
        return {
            "name": None,
            "email": None,
            "phone": None,
            "location": None,
            "linkedin": None
        }
    
    def _extract_skills(self) -> Dict[str, List[str]]:
        """Extract technical and soft skills from CV"""
        prompt = """Extract all skills from the CV and categorize them into:
1. Technical Skills (programming languages, frameworks, tools, technologies)
2. Soft Skills (communication, leadership, teamwork, etc.)

Format the response as JSON with keys: technical_skills, soft_skills
Each should be an array of strings.
Respond ONLY with the JSON object, no additional text."""

        response = self.rag_engine.rag_query(prompt)
        
        # Use improved JSON extraction
        result = extract_json_from_text(response)
        
        if result and isinstance(result, dict):
            return result
        
        # Fallback
        return {
            "technical_skills": [],
            "soft_skills": []
        }
    
    def _extract_experience(self) -> List[Dict[str, Any]]:
        """Extract work experience from CV"""
        prompt = """Extract all work experience entries from the CV.
For each job, include:
- company: Company name
- position: Job title
- duration: Time period (e.g., "Jan 2020 - Dec 2022")
- responsibilities: Array of key responsibilities/achievements

Format the response as JSON array of objects.
Respond ONLY with the JSON array, no additional text."""

        response = self.rag_engine.rag_query(prompt)
        
        # Use improved JSON extraction
        result = extract_json_from_text(response)
        
        if result and isinstance(result, list):
            return result
        
        # Fallback
        return []
    
    def _extract_education(self) -> List[Dict[str, str]]:
        """Extract education information from CV"""
        prompt = """Extract all education entries from the CV.
For each entry, include:
- institution: School/University name
- degree: Degree type and field of study
- duration: Time period
- gpa: GPA if mentioned (or null)

Format the response as JSON array of objects.
Respond ONLY with the JSON array, no additional text."""

        response = self.rag_engine.rag_query(prompt)
        
        # Use improved JSON extraction
        result = extract_json_from_text(response)
        
        if result and isinstance(result, list):
            return result
        
        # Fallback
        return []
    
    def _generate_summary(self) -> str:
        """Generate a professional summary of the candidate"""
        prompt = """Based on the CV, write a concise professional summary (2-3 sentences) that highlights:
1. Years of experience and main expertise
2. Key technical skills
3. Notable achievements or strengths

Write in third person. Keep it professional and factual."""

        return self.rag_engine.rag_query(prompt)
    
    def match_with_job(self, job_description: str) -> Dict[str, Any]:
        """
        Match CV against a job description
        
        Args:
            job_description: Job description text
            
        Returns:
            Dict containing match analysis
        """
        prompt = f"""Compare the candidate's CV with the following job description:

Job Description:
{job_description}

Provide a match analysis including:
1. Overall match score (0-100)
2. Matching skills
3. Missing skills
4. Strengths for this role
5. Potential gaps

Format as JSON with keys: match_score, matching_skills, missing_skills, strengths, gaps
Respond ONLY with the JSON object."""

        response = self.rag_engine.rag_query(prompt)
        
        # Use improved JSON extraction
        result = extract_json_from_text(response)
        
        if result and isinstance(result, dict):
            return result
        
        # Fallback
        return {
            "match_score": 0,
            "matching_skills": [],
            "missing_skills": [],
            "strengths": [],
            "gaps": []
        }

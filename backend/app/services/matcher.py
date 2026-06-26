# app/services/matcher.py
from sentence_transformers import SentenceTransformer, util
import numpy as np
from typing import Dict, List, Optional
import re

# Load the model once at module level
try:
    model = SentenceTransformer('all-MiniLM-L6-v2')
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

def calculate_skill_match(resume_skills: List[str], job_skills: List[str]) -> Dict:
    """
    Calculate skill match with weighted scoring.
    """
    if not resume_skills or not job_skills:
        return {
            "score": 0.0,
            "matched_skills": [],
            "missing_skills": job_skills,
            "extra_skills": resume_skills
        }
    
    # Convert to sets for comparison
    resume_set = set(s.lower() for s in resume_skills)
    job_set = set(s.lower() for s in job_skills)
    
    matched = resume_set.intersection(job_set)
    missing = job_set - resume_set
    extra = resume_set - job_set
    
    # Calculate score with weighting (exact matches are best)
    if job_set:
        base_score = len(matched) / len(job_set)
        
        # Bonus for having many matching skills
        bonus = min(0.2, len(matched) / 20)  # Max 0.2 bonus for 20+ skills
        
        score = min(1.0, base_score + bonus)
    else:
        score = 0.0
    
    return {
        "score": score,
        "matched_skills": list(matched),
        "missing_skills": list(missing),
        "extra_skills": list(extra)
    }

def extract_key_phrases(text: str, num_phrases: int = 5) -> List[str]:
    """
    Extract key phrases from text for better semantic matching.
    """
    if not text:
        return []
    
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    # Return first few sentences as key phrases
    return sentences[:num_phrases]

def match_resume_to_job(
    resume_text: str,
    job_description: str,
    resume_skills: Optional[List[str]] = None,
    job_skills: Optional[List[str]] = None
) -> Dict:
    """
    Enhanced matching with multiple factors.
    """
    if not resume_text or not job_description or model is None:
        return {
            "semantic_score": 0.0,
            "skill_score": 0.0,
            "overall_score": 0.0,
            "details": {}
        }
    
    # Semantic similarity using embeddings
    resume_embedding = model.encode(resume_text[:10000], convert_to_tensor=True)  # Limit text length
    job_embedding = model.encode(job_description[:10000], convert_to_tensor=True)
    
    semantic_similarity = float(util.cos_sim(resume_embedding, job_embedding)[0][0])
    
    # Skill-based matching (if skills are provided)
    skill_match = {}
    if resume_skills and job_skills:
        skill_match = calculate_skill_match(resume_skills, job_skills)
        skill_score = skill_match["score"]
    else:
        skill_score = 0.0
    
    # Key phrase matching
    resume_phrases = extract_key_phrases(resume_text)
    job_phrases = extract_key_phrases(job_description)
    
    phrase_similarity = 0.0
    if resume_phrases and job_phrases:
        try:
            phrase_embeddings = model.encode(resume_phrases + job_phrases, convert_to_tensor=True)
            n_resume = len(resume_phrases)
            
            similarities = []
            for i in range(n_resume):
                for j in range(n_resume, len(phrase_embeddings)):
                    sim = float(util.cos_sim(phrase_embeddings[i], phrase_embeddings[j])[0][0])
                    similarities.append(sim)
            
            phrase_similarity = np.mean(similarities) if similarities else 0.0
        except Exception as e:
            phrase_similarity = 0.0
    
    # Calculate overall score (weighted average)
    # Skills: 50%, Semantic: 40%, Key phrases: 10%
    overall_score = (skill_score * 0.5) + (semantic_similarity * 0.4) + (phrase_similarity * 0.1)
    
    return {
        "semantic_score": round(semantic_similarity, 4),
        "skill_score": round(skill_score, 4),
        "phrase_similarity": round(phrase_similarity, 4),
        "overall_score": round(overall_score, 4),
        "skill_match_details": skill_match,
        "key_phrases": {
            "resume": resume_phrases[:3],
            "job": job_phrases[:3]
        }
    }

# Backward compatibility function
def match_resume_to_job_simple(resume_text: str, job_description: str) -> float:
    """
    Simple version for backward compatibility.
    """
    result = match_resume_to_job(resume_text, job_description)
    return result["semantic_score"]
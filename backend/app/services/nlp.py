# app/services/nlp.py
import spacy
import re
from typing import List, Set, Dict, Any, Optional
from collections import Counter
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load spaCy model with error handling
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    logger.error("spaCy model not found. Please run: python -m spacy download en_core_web_sm")
    raise

# Expanded skill database with better organization
SKILLS_DB = {
    # Programming Languages
    "python": ["python", "py"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "typescript": ["typescript", "ts"],
    "c++": ["c++", "cpp"],
    "c": ["c programming", "c language"],
    "c#": ["c#", "csharp"],
    "go": ["golang", "go"],
    "rust": ["rust"],
    "ruby": ["ruby"],
    "php": ["php"],
    "swift": ["swift"],
    "kotlin": ["kotlin"],
    "scala": ["scala"],
    
    # Frontend
    "react": ["react", "react.js", "reactjs"],
    "vue": ["vue", "vue.js"],
    "angular": ["angular", "angular.js"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "sass": ["sass", "scss"],
    "bootstrap": ["bootstrap"],
    
    # Backend
    "node.js": ["node.js", "nodejs", "node"],
    "express": ["express", "express.js"],
    "fastapi": ["fastapi"],
    "django": ["django"],
    "flask": ["flask"],
    "spring boot": ["spring boot", "spring"],
    "rest apis": ["rest api", "rest apis", "restful api", "restful apis", "rest"],
    
    # Databases
    "sql": ["sql", "mysql", "postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo"],
    "postgresql": ["postgresql", "postgres"],
    "redis": ["redis"],
    "elasticsearch": ["elasticsearch", "es"],
    
    # Cloud & DevOps
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure"],
    "gcp": ["gcp", "google cloud"],
    "jenkins": ["jenkins"],
    "git": ["git"],
    "github": ["github"],
    "gitlab": ["gitlab"],
    "ci/cd": ["ci/cd", "continuous integration", "continuous deployment"],
    
    # Data Science & ML
    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning", "dl", "neural network"],
    "data analysis": ["data analysis", "data analytics"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "tensorflow": ["tensorflow", "tf"],
    "pytorch": ["pytorch"],
    
    # Core Concepts
    "data structures": ["data structures", "dsa"],
    "algorithms": ["algorithms"],
    "oop": ["oop", "object oriented programming"],
    "operating systems": ["operating systems", "os"]
}

def extract_skills_from_text(text: str) -> List[str]:
    """
    Helper function to extract skills from a given text using word boundary matching.
    """
    if not text:
        return []
    
    text_lower = text.lower()
    found_skills = set()
    
    # Word boundary matching for phrases
    for skill, variants in SKILLS_DB.items():
        for variant in variants:
            # Use regex with word boundaries for accurate matching
            pattern = r'\b' + re.escape(variant) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill)
                break  # Found this skill, no need to check other variants
    
    return list(found_skills)

def extract_technical_skills_section(resume_text: str) -> str:
    """
    Extract the technical skills section from resume for more accurate extraction.
    Improved to handle common resume formats.
    """
    lines = resume_text.split('\n')
    tech_section_lines = []
    in_tech_section = False
    tech_keywords = [
        'technical skills', 'skills', 'technologies', 'tech stack', 
        'core competencies', 'programming languages', 'tools', 
        'frameworks', 'languages'
    ]
    
    # Also look for section headers with colons
    section_headers = ['technical skills:', 'skills:', 'technologies:', 'tech stack:']
    
    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        line_clean = line.strip()
        
        # Check if this line starts a skills section
        is_tech_section = False
        
        # Check for exact section headers
        if any(header in line_lower for header in section_headers):
            is_tech_section = True
        # Check for section keywords at the beginning of the line
        elif any(line_lower.startswith(keyword) for keyword in tech_keywords):
            is_tech_section = True
        # Check for bold/uppercase section headers (common in resumes)
        elif line_clean.isupper() and any(keyword in line_lower for keyword in tech_keywords):
            is_tech_section = True
        
        if is_tech_section and not in_tech_section:
            in_tech_section = True
            # Add the content of this line if it contains skills
            if ':' in line:
                # Extract content after colon
                content = line.split(':', 1)[1].strip()
                if content:
                    tech_section_lines.append(content)
            continue
        
        # If we're in a skills section, collect until next section
        if in_tech_section:
            # Stop if we hit another section header
            next_section = False
            next_section_keywords = ['experience', 'education', 'projects', 'work', 
                                     'certifications', 'achievements', 'publications']
            
            # Check if this line looks like a section header
            if len(line_clean) < 50:
                if any(keyword in line_lower for keyword in next_section_keywords):
                    next_section = True
                elif line_clean.isupper() and len(line_clean) < 30:
                    next_section = True
            
            if next_section:
                break
            
            # Collect non-empty lines that contain skills
            if line.strip() and not line.startswith('•') and not line.startswith('-'):
                # If line contains bullet points, split them
                if '•' in line or '-' in line:
                    parts = re.split(r'[•\-]', line)
                    for part in parts:
                        if part.strip():
                            tech_section_lines.append(part.strip())
                else:
                    tech_section_lines.append(line.strip())
    
    # Join all collected lines
    result = ' '.join(tech_section_lines)
    
    # If we didn't find a clear skills section, try a different approach
    if not result:
        # Look for lines that have skill-like patterns
        for line in lines:
            if ':' in line and any(keyword in line.lower() for keyword in ['languages', 'frameworks', 'tools']):
                result += line + ' '
    
    return result

def extract_skills_with_validation(resume_text: str, strict_mode: bool = True) -> Dict[str, Any]:
    """
    Extract skills with validation and confidence.
    If strict_mode is True, only extract skills from the skills section.
    """
    # Get the technical skills section first
    tech_section = extract_technical_skills_section(resume_text)
    
    if strict_mode and tech_section:
        # Strict mode: only use skills section
        section_skills = extract_skills_from_text(tech_section)
        
        # All skills get high confidence since they're from the skills section
        skills_with_confidence = {skill: 1.0 for skill in section_skills}
        
        return {
            "skills": sorted(skills_with_confidence.keys()),
            "confidence": skills_with_confidence,
            "found_in_skills_section": section_skills,
            "all_detected": section_skills,
            "source": "skills_section"
        }
    else:
        # Non-strict mode: use full text with confidence scoring
        full_text_skills = extract_skills_from_text(resume_text)
        section_skills = extract_skills_from_text(tech_section) if tech_section else []
        
        # Skills found in the technical skills section get higher confidence
        skills_with_confidence = {}
        for skill in full_text_skills:
            confidence = 0.6  # Base confidence
            if skill in section_skills:
                confidence = 1.0  # High confidence if in skills section
            skills_with_confidence[skill] = confidence
        
        # Sort by confidence and alphabetically
        sorted_skills = sorted(skills_with_confidence.items(), key=lambda x: (-x[1], x[0]))
        
        return {
            "skills": [skill for skill, _ in sorted_skills],
            "confidence": skills_with_confidence,
            "found_in_skills_section": section_skills,
            "all_detected": full_text_skills,
            "source": "full_text_with_confidence"
        }

def extract_skills(resume_text: str, threshold: float = 0.5, strict_mode: bool = True) -> List[str]:
    """
    Extract skills with better accuracy.
    Use strict_mode=True to only extract from skills section (recommended).
    """
    result = extract_skills_with_validation(resume_text, strict_mode=strict_mode)
    
    # Return only skills above confidence threshold
    return [
        skill for skill in result["skills"]
        if result["confidence"].get(skill, 0) >= threshold
    ]

def extract_skills_with_categories(resume_text: str, strict_mode: bool = True) -> Dict[str, Any]:
    """
    Extract skills organized by category.
    Returns skills grouped by their categories with confidence scores.
    """
    # First, extract skills with validation
    result = extract_skills_with_validation(resume_text, strict_mode=strict_mode)
    
    # Initialize categories
    skills_by_category = {}
    
    # Categorize each detected skill
    for skill in result["skills"]:
        # Find which category this skill belongs to
        for category, variants in SKILLS_DB.items():
            if skill in variants:
                if category not in skills_by_category:
                    skills_by_category[category] = []
                skills_by_category[category].append({
                    "skill": skill,
                    "confidence": result["confidence"].get(skill, 0.5),
                    "found_in_section": skill in result.get("found_in_skills_section", [])
                })
                break
    
    # Add summary statistics
    summary = {
        "total_skills": len(result["skills"]),
        "categories_found": len(skills_by_category),
        "high_confidence_skills": [
            skill for skill, conf in result["confidence"].items() 
            if conf >= 0.8
        ]
    }
    
    return {
        "skills_by_category": skills_by_category,
        "summary": summary,
        "all_skills": result["skills"],
        "confidence_scores": result["confidence"],
        "source": result.get("source", "unknown")
    }

def categorize_skills(skills: List[str]) -> Dict[str, List[str]]:
    """
    Categorize a list of skills based on SKILLS_DB.
    """
    # Create reverse mapping: skill -> category
    skill_to_category = {}
    for category, variants in SKILLS_DB.items():
        for skill in variants:
            skill_to_category[skill] = category
    
    # Categorize each skill
    categories = {}
    for skill in skills:
        category = skill_to_category.get(skill, "other")
        if category not in categories:
            categories[category] = []
        categories[category].append(skill)
    
    return categories
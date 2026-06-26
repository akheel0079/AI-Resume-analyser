# app/main.py
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional, List
import os
import tempfile
import logging
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware
from app.services.parser import extract_text_from_pdf
from app.services.nlp import extract_skills, extract_skills_with_categories
from app.services.matcher import match_resume_to_job

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Resume Analyzer",
    description="Advanced resume analysis and job matching system",
    version="2.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure upload settings
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {".pdf"}

@app.get("/")
def home():
    return {
        "message": "AI Resume Analyzer is running",
        "version": "2.0.0",
        "endpoints": {
            "/upload": "Upload and analyze a resume",
            "/match": "Match resume against job description",
            "/analyze": "Detailed resume analysis",
            "/batch-match": "Batch match multiple resumes"
        }
    }
# app/main.py - Update the upload endpoint

@app.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    include_context: bool = False,
    strict_mode: bool = True
):
    """Upload a resume and extract skills."""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        # Check file extension
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {ALLOWED_EXTENSIONS}"
            )
        
        # Check file size
        file_content = await file.read()
        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024}MB"
            )
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp_file:
            tmp_file.write(file_content)
            tmp_path = tmp_file.name
        
        try:
            # Extract text
            extracted_text = extract_text_from_pdf(tmp_path)
            
            if not extracted_text or not extracted_text.strip():
                raise HTTPException(status_code=400, detail="No text could be extracted from the PDF")
            
            # Extract skills based on mode
            if include_context:
                skills_result = extract_skills_with_categories(extracted_text, strict_mode=strict_mode)
                skills = skills_result["all_skills"]
                skills_by_category = skills_result["skills_by_category"]
                summary = skills_result["summary"]
            else:
                skills = extract_skills(extracted_text, strict_mode=strict_mode)
                skills_by_category = {}
                summary = {"total_skills": len(skills)}
            
            response = {
                "filename": file.filename,
                "skills": skills,
                "text_preview": extracted_text[:500],
                "text_length": len(extracted_text),
                "timestamp": datetime.now().isoformat(),
                "strict_mode": strict_mode
            }
            
            if include_context:
                response["skills_by_category"] = skills_by_category
                response["summary"] = summary
            
            logger.info(f"Successfully processed {file.filename} - Found {len(skills)} skills")
            return response
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error processing file: {str(e)}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
        
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in upload endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

# app/main.py - Update the match endpoint with better error handling

@app.post("/match")
async def match_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...),
    use_enhanced_matching: bool = True,
    strict_mode: bool = True
):
    """Match a resume against a job description."""
    try:
        # Log incoming request
        logger.info(f"Received match request - File: {file.filename}, Job desc length: {len(job_description)}")
        
        # Validate inputs
        if not file:
            raise HTTPException(status_code=400, detail="No file provided")
        
        if not file.filename:
            raise HTTPException(status_code=400, detail="File has no filename")
        
        if not job_description or len(job_description.strip()) < 10:
            raise HTTPException(status_code=400, detail="Job description is too short (minimum 10 characters)")
        
        # Validate file type
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {ALLOWED_EXTENSIONS}"
            )
        
        # Save uploaded file
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024}MB"
            )
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp_file:
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            # Extract resume text
            extracted_text = extract_text_from_pdf(tmp_path)
            
            if not extracted_text or not extracted_text.strip():
                raise HTTPException(status_code=400, detail="No text could be extracted from the PDF")
            
            logger.info(f"Extracted text length: {len(extracted_text)} characters")
            
            # Extract skills from both
            resume_skills = extract_skills(extracted_text, strict_mode=strict_mode)
            job_skills = extract_skills(job_description, strict_mode=False)
            
            logger.info(f"Resume skills found: {len(resume_skills)}, Job skills found: {len(job_skills)}")
            
            # Calculate match
            if use_enhanced_matching:
                match_result = match_resume_to_job(
                    extracted_text,
                    job_description,
                    resume_skills,
                    job_skills
                )
                
                response = {
                    "match_score": round(match_result["overall_score"] * 100, 2),
                    "semantic_score": round(match_result["semantic_score"] * 100, 2),
                    "skill_score": round(match_result["skill_score"] * 100, 2),
                    "resume_skills": resume_skills,
                    "job_skills": job_skills,
                    "skill_match": match_result["skill_match_details"],
                    "recommendations": generate_recommendations(match_result),
                    "strict_mode": strict_mode
                }
                
                logger.info(f"Match successful - Score: {response['match_score']}%")
                return response
            else:
                from app.services.matcher import match_resume_to_job_simple
                score = match_resume_to_job_simple(extracted_text, job_description)
                
                return {
                    "match_score": round(score * 100, 2),
                    "resume_skills": resume_skills,
                    "job_skills": job_skills,
                    "filtered_resume_skills": [
                        skill for skill in resume_skills if skill in job_skills
                    ]
                }
        
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error processing match: {str(e)}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"Error processing match: {str(e)}")
        
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in match endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
@app.post("/analyze")
async def analyze_resume(file: UploadFile = File(...), strict_mode: bool = True):
    """
    Perform detailed analysis of a resume.
    """
    ext = os.path.splitext(file.filename)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_path = tmp_file.name
    
    try:
        extracted_text = extract_text_from_pdf(tmp_path)
        
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="No text extracted from PDF")
        
        # Extract skills with categories and confidence
        skills_result = extract_skills_with_categories(extracted_text, strict_mode=strict_mode)
        
        # Simple text analysis
        words = extracted_text.split()
        sentences = extracted_text.split('.')
        
        analysis = {
            "filename": file.filename,
            "text_length": {
                "characters": len(extracted_text),
                "words": len(words),
                "sentences": len(sentences)
            },
            "skills_analysis": skills_result,
            "text_preview": extracted_text[:1000],
            "timestamp": datetime.now().isoformat(),
            "strict_mode": strict_mode
        }
        
        return analysis
    
    except Exception as e:
        logger.error(f"Error analyzing resume: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error analyzing resume: {str(e)}")
    
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@app.post("/batch-match")
async def batch_match_resumes(
    files: List[UploadFile] = File(...),
    job_description: str = Form(...),
    strict_mode: bool = True
):
    """
    Match multiple resumes against a job description.
    """
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 files per batch")
    
    results = []
    
    for file in files:
        ext = os.path.splitext(file.filename)[1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            extracted_text = extract_text_from_pdf(tmp_path)
            resume_skills = extract_skills(extracted_text, strict_mode=strict_mode)
            job_skills = extract_skills(job_description, strict_mode=False)
            
            match_result = match_resume_to_job(
                extracted_text,
                job_description,
                resume_skills,
                job_skills
            )
            
            results.append({
                "filename": file.filename,
                "match_score": round(match_result["overall_score"] * 100, 2),
                "skill_match_percentage": round(match_result["skill_score"] * 100, 2),
                "semantic_match_percentage": round(match_result["semantic_score"] * 100, 2),
                "matched_skills": match_result["skill_match_details"].get("matched_skills", [])
            })
        
        except Exception as e:
            logger.error(f"Error processing {file.filename}: {str(e)}")
            results.append({
                "filename": file.filename,
                "error": str(e)
            })
        
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    # Sort by match score
    results.sort(key=lambda x: x.get("match_score", 0), reverse=True)
    
    return {
        "job_description_preview": job_description[:200],
        "total_resumes": len(files),
        "results": results
    }

def generate_recommendations(match_result: dict) -> dict:
    """
    Generate improvement recommendations based on match result.
    """
    recommendations = {
        "strengths": [],
        "areas_for_improvement": [],
        "suggested_skills": []
    }
    
    # Add strengths
    if match_result["skill_score"] > 0.7:
        recommendations["strengths"].append("Strong skill alignment with job requirements")
    elif match_result["skill_score"] > 0.5:
        recommendations["strengths"].append("Good skill match, but some gaps exist")
    
    if match_result["semantic_score"] > 0.7:
        recommendations["strengths"].append("Resume content strongly aligns with job description")
    elif match_result["semantic_score"] > 0.5:
        recommendations["strengths"].append("Resume content moderately aligns with job description")
    
    # Areas for improvement
    skill_details = match_result.get("skill_match_details", {})
    missing_skills = skill_details.get("missing_skills", [])
    
    if missing_skills:
        recommendations["areas_for_improvement"].append(
            f"Missing {len(missing_skills)} key skills from job description"
        )
        recommendations["suggested_skills"] = missing_skills[:5]  # Top 5 missing skills
    
    if match_result["semantic_score"] < 0.5:
        recommendations["areas_for_improvement"].append(
            "Resume content doesn't strongly match job description language"
        )
        recommendations["areas_for_improvement"].append(
            "Consider using more keywords and phrases from the job description"
        )
    
    if not recommendations["strengths"]:
        recommendations["strengths"].append("Consider highlighting your relevant skills more prominently")
    
    return recommendations
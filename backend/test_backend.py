# test_backend.py
import requests
import sys

def test_match():
    """Test the match endpoint"""
    url = "http://localhost:8000/match"
    
    # Path to your PDF file
    pdf_path = input("Enter path to PDF resume: ")
    
    # Job description
    job_desc = input("Enter job description (or press Enter for default): ")
    if not job_desc:
        job_desc = "Looking for a Software Engineer with Python, React, Docker, and REST APIs"
    
    try:
        with open(pdf_path, 'rb') as f:
            files = {'file': f}
            data = {'job_description': job_desc}
            
            print(f"Sending request to {url}...")
            response = requests.post(url, files=files, data=data, params={'strict_mode': 'true'})
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n✅ Match Successful!")
                print(f"Match Score: {result.get('match_score')}%")
                print(f"Semantic Score: {result.get('semantic_score')}%")
                print(f"Skill Score: {result.get('skill_score')}%")
                print(f"\nResume Skills: {len(result.get('resume_skills', []))}")
                print(f"Job Skills: {len(result.get('job_skills', []))}")
            else:
                print(f"\n❌ Error: {response.text}")
                
    except FileNotFoundError:
        print(f"File not found: {pdf_path}")
    except requests.exceptions.ConnectionError:
        print("Cannot connect to backend. Make sure it's running on port 8000")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_match()
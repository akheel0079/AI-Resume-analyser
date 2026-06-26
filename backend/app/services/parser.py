# app/services/parser.py
import pdfplumber
import re
from typing import Optional

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF file with better formatting preservation.
    """
    text = ""
    
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    # Clean the extracted text
    text = clean_extracted_text(text)
    
    return text

def clean_extracted_text(text: str) -> str:
    """
    Clean extracted PDF text which often has formatting issues.
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\n\s*\n', '\n', text)
    
    # Fix hyphenated words
    text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
    
    # Remove page numbers and common PDF artifacts
    text = re.sub(r'\n\d+\n', '\n', text)
    
    # Remove carriage returns
    text = text.replace('\r', '')
    
    # Normalize multiple spaces
    text = re.sub(r' +', ' ', text)
    
    return text.strip()

def extract_text_from_txt(file_path: str) -> str:
    """
    Extract text from TXT file (for future compatibility).
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        raise Exception(f"Error reading text file: {str(e)}")
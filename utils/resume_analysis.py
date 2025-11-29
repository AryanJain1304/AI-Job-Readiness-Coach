from .ollama_client import ollama_query
import json

def analyze_resume(text, job_role):
    prompt = f"""
You are an expert resume reviewer. Analyze the following resume text and provide:

1. Missing or weak skills for the role: {job_role}
2. Vague statements to improve
3. Formatting issues
4. Concrete recommendations

Resume:
{text}
"""
    return ollama_query(prompt)

def extract_name_and_stream(resume_text):
    """
    Extract candidate name and main stream/field of work from resume using LLM.
    Returns a dictionary: {"name": ..., "stream": ...}
    """
    prompt = f"""
You are an expert recruiter. Extract the following from the resume:

1. Candidate full name
2. Main stream / field of work / profession

Return only JSON in this format:
{{
  "name": "...",
  "stream": "..."
}}

Resume:
{resume_text}
"""
    result = ollama_query(prompt)

    try:
        data = json.loads(result)
        return {
            "name": data.get("name", "N/A"),
            "stream": data.get("stream", "N/A")
        }
    except:
        return {"name": "N/A", "stream": "N/A"}

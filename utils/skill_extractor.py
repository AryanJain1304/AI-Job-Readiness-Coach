from .ollama_client import ollama_query
import json

def extract_skills_from_text_llm(text, context="resume", top_n=5):
    """
    Extract top technical skills from resume or JD using LLM.
    Returns a list of strings.
    """
    prompt = f"""
You are an expert HR recruiter. Extract the top {top_n} technical skills from the following {context}.
Return only the skills as a JSON array of strings, without any explanation.

{text}
"""
    result = ollama_query(prompt)

    try:
        skills = json.loads(result)
        if isinstance(skills, list):
            return skills
    except:
        skills = [s.strip() for s in result.split(",") if s.strip()]
        return skills

    return []
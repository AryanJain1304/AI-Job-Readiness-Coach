import re
from collections import Counter

def extract_ats_score(text):
    """
    Robustly extract Skill Match / ATS score from Resume Analyzer output.
    Handles Markdown, line breaks, bullets, etc.
    """
    lines = text.splitlines()
    for line in lines:
        if "Skill Match Score" in line:
            match = re.search(r"(\d{1,3})", line)
            if match:
                score = int(match.group(1))
                if 0 <= score <= 100:
                    return score
    return None

def extract_resume_skills(text):
    """
    Extract matched and missing skills from Resume Analyzer output.
    Handles bullet points / multiline text.
    """
    matched_skills = []
    missing_skills = []

    lines = text.splitlines()
    mode = None
    for line in lines:
        line_clean = line.strip("-*• ").strip()
        if "Matched Skills" in line:
            mode = "matched"
            continue
        elif "Missing / Weak Skills" in line:
            mode = "missing"
            continue
        elif line_clean == "":
            mode = None
            continue

        if mode == "matched" and line_clean:
            matched_skills.append(line_clean)
        elif mode == "missing" and line_clean:
            missing_skills.append(line_clean)

    return {
        "matched": matched_skills,
        "missing": missing_skills
    }

def extract_skills_from_text(text, top_n=5):
    """
    Extract top N likely technical skills from resume or JD.
    Filters generic words dynamically.
    """
    stopwords = set([
        "and", "or", "the", "with", "for", "in", "of", "on", "a", "an", 
        "to", "your", "you", "as", "at", "by", "is", "are", "be", "will",
        "skills", "experience", "responsibilities", "role", "knowledge",
        "data", "concepts", "ability", "team", "project", "including",
        "tools", "technologies", "work", "requirements", "years", "level",
        "tasks", "perform", "responsible"
    ])

    words = re.findall(r"\b[a-zA-Z0-9+#]+\b", text)

    filtered = []
    for w in words:
        if w.lower() in stopwords or len(w) < 2:
            continue
        if w[0].isupper() or w.isupper() or re.search(r'\d|[+#]', w):
            filtered.append(w)

    counter = Counter(filtered)
    top_skills = [skill for skill, _ in counter.most_common(top_n)]
    return top_skills

import re

def extract_skill_match_score(text):
    """
    Extract the LLM-provided Skill Match Score from output.
    """
    match = re.search(r"Skill Match Score.*?(\d{1,3})", text)
    if match:
        score = int(match.group(1))
        return min(max(score, 0), 100)
    return 0


def compute_experience_score(text):
    """
    Compute experience match from positive/negative indicators.
    """
    negatives = ["lack", "insufficient", "no experience", "weak", "missing experience"]
    positives = ["strong experience", "relevant experience", "good experience"]

    neg_count = sum(text.lower().count(n) for n in negatives)
    pos_count = sum(text.lower().count(p) for p in positives)

    raw_score = 50 + (pos_count * 10) - (neg_count * 10)
    return min(max(raw_score, 0), 100)


def compute_skill_coverage_score(matched_skills, missing_skills):
    """
    Skill coverage based on matched vs missing.
    """
    total = len(matched_skills) + len(missing_skills)
    if total == 0:
        return 50
    return int((len(matched_skills) / total) * 100)


def compute_formatting_score(text):
    """
    Score formatting quality (the fewer issues, the higher the score).
    """
    formatting_keywords = ["formatting", "alignment", "spacing", "unclear", "layout"]

    issue_count = sum(text.lower().count(k) for k in formatting_keywords)
    score = 100 - issue_count * 10
    return min(max(score, 0), 100)


def compute_structure_score(resume_text):
    """
    Score based on presence of required resume sections.
    """
    sections = ["summary", "education", "experience", "skills", "projects"]

    found = sum(1 for s in sections if s in resume_text.lower())
    return int((found / len(sections)) * 100)


def compute_final_ats(resume_analysis_output, resume_raw_text, matched_skills, missing_skills):
    """
    Combine all scores with weighted formula.
    """

    skill_match = extract_skill_match_score(resume_analysis_output)
    exp_score = compute_experience_score(resume_analysis_output)
    coverage_score = compute_skill_coverage_score(matched_skills, missing_skills)
    formatting_score = compute_formatting_score(resume_analysis_output)
    structure_score = compute_structure_score(resume_raw_text)

    final_ats = (
        0.40 * skill_match +
        0.25 * exp_score +
        0.20 * coverage_score +
        0.10 * formatting_score +
        0.05 * structure_score
    )

    return int(final_ats)

# AI Job Readiness Coach

An interactive Streamlit web application powered by local LLMs (via Ollama) to help users improve job readiness through resume analysis, mock interviews, writing enhancement, and personalized learning paths.


## Features
### Resume Analyzer
 - Upload PDF/TXT resume
 - Paste job description
 - LLM-powered extraction of:
 - Skill Match Score (0–100)
 - Matched vs Missing Skills
 - Experience gap analysis
 - Formatting issues
 - Tailored recommendations

### Mock Interview
 - Realistic HR questions
 - Browser text-to-speech for asking questions
 - Voice input (Google Speech Recognition)
 - LLM-based scoring:
 - Clarity
 - Coherence
 - Vocabulary Diversity
 - Filler Words
 - Strengths & weaknesses
 - Improved answer suggestions

### Writing Assistant

Rewrite:

 - Emails

 - Cover letters

 - LinkedIn bios

 - Introductions

### Feedback Dashboard

 - ATS-style resume scoring

 - Communication radar chart

 - Technical skills radar (Resume vs JD)

 - Metrics extracted from LLM interview feedback

 - Strengths, weaknesses & improvement recommendations

### Adaptive Learning Path

 - Personalized short actionable tasks

 - Interactive checkboxes

 - Progress tracking

## Tech Stack

- [Streamlit](https://streamlit.io/) — UI and interaction  
- [Ollama](https://ollama.ai/) — Local LLM serving API
- [PyPDF2](https://pypi.org/project/PyPDF2/) — PDF parsing  



## Requirements

- **Python 3.10+**
- **Streamlit**
- **Requests**
- **Pandas**
- **SpeechRecognition**
- **PyPDF2**
- **Matplotlib**
- **NumPy**
- **Ollama** (with a supported LLM like `mistral`, `llama2`, etc.)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/AryanJain1304/AI-Job-Readiness-Coach.git
cd AI-Job-Readiness-Coach
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Install and run Ollama
- Download Ollama from https://ollama.ai

- Start Ollama and pull your preferred model:
```bash
ollama pull llama3.2
```
- Ensure Ollama is running:
```bash
ollama run llama3.2
```

## Folder Structure
```bash
AI-Job-Readiness-Coach/
│
├─ app.py
├─ utils
├── ollama_client.py
    ├── analysis_extractors.py
    ├── feedback.py
    ├── ollama_client.py
    ├── skill_extractor.py
    └── resume_analysis.py 
└─ README.md
```

## Usage
Once setup is complete, launch the Streamlit app:
```bash
streamlit run app.py
```
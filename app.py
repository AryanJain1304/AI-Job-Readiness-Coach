import streamlit as st
from utils.feedback import compute_metrics, extract_llm_scores
from utils.ollama_client import ollama_query, ollama_stream
import pandas as pd
import PyPDF2
import speech_recognition as sr
import random
from utils.resume_analysis import extract_name_and_stream
import matplotlib.pyplot as plt
import numpy as np
from utils.skill_extractor import extract_skills_from_text_llm
from utils.analysis_extractors import extract_resume_skills, compute_final_ats
import re

st.set_page_config(page_title="AI Job Readiness Coach", layout="wide")

st.title("🧠 AI-Powered Job Readiness Coach")

tabs = st.tabs(["Resume Analyzer", "Mock Interview", "Writing Assistant", "Feedback Dashboard", "Learning Path"])

# ============================
# 1. Resume Analyzer (UPDATED)
# ============================
with tabs[0]:
    st.header("📄 Resume Skill Gap Analyzer")

    st.subheader("Step 1: Upload Resume")
    uploaded = st.file_uploader("Upload Resume (TXT or PDF)", type=["txt", "pdf"])

    resume_text = ""
    if uploaded:
        if uploaded.type == "application/pdf":
            pdf = PyPDF2.PdfReader(uploaded)
            resume_text = " ".join(page.extract_text() for page in pdf.pages)
        else:
            resume_text = uploaded.read().decode("utf-8")

    st.subheader("Step 2: Paste Job Description")
    jd_text = st.text_area("Paste the full JD here")

    if st.button("Analyze Resume Against JD"):
        if resume_text and jd_text:
            with st.spinner("Analyzing resume–JD match..."):
                
                from utils.ollama_client import ollama_query

                prompt = f"""
You are an expert HR recruiter and resume evaluator. Compare the following RESUME with the given JOB DESCRIPTION.

Provide:

1. **Skill Match Score** (0–100)
2. **Matched Skills**
3. **Missing / Weak Skills for this JD**
4. **Experience Gap Analysis**
5. **Coverage of Responsibilities**
6. **Formatting / clarity issues in the resume**
7. **How to tailor the resume to match this JD better**
8. **Rewrite 3 key bullet points to better match the JD**

### RESUME:
{resume_text}

### JOB DESCRIPTION:
{jd_text}
"""
            st.subheader("🧠 Resume–JD Match Analysis")

            placeholder = st.empty()
            full_text = ""

            for chunk in ollama_stream(prompt):
                full_text += chunk
                placeholder.markdown(full_text)
            
            st.session_state.resume_analysis_output = full_text
            st.session_state.jd_text = jd_text

        else:
            st.warning("Please upload a resume AND paste the JD.")

# ============================
# 2. Mock Interview
# ============================
def speak_in_browser(text):
    html_code = f"""
    <script>
        var msg = new SpeechSynthesisUtterance("{text}");
        window.speechSynthesis.speak(msg);
    </script>
    """
    st.components.v1.html(html_code, height=0, width=0)

with tabs[1]:
    st.header("🎤 Mock Interview Simulator")

    num_questions = st.number_input(
        "Number of questions", min_value=1, max_value=10, value=3, step=1
    )

    if "interview_started" not in st.session_state:
        st.session_state.interview_started = False
    if "mock_questions" not in st.session_state:
        st.session_state.mock_questions = []
        st.session_state.mock_answers = []
        st.session_state.current_question_idx = 0
        st.session_state.question_spoken = False
        st.session_state.interview_feedback_full = ""
        st.session_state.interview_feedback = ""
        st.session_state.interview_metrics = {}

    if st.session_state.interview_started:
        if st.button("🔄 Restart Mock Interview"):
            st.session_state.interview_started = False
            st.session_state.mock_questions = []
            st.session_state.mock_answers = []
            st.session_state.current_question_idx = 0
            st.session_state.question_spoken = False
            st.session_state.interview_feedback = ""
            st.session_state.interview_feedback_full = ""
            st.session_state.interview_metrics = {}
            st.rerun()
            
    if not st.session_state.interview_started:
        if st.button("Start Mock Interview"):
            hr_questions = [
                "Introduce yourself",
                "What are your strengths?",
                "What are your weaknesses?",
                "Why do you want this job?",
                "Where do you see yourself in 5 years?",
                "Why should we hire you?",
                "Describe a challenge you faced and how you overcame it",
                "Tell me about a time you worked in a team",
                "What motivates you?"
            ]

            random.shuffle(hr_questions)
            st.session_state.mock_questions = hr_questions[:num_questions]
            st.session_state.mock_answers = [""] * num_questions
            st.session_state.current_question_idx = 0
            st.session_state.question_spoken = False
            st.session_state.interview_feedback_full = ""
            st.session_state.interview_feedback = ""
            st.session_state.interview_metrics = {}
            st.session_state.interview_started = True
            st.rerun()

    if st.session_state.interview_started and len(st.session_state.mock_questions) > 0:
        q_idx = st.session_state.current_question_idx

        if q_idx >= len(st.session_state.mock_questions):
            st.success("All questions completed! Evaluating your answers...")

            evaluation_prompt = ""
            for i, (q, a) in enumerate(zip(st.session_state.mock_questions, st.session_state.mock_answers)):
                evaluation_prompt += f"Question {i+1}: {q}\nAnswer: {a}\n\n"
            evaluation_prompt += """
For each answer, give:
- Clarity score (1–10)
- Coherence score (1–10)
- Vocabulary diversity (1–10)
- Filler word frequency
- Strengths
- Weaknesses
- Improved version of the answer
"""

            placeholder = st.empty()
            full_eval_text = ""
            for chunk in ollama_stream(evaluation_prompt):
                full_eval_text += chunk
                placeholder.markdown(full_eval_text)

            metrics_list = [compute_metrics(a) for a in st.session_state.mock_answers]
            df_metrics = pd.DataFrame(metrics_list)
            avg_metrics = df_metrics.mean().to_dict()

            st.session_state.interview_feedback = full_eval_text
            st.session_state.interview_feedback_full = full_eval_text
            st.session_state.interview_metrics = avg_metrics

        else:
            current_q = st.session_state.mock_questions[q_idx]
            st.subheader(f"Question {q_idx + 1}: {current_q}")

            if not st.session_state.question_spoken:
                speak_in_browser(current_q)
                st.session_state.question_spoken = True

            st.info("🎙️ When ready, click below to start speaking your answer")
            if st.button("🎤 Start Recording Answer", key=f"rec_{q_idx}"):
                recognizer = sr.Recognizer()
                with sr.Microphone() as source:
                    st.info("Listening... speak now")
                    audio = recognizer.listen(source)
                try:
                    spoken_text = recognizer.recognize_google(audio)
                    st.success("📝 Transcript captured!")
                    st.write(spoken_text)
                    st.session_state.mock_answers[q_idx] = spoken_text

                    st.session_state.current_question_idx += 1
                    st.session_state.question_spoken = False
                    st.rerun()

                except sr.UnknownValueError:
                    st.error("Sorry, I could not understand the audio. Please try again.")
                except sr.RequestError:
                    st.error("Speech recognition service unavailable.")

# ============================
# 3. Writing Assistant
# ============================
with tabs[2]:
    st.header("✍️ Professional Writing Assistant")
    purpose = st.selectbox("Purpose", ["Email", "Cover Letter", "Self Introduction", "LinkedIn Bio"])

    user_text = st.text_area("Write or paste your text here")

    if st.button("Rewrite"):
        if user_text:

            st.subheader("✨ Improved Version")

            placeholder = st.empty()
            full_text = ""

            prompt = f"""
            Rewrite the text with improved clarity, tone, and professionalism.
            Purpose: {purpose}

            Original:
            {user_text}

            Return:
            1. Improved version
            2. Key issues and how to fix them
            """

            for chunk in ollama_stream(prompt):
                full_text += chunk
                placeholder.markdown(full_text)

        else:
            st.warning("Please enter text.")


candidate_info = extract_name_and_stream(resume_text)
candidate_name = candidate_info.get("name", "N/A")
candidate_stream = candidate_info.get("stream", "N/A")

# ============================
# 4. Feedback Dashboard
# ============================
with tabs[3]:
    st.header("📈 AI Job Readiness Feedback Dashboard")

    # -----------------------
    # 1️⃣ Check data availability
    # -----------------------
    
    if "resume_analysis_output" not in st.session_state:
        st.warning("⚠️ Resume analysis not available. Please run Resume Analyzer first.")
        st.stop()
    interview_text = st.session_state.get("interview_feedback_full", "")
    interview_metrics = extract_llm_scores(interview_text)

    if not interview_metrics or all(v == 0 for v in interview_metrics.values()):
        st.warning("⚠️ Mock interview not completed yet. Please complete an interview first.")
        st.stop()
    if "jd_text" not in st.session_state:
        st.warning("⚠️ JD text not available.")
        st.stop()

    resume_text = st.session_state.resume_analysis_output
    jd_text = st.session_state.jd_text
    interview_metrics = st.session_state.interview_metrics
    feedback_full = st.session_state.get("interview_feedback_full", "")

    # -----------------------
    # 2️⃣ ATS Resume Score
    # -----------------------
    resume_analysis_output = st.session_state.resume_analysis_output
    resume_skills = extract_resume_skills(resume_analysis_output)
    matched_skills = resume_skills.get("matched", [])
    missing_skills = resume_skills.get("missing", [])


    ats_score = compute_final_ats(
        resume_analysis_output,
        resume_text,
        matched_skills,
        missing_skills
    )

    st.session_state.ats_score = ats_score

    col1, col2 = st.columns([1, 1]) 
    with col1:
        st.subheader(f"👤 Name: {candidate_name}")
    with col2:
        st.subheader(f"**Stream:** {candidate_stream}")

    st.subheader(f"📄 ATS Resume Score: {ats_score}/100" if ats_score else "📄 ATS Resume Score: N/A")
    st.markdown("---")

    # -----------------------
    # 3️⃣ Communication Radar
    # -----------------------
    labels_comm = ["Clarity", "Coherence", "Vocabulary", "Filler Words", "Phrasing Quality"]

    clarity = interview_metrics.get("clarity", 5)
    coherence = interview_metrics.get("coherence", 5)
    vocab = interview_metrics.get("vocab_diversity", 1) * 10
    filler = max(1, 10 - interview_metrics.get("filler_count", 0))
    phrasing_quality = 8 if "Improved version" in feedback_full else 5

    values_comm = [clarity, coherence, vocab, filler, phrasing_quality]
    values_comm += values_comm[:1]
    angles_comm = np.linspace(0, 2 * np.pi, len(values_comm))

    # -----------------------
    # 4️⃣ Technical Skills Radar (LLM-based)
    # -----------------------
    resume_skills = extract_skills_from_text_llm(resume_text, context="resume", top_n=5)
    jd_skills = extract_skills_from_text_llm(jd_text, context="JD", top_n=5)

    labels_skills = list(set(resume_skills + jd_skills))
    values_resume_skills = [1 if s in resume_skills else 0 for s in labels_skills]
    values_jd_skills = [1 if s in jd_skills else 0 for s in labels_skills]

    values_resume_skills += values_resume_skills[:1]
    values_jd_skills += values_jd_skills[:1]
    angles_skills = np.linspace(0, 2 * np.pi, len(values_resume_skills))

    # -----------------------
    # Side-by-side charts
    # -----------------------
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🗣️ Communication Metrics")
        fig1, ax1 = plt.subplots(figsize=(4,4), subplot_kw={"projection": "polar"})
        ax1.plot(angles_comm, values_comm, marker='o')
        ax1.fill(angles_comm, values_comm, alpha=0.25)
        ax1.set_xticks(angles_comm[:-1])
        ax1.set_xticklabels(labels_comm)
        ax1.set_yticks(range(0, 11, 2))
        st.pyplot(fig1, clear_figure=True)

    with col2:
        st.subheader("🧠 Technical Skills (Resume vs JD)")
        fig2, ax2 = plt.subplots(figsize=(4,4), subplot_kw={"projection": "polar"})
        ax2.plot(angles_skills, values_resume_skills, label="Resume")
        ax2.fill(angles_skills, values_resume_skills, alpha=0.25)
        ax2.plot(angles_skills, values_jd_skills, label="JD")
        ax2.fill(angles_skills, values_jd_skills, alpha=0.25)
        ax2.set_xticks(angles_skills[:-1])
        ax2.set_xticklabels(labels_skills)
        ax2.legend(loc="upper right")
        st.pyplot(fig2, clear_figure=True)

    st.markdown("---")

    # -----------------------
    # 5️⃣ Structured Overview of User Performance
    # -----------------------
    st.subheader("📌 Performance & Progress Overview")

    performance_metrics = {
        "ATS Resume Score": ats_score or 0,
        "Clarity": clarity * 10,
        "Coherence": coherence * 10,
        "Vocabulary Diversity": min(vocab * 10, 100),
        "Phrasing Quality": phrasing_quality * 10
    }

    for metric, value in performance_metrics.items():
        st.markdown(f"**{metric}**")
        st.progress(int(value))

    st.markdown("---")

    st.subheader("**Top Technical Skills (Resume vs JD)**")

    skills_df = pd.DataFrame({
        "Skill": list(set(resume_skills + jd_skills)),
        "In Resume": [ "✅" if s in resume_skills else "❌" for s in set(resume_skills + jd_skills)],
        "In JD": [ "✅" if s in jd_skills else "❌" for s in set(resume_skills + jd_skills)]
    })
    st.table(skills_df)

    st.markdown("---")

    st.subheader("📋 Feedback Highlights")

    resume_text = st.session_state.get("resume_analysis_output", "")
    interview_text = st.session_state.get("interview_feedback_full", "")
    jd_text = st.session_state.get("jd_text", "")

    if not resume_text and not interview_text:
        st.info("Complete a resume analysis and/or a mock interview first to see feedback.")
    else:
        feedback_placeholder = st.empty()
        full_feedback_text = ""

        prompt = f"""
    You are an expert career coach. Generate a comprehensive feedback report.

    Use the following information:

    Resume Analysis:
    {resume_text}

    Job Description:
    {jd_text}

    Mock Interview Evaluation:
    {interview_text}

    Provide a structured summary including:
    1. Strengths
    2. Weaknesses / Skill Gaps
    3. Communication Feedback
    4. Recommendations to improve resume and interview performance
    """

        for chunk in ollama_stream(prompt):
            full_feedback_text += chunk
            feedback_placeholder.markdown(full_feedback_text)

        st.session_state.feedback_highlights = full_feedback_text

# ============================
# 5. Learning Path
# ============================
with tabs[4]:
    st.header("📚 Adaptive Learning Path")
    st.info("Check off tasks as you complete them. Progress is tracked automatically.")

    resume_feedback = st.session_state.get("resume_analysis_output", "")
    interview_feedback = st.session_state.get("interview_feedback_full", "")
    ats_score = st.session_state.get("ats_score", "N/A")
    feedback_history = f"""
Resume Feedback:
{resume_feedback}

Interview Feedback:
{interview_feedback}

ATS Score: {ats_score}
"""

    placeholder = st.empty()

    if "learning_path_output" not in st.session_state:
        if feedback_history.strip():

            full_text = ""
            for chunk in ollama_stream(f"""
You are an expert career coach. Based on the user's feedback from resume and mock interviews,
generate a **customized set of next-step learning tasks**. Focus on actionable, short-term tasks
that improve skills, communication, and resume alignment.

Feedback context:
{feedback_history}

Return as a numbered list of tasks, each 3-7 words long, actionable, clear, and concise.
"""):
                full_text += chunk
                placeholder.markdown(full_text)

            st.session_state.learning_path_output = full_text
        else:
            st.warning("No feedback available from previous tabs.")
            st.stop()
    else:
        full_text = st.session_state.learning_path_output

    tasks = re.findall(r'\d+\.\s*(.+)', full_text)

    if "learning_path_done" not in st.session_state:
        st.session_state.learning_path_done = [False] * len(tasks)

    def render_tasks_with_checkboxes():
        completed = 0
        for i, task in enumerate(tasks):
            col1, col2 = st.columns([0.05, 0.95])
            with col1:
                st.session_state.learning_path_done[i] = st.checkbox("", value=st.session_state.learning_path_done[i], key=f"task_{i}")
            with col2:
                st.markdown(f"{i+1}. {task}")
            if st.session_state.learning_path_done[i]:
                completed += 1

        if tasks:
            progress = int((completed / len(tasks)) * 100)
            st.progress(progress)
            st.markdown(f"**Progress:** {completed} of {len(tasks)} tasks completed ({progress}%)")

    placeholder.empty()
    render_tasks_with_checkboxes()

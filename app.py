import streamlit as st
import plotly.graph_objects as go
import tempfile
import os
import time
from matcher import match_resume_to_jd
from extras import generate_pdf



st.set_page_config(page_title="AI Resume Matcher", layout="wide")

st.markdown("""
<style>
/* ---------- APP BACKGROUND ---------- */
.stApp {
    background: linear-gradient(135deg, #5b6ee1 0%, #8b5cf6 45%, #ec4899 100%);
    color: white;
}

/* ---------- MAIN SPACING ---------- */
.block-container {
    padding-top: 1rem;
    padding-bottom: 1.5rem;
    max-width: 1400px;
}

/* ---------- HIDE DEFAULT STREAMLIT HEADER GAP ---------- */
header[data-testid="stHeader"] {
    background: transparent;
}

/* ---------- SIDEBAR ---------- */
section[data-testid="stSidebar"] {
    background: rgba(28, 24, 74, 0.85);
    border-right: 1px solid rgba(255,255,255,0.08);
    backdrop-filter: blur(14px);
}

section[data-testid="stSidebar"] > div {
    padding-top: 1rem;
}

/* ---------- TITLES ---------- */
.hero-title {
    font-size: 4rem;
    font-weight: 800;
    text-align: center;
    color: #ffffff;
    margin-bottom: 0.2rem;
    letter-spacing: -1px;
    animation: fadeInUp 0.7s ease-in-out;
}

.hero-subtitle {
    text-align: center;
    font-size: 1.4rem;
    color: #f8ecff;
    margin-bottom: 1.6rem;
    animation: fadeInUp 1s ease-in-out;
}

/* ---------- CARDS ---------- */
.glass-card {
    background: rgba(255,255,255,0.14);
    border: 1px solid rgba(255,255,255,0.18);
    box-shadow: 0 12px 40px rgba(0,0,0,0.18);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border-radius: 24px;
    padding: 24px;
    margin-bottom: 22px;
    animation: fadeInUp 0.7s ease-in-out;
}

.mini-card {
    background: rgba(255,255,255,0.14);
    border: 1px solid rgba(255,255,255,0.16);
    border-radius: 22px;
    padding: 20px;
    min-height: 150px;
    box-shadow: 0 10px 26px rgba(0,0,0,0.15);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.mini-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 32px rgba(0,0,0,0.18);
}

/* ---------- SECTION LABEL ---------- */
.section-title {
    font-size: 1.35rem;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 0.7rem;
}

/* ---------- METRIC CARDS ---------- */
.metric-box {
    background: rgba(255,255,255,0.15);
    border: 1px solid rgba(255,255,255,0.16);
    border-radius: 22px;
    padding: 18px;
    text-align: center;
    box-shadow: 0 10px 22px rgba(0,0,0,0.12);
}

.metric-label {
    color: #f6eefe;
    font-size: 1rem;
    margin-bottom: 6px;
}

.metric-value {
    color: white;
    font-weight: 800;
    font-size: 2.2rem;
}

/* ---------- BUTTON ---------- */
.stButton > button {
    width: 100%;
    border: none;
    border-radius: 14px;
    padding: 0.9rem 1rem;
    font-size: 1.08rem;
    font-weight: 700;
    color: white;
    background: linear-gradient(90deg, #ff6ec4, #7c7df4, #4facfe);
    box-shadow: 0 10px 24px rgba(0,0,0,0.2);
    transition: 0.25s ease;
}

.stButton > button:hover {
    transform: translateY(-2px) scale(1.01);
    box-shadow: 0 14px 28px rgba(0,0,0,0.22);
}

/* ---------- INPUTS ---------- */
.stTextArea textarea, .stTextInput input {
    background: rgba(25, 25, 40, 0.78) !important;
    color: white !important;
    border-radius: 16px !important;
    border: 1px solid rgba(255,255,255,0.14) !important;
}

[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.08);
    border: 1px dashed rgba(255,255,255,0.22);
    padding: 12px;
    border-radius: 18px;
}

/* ---------- PILLS ---------- */
.skill-green {
    display: inline-block;
    background: rgba(16, 185, 129, 0.20);
    border: 1px solid rgba(16, 185, 129, 0.30);
    color: #f0fff9;
    padding: 8px 14px;
    border-radius: 999px;
    margin: 6px 8px 0 0;
    font-weight: 600;
}

.skill-red {
    display: inline-block;
    background: rgba(244, 63, 94, 0.20);
    border: 1px solid rgba(244, 63, 94, 0.30);
    color: #fff3f5;
    padding: 8px 14px;
    border-radius: 999px;
    margin: 6px 8px 0 0;
    font-weight: 600;
}

/* ---------- SUMMARY BOX ---------- */
.summary-box {
    background: rgba(255,255,255,0.12);
    border-left: 5px solid #ffd166;
    border-radius: 18px;
    padding: 18px;
    color: white;
}

/* ---------- FOOTER ---------- */
.footer-note {
    text-align: center;
    color: #f7edff;
    font-size: 0.95rem;
    margin-top: 10px;
    opacity: 0.95;
}

/* ---------- ANIMATIONS ---------- */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(18px);
    }
    to {
        opacity: 1;
        transform: translateY(0px);
    }
}
</style>
""", unsafe_allow_html=True)


def typewriter_box(text: str, speed: float = 0.004):
    placeholder = st.empty()
    typed = ""
    for ch in text:
        typed += ch
        placeholder.markdown(
            f"<div class='summary-box'>{typed}</div>",
            unsafe_allow_html=True
        )
        time.sleep(speed)


def ats_label(score: int) -> str:
    if score >= 85:
        return "Excellent ATS Strength"
    if score >= 70:
        return "Strong ATS Match"
    if score >= 55:
        return "Moderate ATS Match"
    return "Needs Improvement"


st.sidebar.markdown("## ⚡ Navigation")
page = st.sidebar.radio("Go to", ["🏠 Home", "📊 Analyzer", "💬 AI Chat"])

if page == "🏠 Home":
    st.markdown("<div class='hero-title'>✨ AI Resume Matcher</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-subtitle'>Smart Resume Analysis with AI Insights 🚀</div>", unsafe_allow_html=True)

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("### 🌈 Why this tool looks premium")
    st.write(
        "Analyze your resume against any job description with colourful visuals, "
        "ATS-style scoring, skill-gap analysis, and downloadable reports."
    )
    st.markdown("</div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div class='mini-card'>
            <div class='section-title'>📄 Resume Parsing</div>
            Upload PDF or DOCX resumes and extract text automatically.
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class='mini-card'>
            <div class='section-title'>🎯 Match Scoring</div>
            Get an instant score with visual gauges, charts, and ATS-style feedback.
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div class='mini-card'>
            <div class='section-title'>💡 Smart Suggestions</div>
            See missing skills and actionable resume improvements instantly.
        </div>
        """, unsafe_allow_html=True)

elif page == "📊 Analyzer":
    st.markdown("<div class='hero-title'>📊 Resume Analyzer</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='hero-subtitle'>Upload one or more resumes and compare them against a job description</div>",
        unsafe_allow_html=True
    )

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "📂 Upload Resume(s)",
        type=["pdf", "docx"],
        accept_multiple_files=True
    )
    job_description = st.text_area(
        "📝 Paste Job Description",
        height=220,
        placeholder="Paste a detailed job description here..."
    )
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("✨ Analyze Resume"):
        if not uploaded_files or not job_description.strip():
            st.warning("Please upload at least one resume and paste the job description.")
        else:
            results = []

            for file in uploaded_files:
                suffix = os.path.splitext(file.name)[1]
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(file.read())
                    path = tmp.name

                try:
                    result = match_resume_to_jd(path, job_description)
                    results.append((file.name, result))
                finally:
                    if os.path.exists(path):
                        os.remove(path)

            best = max(results, key=lambda x: int(x[1].get("match_score", 0)))
            st.success(f"🏆 Best Resume: {best[0]} — {best[1].get('match_score', 0)}%")

            for name, result in results:
                score = int(result.get("match_score", 0))
                matched_skills = result.get("matched_skills", [])
                missing_skills = result.get("missing_skills", [])
                suggestions = result.get("suggestions", [])
                summary = result.get("summary", "No summary available.")

                st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                st.markdown(f"## 📄 {name}")

                m1, m2, m3 = st.columns(3)
                with m1:
                    st.markdown(
                        f"<div class='metric-box'><div class='metric-label'>Match Score</div><div class='metric-value'>{score}%</div></div>",
                        unsafe_allow_html=True
                    )
                with m2:
                    st.markdown(
                        f"<div class='metric-box'><div class='metric-label'>Matched Skills</div><div class='metric-value'>{len(matched_skills)}</div></div>",
                        unsafe_allow_html=True
                    )
                with m3:
                    st.markdown(
                        f"<div class='metric-box'><div class='metric-label'>Missing Skills</div><div class='metric-value'>{len(missing_skills)}</div></div>",
                        unsafe_allow_html=True
                    )

                col1, col2 = st.columns([1.15, 1])

                with col1:
                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=score,
                        number={"suffix": "%"},
                        title={"text": "Resume Match"},
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#ffffff"},
                            "steps": [
                                {"range": [0, 40], "color": "#fb7185"},
                                {"range": [40, 70], "color": "#fbbf24"},
                                {"range": [70, 100], "color": "#10b981"},
                            ],
                        }
                    ))
                    fig.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font={"color": "white"},
                        margin=dict(t=40, b=10, l=10, r=10),
                        height=350
                    )
                    st.plotly_chart(fig, use_container_width=True)

                with col2:
                    pie = go.Figure(data=[go.Pie(
                        labels=["Matched", "Missing"],
                        values=[len(matched_skills), len(missing_skills)],
                        hole=0.58
                    )])
                    pie.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font={"color": "white"},
                        margin=dict(t=40, b=0, l=0, r=0),
                        height=350
                    )
                    st.plotly_chart(pie, use_container_width=True)

                st.markdown("### 📈 ATS Score")
                st.progress(score / 100)
                st.write(f"**{score}% — {ats_label(score)}**")

                st.markdown("### 🤖 Summary")
                typewriter_box(summary)

                c1, c2 = st.columns(2)

                with c1:
                    st.markdown("### ✅ Matched Skills")
                    if matched_skills:
                        html = "".join([f"<span class='skill-green'>✔ {skill}</span>" for skill in matched_skills])
                        st.markdown(html, unsafe_allow_html=True)
                    else:
                        st.info("No matched skills found.")

                with c2:
                    st.markdown("### ❌ Missing Skills")
                    if missing_skills:
                        html = "".join([f"<span class='skill-red'>✖ {skill}</span>" for skill in missing_skills])
                        st.markdown(html, unsafe_allow_html=True)
                    else:
                        st.info("No major missing skills found.")

                st.markdown("### 💡 Suggestions")
                if suggestions:
                    for s in suggestions:
                        st.write(f"👉 {s}")
                else:
                    st.write("No suggestions available.")

                pdf_path = generate_pdf(result)
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        f"📥 Download Report for {name}",
                        data=f,
                        file_name=f"{os.path.splitext(name)[0]}_resume_report.pdf",
                        mime="application/pdf"
                    )

                st.markdown("</div>", unsafe_allow_html=True)

elif page == "💬 AI Chat":
    st.markdown("<div class='hero-title'>💬 Resume Assistant</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='hero-subtitle'>Ask quick resume improvement questions</div>",
        unsafe_allow_html=True
    )

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    user_input = st.text_input(
        "Ask something",
        placeholder="How can I improve my resume for a data analyst role?"
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div class='footer-note'>Made with colour, charts, and premium vibes ✨</div>", unsafe_allow_html=True)
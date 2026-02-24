"""
Streamlit frontend for Smart Resume Builder.
Flow: Upload Resume → Paste JD → Analyze → Optimize → Download.
"""
import io
import requests
import streamlit as st

BACKEND_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Smart Resume Builder",
    page_icon="📄",
    layout="wide",
)

st.title("📄 AI-Powered Smart Resume Builder")
st.caption("ATS Optimization & Job Description Matching")

# Disclaimer
with st.expander("⚠️ Privacy & ethics notice"):
    st.markdown(
        "- Your resume and job description are **not stored permanently**.\n"
        "- AI suggestions may reflect **bias**; review all changes before use.\n"
        "- **Do not** rely on the tool to fabricate experience or skills you don't have."
    )

# Step 1: Upload resume
st.header("1️⃣ Upload your resume")
uploaded_file = st.file_uploader(
    "Choose a PDF or DOCX file",
    type=["pdf", "docx"],
    help="Max 10 MB",
)

resume_text = ""
keywords = []

if uploaded_file is not None:
    try:
        resp = requests.post(
            f"{BACKEND_URL}/upload-resume",
            files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        resume_text = data.get("resume_text", "")
        keywords = data.get("keywords", [])
        st.success(f"Resume loaded. Extracted {len(keywords)} keywords.")
        with st.expander("Preview extracted text"):
            st.text_area("Resume text", value=resume_text, height=200, disabled=True)
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to backend. Make sure the API is running: `uvicorn main:app --reload` (from backend folder).")
    except requests.exceptions.HTTPError as e:
        st.error(f"Upload failed: {e.response.status_code} — {e.response.text[:200]}")
    except Exception as e:
        st.error(f"Upload failed: {str(e)}")

# Step 2: Job description
st.header("2️⃣ Job description")
job_description = st.text_area(
    "Paste the job description here",
    height=180,
    placeholder="Paste full job description text...",
    help="Required for ATS score and optimization.",
)

# Step 3: Analyze
st.header("3️⃣ ATS analysis")
ats_score = None
matched_keywords = []
missing_keywords = []

if st.button("Analyze", type="primary"):
    if not resume_text.strip():
        st.warning("Please upload a resume first.")
    elif not job_description.strip():
        st.warning("Please paste a job description.")
    else:
        try:
            resp = requests.post(
                f"{BACKEND_URL}/analyze",
                json={"resume_text": resume_text, "job_description": job_description},
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            ats_score = data.get("ats_score", 0)
            matched_keywords = data.get("matched_keywords", [])
            missing_keywords = data.get("missing_keywords", [])
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to backend. Start the API from the backend folder.")
        except requests.exceptions.HTTPError as e:
            st.error(f"Analysis failed: {e.response.status_code} — {e.response.text[:200]}")
        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")

if ats_score is not None:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("ATS compatibility score", f"{ats_score:.1f}%")
    with col2:
        st.metric("Matched keywords", len(matched_keywords))
    with col3:
        st.metric("Missing keywords", len(missing_keywords))
    with st.expander("Matched keywords"):
        st.write(", ".join(matched_keywords) if matched_keywords else "None")
    with st.expander("Missing keywords (consider adding)"):
        st.write(", ".join(missing_keywords) if missing_keywords else "None")

# Step 4: Optimize
st.header("4️⃣ Optimize resume with AI")
optimized_resume = ""

if st.button("Optimize resume"):
    if not resume_text.strip():
        st.warning("Please upload a resume first.")
    elif not job_description.strip():
        st.warning("Please paste a job description.")
    else:
        try:
            resp = requests.post(
                f"{BACKEND_URL}/optimize",
                json={
                    "resume_text": resume_text,
                    "job_description": job_description,
                    "missing_keywords": missing_keywords if ats_score is not None else [],
                },
                timeout=60,
            )
            resp.raise_for_status()
            data = resp.json()
            optimized_resume = data.get("optimized_resume", "")
            st.session_state["optimized_resume"] = optimized_resume
            if "docx_bytes" in st.session_state:
                del st.session_state["docx_bytes"]
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to backend. Start the API from the backend folder.")
        except requests.exceptions.HTTPError as e:
            st.error(f"Optimization failed: {e.response.status_code} — {e.response.text[:200]}")
        except Exception as e:
            st.error(f"Optimization failed: {str(e)}")

# Show optimized content if we have it in session (from previous button click)
if "optimized_resume" in st.session_state and st.session_state["optimized_resume"]:
    optimized_resume = st.session_state["optimized_resume"]
    st.subheader("Improved content")
    st.text_area("Optimized resume", value=optimized_resume, height=300, disabled=True)

# Step 5: Download
st.header("5️⃣ Download resume")
content = st.session_state.get("optimized_resume", "")
if content.strip():
    if "docx_bytes" not in st.session_state:
        if st.button("Generate DOCX file"):
            try:
                resp = requests.post(
                    f"{BACKEND_URL}/generate",
                    json={"optimized_resume": content},
                    timeout=30,
                )
                resp.raise_for_status()
                st.session_state["docx_bytes"] = resp.content
                st.rerun()
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to backend. Start the API from the backend folder.")
            except requests.exceptions.HTTPError as e:
                st.error(f"Generation failed: {e.response.status_code} — {e.response.text[:200]}")
            except Exception as e:
                st.error(f"Generation failed: {str(e)}")
    else:
        st.download_button(
            label="📥 Save optimized_resume.docx",
            data=st.session_state["docx_bytes"],
            file_name="optimized_resume.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            key="download_docx",
        )
else:
    st.info("Optimize the resume first to enable download.")

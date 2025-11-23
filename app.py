import os
import tempfile
import json
import streamlit as st
from backend.pdf_reader import extract_text_from_pdf_path, chunk_text
from backend.ai_engine import generate_summary_text, generate_quiz_json
from ui.components import show_upload_section, show_summary_block, show_quiz_view
from backend.openagents_integration import create_agent_placeholder

st.set_page_config(page_title="Study Notes Summarizer & Quiz Generator", layout="wide")
st.title("📚 Study Notes Summarizer & Quiz Generator (Context7 + Gemini)")

# Sidebar / upload
uploaded_file = show_upload_section()

# Show OpenAgents placeholder info
if st.checkbox("Create/OpenAgents agent (placeholder)"):
    res = create_agent_placeholder()
    st.write(res)

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    st.info("Extracting text from PDF (PyPDF)...")
    full_text = extract_text_from_pdf_path(tmp_path)
    if not full_text.strip():
        st.error("No text found. If PDF is scanned image, use OCR (tesseract).")
    else:
        st.success("Text extracted. Preview first 1200 chars:")
        st.text_area("Preview", value=full_text[:1200], height=200)

        # Choose whether to use CLI or HTTP
        cli_mode = st.radio("Gemini mode", ("CLI (recommended)", "HTTP/API (advanced)"))
        use_cli = cli_mode.startswith("CLI")

        if st.button("Generate Summary"):
            with st.spinner("Generating summary..."):
                try:
                    # If long, chunk and summarize first chunk only (starter). For better results, implement per-chunk + merge.
                    chunks = chunk_text(full_text, chunk_size=8000)
                    text_for_summary = chunks[0] if chunks else full_text[:8000]
                    summary = generate_summary_text(text_for_summary, use_cli=use_cli)
                    st.session_state['summary'] = summary
                    show_summary_block(summary)
                except Exception as e:
                    st.error(f"Summary generation failed: {e}")

        if 'summary' in st.session_state:
            st.markdown("---")
            st.markdown("### Create Quiz from ORIGINAL PDF")
            num_q = st.number_input("Number of questions", min_value=1, max_value=50, value=10)
            if st.button("Create Quiz"):
                with st.spinner("Generating quiz (this can take some time)..."):
                    try:
                        # For quiz always use original full_text (per requirements)
                        quiz = generate_quiz_json(full_text, num_questions=int(num_q), use_cli=use_cli)
                        st.session_state['quiz'] = quiz
                        show_quiz_view(quiz)
                        st.download_button("Download Quiz JSON", data=json.dumps(quiz, indent=2), file_name="quiz.json", mime="application/json")
                    except Exception as e:
                        st.error(f"Quiz generation failed: {e}")

    # cleanup
    try:
        os.remove(tmp_path)
    except Exception:
        pass
else:
    st.info("Upload a PDF on the left to begin.")
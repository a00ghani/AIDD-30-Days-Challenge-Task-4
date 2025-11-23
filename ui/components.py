import streamlit as st

def show_upload_section():
    st.sidebar.title("Study Notes Agent")
    uploaded = st.file_uploader("Upload PDF file", type=["pdf"])
    return uploaded

def show_summary_block(summary_text: str):
    st.markdown("## Summary")
    st.write("*Key points:*")
    st.code(summary_text, language=None)

def show_quiz_view(quiz_json: dict):
    st.markdown("## Generated Quiz")
    st.json(quiz_json)
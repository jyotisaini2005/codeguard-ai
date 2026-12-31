import pandas as pd
import streamlit as st

from codeguard.analyzer import analyze, auto_fix
from codeguard.github_scan import scan_repo
from codeguard.llm import ai_review

st.set_page_config(page_title="CodeGuard AI", page_icon="🐞", layout="wide")
st.title("CodeGuard AI")
st.write("Find bugs in Python code, see how serious they are and fix them.")

COLORS = {"Critical": "#b91c1c", "High": "#dc2626", "Medium": "#b45309", "Low": "#1d4ed8"}


def show(issues):
    table = pd.DataFrame([i.to_dict() for i in issues])
    styled = table.style.map(lambda s: f"background-color: {COLORS[s]}; color: white",
                             subset=["severity"])
    st.dataframe(styled, width="stretch", hide_index=True)


paste, repo = st.tabs(["Check code", "Scan GitHub repo"])

with paste:
    upload = st.file_uploader("Upload a .py file", type="py")
    default = upload.getvalue().decode("utf-8", "replace") if upload else ""
    code = st.text_area("Or paste code here", default, height=300)
    use_ai = st.checkbox("Also ask the local AI model (needs Ollama)")
    if st.button("Check for bugs") and code.strip():
        issues = analyze(code)
        if issues:
            st.error(f"{len(issues)} issue(s) found")
            show(issues)
        else:
            st.success("No issues matched the current rules.")
        fixed = auto_fix(code)
        if fixed != code:
            st.success("Corrected code (safe fixes only)")
            st.code(fixed, language="python")
        if use_ai:
            try:
                with st.spinner("Model is reading your code..."):
                    st.markdown(ai_review(code, issues))
            except OSError as e:
                st.error(f"Could not reach Ollama. Is it running? ({e})")

with repo:
    url = st.text_input("Public repository URL")
    if st.button("Scan repository") and url:
        try:
            count, results = scan_repo(url)
            st.write(f"Scanned {count} Python files, {len(results)} with issues.")
            for path, issues in results.items():
                with st.expander(f"{path} ({len(issues)})"):
                    show(issues)
        except (ValueError, OSError) as e:
            st.error(str(e))

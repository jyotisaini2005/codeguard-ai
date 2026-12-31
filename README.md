# CodeGuard AI

Python bug detector: error line, severity, explanation, suggested fix and corrected code.

## Features
- Static checks using the `ast` module (your code is never executed)
- Automatic fixes for bare except, `== None` and unsafe `yaml.load`
- Scan of public GitHub repositories
- Optional AI review with a local Ollama model

## Run
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

CLI: `python cli.py sample.py`  Tests: `python -m pytest`

## Limitations
Python only. The rule set is small and can miss bugs or give false positives.
AI suggestions must be reviewed before use.
## Screenshot
<img width="1917" height="873" alt="image" src="https://github.com/user-attachments/assets/39c776b9-961f-4287-8b90-a16ac10ce740" />


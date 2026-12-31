"""Coloured terminal output."""
import os

from .analyzer import analyze

os.system("")  # turns on colour support in Windows PowerShell
COLORS = {"Critical": "91", "High": "91", "Medium": "93", "Low": "94"}


def paint(text, code):
    return f"\033[{code}m{text}\033[0m"


def check_file(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        issues = analyze(f.read())
    print(paint(f"\n{path}", "96"))
    for i in issues:
        print(paint(f"  line {i.line} [{i.severity}] {i.message}", COLORS[i.severity]))
        print(f"      fix: {i.suggestion}")
    print(paint(f"  {len(issues)} issue(s)", "91" if issues else "92"))

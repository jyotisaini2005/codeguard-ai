"""Optional AI review through a local Ollama model."""
import json
import os
import urllib.request

URL = os.getenv("OLLAMA_URL", "http://localhost:11434/v1/chat/completions")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b")


def ai_review(code, issues):
    found = "\n".join(f"line {i.line}: {i.message}" for i in issues) or "none"
    prompt = (f"Review this Python code. A static checker found:\n{found}\n"
              "Explain each real bug simply, mention any it missed, "
              f"then give the corrected code.\n\n{code}")
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}]})
    req = urllib.request.Request(URL, body.encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as res:
        return json.load(res)["choices"][0]["message"]["content"]

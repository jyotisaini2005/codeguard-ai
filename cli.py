"""Usage: python cli.py file.py"""
import sys

from codeguard.analyzer import analyze

if len(sys.argv) != 2:
    sys.exit(__doc__)
with open(sys.argv[1], encoding="utf-8") as f:
    issues = analyze(f.read())
for i in issues:
    print(f"{sys.argv[1]}:{i.line} [{i.severity}] {i.message} -> {i.suggestion}")
print(f"{len(issues)} issue(s)")

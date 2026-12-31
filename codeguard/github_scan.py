"""Scan the Python files of a public GitHub repository."""
import io
import re
import urllib.request
import zipfile

from .analyzer import analyze


def scan_repo(url, max_files=100):
    m = re.match(r"https://github\.com/([\w.-]+)/([\w.-]+?)(\.git)?/?$", url.strip())
    if not m:
        raise ValueError("Use a URL like https://github.com/owner/repo")
    api = f"https://api.github.com/repos/{m[1]}/{m[2]}/zipball"
    req = urllib.request.Request(api, headers={"User-Agent": "codeguard-ai"})
    with urllib.request.urlopen(req, timeout=60) as res:
        data = res.read(20_000_001)
    if len(data) > 20_000_000:
        raise ValueError("Repository is larger than 20 MB.")
    results, count = {}, 0
    # Files are read in memory and never written or executed.
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for info in zf.infolist():
            if not info.filename.endswith(".py") or info.file_size > 200_000:
                continue
            if count == max_files:
                break
            count += 1
            issues = analyze(zf.read(info).decode("utf-8", errors="replace"))
            if issues:
                results[info.filename.split("/", 1)[1]] = issues
    return count, results

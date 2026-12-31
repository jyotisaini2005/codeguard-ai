"""Re-check .py files every time they are saved. Usage: python watch.py [folder]"""
import sys
import time
from pathlib import Path

from codeguard.report import check_file

folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
if not folder.is_dir():
    sys.exit(f"Folder not found: {folder}")
seen = {}
print(f"Watching .py files in {folder.resolve()} (Ctrl+C to stop)")
try:
    while True:
        for path in folder.rglob("*.py"):
            if any(p.startswith(".") for p in path.relative_to(folder).parts):
                continue
            try:
                changed = path.stat().st_mtime
                if seen.get(path) != changed:
                    seen[path] = changed
                    check_file(path)
            except OSError:
                pass
        time.sleep(1)
except KeyboardInterrupt:
    print("\nStopped.")

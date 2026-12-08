#!/usr/bin/env python3
"""Build dist/multi-agent-cognitive-os.zip for upload as a Claude skill.

The zip holds one folder, multi-agent-cognitive-os/, with SKILL.md at its root and only the
payload in tools/payload.py (no tests, CI, installers or __pycache__). Standard library only.
"""
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from payload import PAYLOAD  # noqa: E402

NAME = "multi-agent-cognitive-os"


def files():
    for item in PAYLOAD:
        path = os.path.join(ROOT, item)
        if os.path.isfile(path):
            yield item
            continue
        for dirpath, dirnames, filenames in os.walk(path):
            dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
            for f in sorted(filenames):
                if not f.endswith((".pyc", ".pyo")):
                    yield os.path.relpath(os.path.join(dirpath, f), ROOT)


def main():
    out_dir = os.path.join(ROOT, "dist")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, NAME + ".zip")
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in files():
            z.write(os.path.join(ROOT, rel), f"{NAME}/{rel.replace(os.sep, '/')}")
            count += 1
    print(f"built {out} ({count} files)")


if __name__ == "__main__":
    main()

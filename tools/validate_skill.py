#!/usr/bin/env python3
"""Check that SKILL.md will load as a Claude skill: valid YAML frontmatter, only the keys
Claude accepts, a valid name and a description within limits. Needs PyYAML."""
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWED = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles (cp1252)
    except Exception:
        pass
    text = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read().replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    problems = []
    if not m:
        problems.append("SKILL.md does not start with a --- frontmatter block")
    else:
        try:
            data = yaml.safe_load(m.group(1))
        except yaml.YAMLError as exc:
            data, problems = None, [f"frontmatter is not valid YAML: {exc}"]
        if isinstance(data, dict):
            extra = set(data) - ALLOWED
            if extra:
                problems.append(f"keys Claude rejects: {sorted(extra)} (allowed: {sorted(ALLOWED)})")
            if not re.fullmatch(r"[a-z0-9-]{1,64}", str(data.get("name", ""))):
                problems.append("name must be 1-64 chars of lowercase letters, digits, hyphens")
            desc = str(data.get("description", ""))
            if not desc or len(desc) > 1024 or "<" in desc or ">" in desc:
                problems.append("description must be 1-1024 chars without angle brackets")
    for p in problems:
        print("✗", p)
    if problems:
        sys.exit(1)
    print("✓ SKILL.md frontmatter will load as a Claude skill")


if __name__ == "__main__":
    main()

"""The files that make up the installed skill — one list, shared by the zip
builder and both installers, so every install target ships the same thing."""
PAYLOAD = [
    "SKILL.md", "LICENSE", "system_prompt.txt", "adapter.py", "main.py",
    "references", "scripts", "core", "engines", "agents", "orchestrator",
]

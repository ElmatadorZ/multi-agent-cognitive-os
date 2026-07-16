"""
adapter.py — host integration layer (Claude / GPT / Gemini / any agent system)
=============================================================================
The package is model-agnostic. To have the council deliberate with a real model,
pass an `llm(prompt) -> str` callable. Three thin adapters are shown; none is a
hard dependency (the SDKs are imported lazily, only if you use them). With no
adapter, the whole system runs OFFLINE and DETERMINISTIC.

License: Open Cognitive License v1.0 — ElmatadorZ
"""
from __future__ import annotations

import os
from typing import Callable, Optional


def claude_adapter(model: str = "claude-sonnet-5") -> Callable[[str], str]:
    """Anthropic Claude. Needs `anthropic` + ANTHROPIC_API_KEY."""
    import anthropic  # lazy
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    def _call(prompt: str) -> str:
        msg = client.messages.create(model=model, max_tokens=512,
                                     messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    return _call


def openai_adapter(model: str = "gpt-4o") -> Callable[[str], str]:
    """OpenAI GPT. Needs `openai` + OPENAI_API_KEY."""
    from openai import OpenAI  # lazy
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    def _call(prompt: str) -> str:
        r = client.chat.completions.create(model=model, max_tokens=512,
                                           messages=[{"role": "user", "content": prompt}])
        return r.choices[0].message.content or ""
    return _call


def gemini_adapter(model: str = "gemini-1.5-pro") -> Callable[[str], str]:
    """Google Gemini. Needs `google-generativeai` + GOOGLE_API_KEY."""
    import google.generativeai as genai  # lazy
    genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
    gm = genai.GenerativeModel(model)

    def _call(prompt: str) -> str:
        return gm.generate_content(prompt).text or ""
    return _call


def ollama_adapter(model: str = "llama3.1", base: str = "http://localhost:11434") -> Callable[[str], str]:
    """Local Ollama — fully offline models. No key needed."""
    import json
    import urllib.request

    def _call(prompt: str) -> str:
        body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
        req = urllib.request.Request(base.rstrip("/") + "/api/generate", data=body,
                                     headers={"Content-Type": "application/json"})
        return json.loads(urllib.request.urlopen(req, timeout=120).read()).get("response", "")
    return _call


def auto_adapter() -> Optional[Callable[[str], str]]:
    """Pick an adapter from whatever key/runtime is present; else None (offline)."""
    try:
        if os.environ.get("ANTHROPIC_API_KEY"):
            return claude_adapter()
        if os.environ.get("OPENAI_API_KEY"):
            return openai_adapter()
        if os.environ.get("GOOGLE_API_KEY"):
            return gemini_adapter()
    except Exception:
        pass
    return None

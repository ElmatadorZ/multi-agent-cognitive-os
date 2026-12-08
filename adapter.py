"""
adapter.py — host integration layer (Claude / GPT / Gemini / any agent system)
=============================================================================
The package is model-agnostic. To have the council deliberate with a real model,
pass an `llm(prompt) -> str` callable. Three thin adapters are shown; none is a
hard dependency (the SDKs are imported lazily, only if you use them). With no
adapter, the whole system runs OFFLINE and DETERMINISTIC.

Model names change often. Every adapter reads its model from an environment
variable first (MACOS_CLAUDE_MODEL, MACOS_OPENAI_MODEL, MACOS_GEMINI_MODEL,
OLLAMA_MODEL); the defaults below may be out of date — set the variable.

License: Apache-2.0 — ElmatadorZ
"""
from __future__ import annotations

import os
from typing import Callable, Optional


def claude_adapter(model: Optional[str] = None) -> Callable[[str], str]:
    """Anthropic Claude. Needs `anthropic` + ANTHROPIC_API_KEY."""
    model = model or os.environ.get("MACOS_CLAUDE_MODEL", "claude-sonnet-5-5")
    import anthropic  # lazy
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    def _call(prompt: str) -> str:
        msg = client.messages.create(model=model, max_tokens=512,
                                     messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    return _call


def openai_adapter(model: Optional[str] = None) -> Callable[[str], str]:
    """OpenAI GPT. Needs `openai` + OPENAI_API_KEY."""
    model = model or os.environ.get("MACOS_OPENAI_MODEL", "gpt-4o")
    from openai import OpenAI  # lazy
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    def _call(prompt: str) -> str:
        r = client.chat.completions.create(model=model, max_tokens=512,
                                           messages=[{"role": "user", "content": prompt}])
        return r.choices[0].message.content or ""
    return _call


def gemini_adapter(model: Optional[str] = None) -> Callable[[str], str]:
    """Google Gemini. Needs `google-genai` (the maintained SDK) + GOOGLE_API_KEY."""
    from google import genai  # lazy
    model = model or os.environ.get("MACOS_GEMINI_MODEL", "gemini-2.5-flash")
    client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

    def _call(prompt: str) -> str:
        return client.models.generate_content(model=model, contents=prompt).text or ""
    return _call


def ollama_adapter(model: Optional[str] = None, base: str = "http://localhost:11434") -> Callable[[str], str]:
    """Local Ollama — fully offline models. No key needed."""
    model = model or os.environ.get("OLLAMA_MODEL", "llama3.1")
    import json
    import urllib.request

    def _call(prompt: str) -> str:
        body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
        req = urllib.request.Request(base.rstrip("/") + "/api/generate", data=body,
                                     headers={"Content-Type": "application/json"})
        return json.loads(urllib.request.urlopen(req, timeout=120).read()).get("response", "")
    return _call


def auto_adapter() -> Optional[Callable[[str], str]]:
    """Pick an adapter from whatever key/runtime is present; else None (offline).

    Order: ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY, OLLAMA_MODEL.
    A key that is present but cannot be used (SDK missing, bad config) is
    reported on stderr — the council then runs offline and says so in its
    result (`mode: offline`), instead of failing silently.
    """
    import sys
    choices = [("ANTHROPIC_API_KEY", claude_adapter), ("OPENAI_API_KEY", openai_adapter),
               ("GOOGLE_API_KEY", gemini_adapter), ("OLLAMA_MODEL", ollama_adapter)]
    for var, make in choices:
        if os.environ.get(var):
            try:
                return make()
            except Exception as exc:  # SDK not installed, bad config, …
                print(f"[adapter] {var} is set but {make.__name__} failed: {exc!r} — "
                      f"running offline", file=sys.stderr)
    return None

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from pathlib import Path


SECRET_FILE = Path("/home/potrzebuje/Projects/Secrets/chatgpt.php")
OPENAI_URL = "https://api.openai.com/v1/responses"


def _read_php_constant(text: str, name: str) -> str | None:
    pattern = rf"define\(\s*['\"]{re.escape(name)}['\"]\s*,\s*['\"]([^'\"]+)['\"]\s*\)"
    match = re.search(pattern, text)
    return match.group(1).strip() if match else None


def load_openai_settings() -> tuple[str, str]:
    text = SECRET_FILE.read_text()
    api_key = _read_php_constant(text, "OPENAI_API_KEY") or _read_php_constant(text, "CHATGPT_API_KEY")
    model = _read_php_constant(text, "OPENAI_MODEL") or "gpt-4o-mini"

    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not configured")

    return api_key, model


def _extract_response_text(payload: dict) -> str:
    if isinstance(payload.get("output_text"), str):
        return payload["output_text"].strip()

    parts = []
    for item in payload.get("output", []) or []:
        for content in item.get("content", []) or []:
            text = content.get("text")
            if isinstance(text, str):
                parts.append(text)

    return "\n".join(parts).strip()


def _limit_words(text: str, max_words: int = 50) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text.strip()
    return " ".join(words[:max_words]).strip() + "..."


def generate_llm_feedback(prompt: str, max_output_tokens: int = 1600, timeout_seconds: int = 60) -> str:
    api_key, model = load_openai_settings()

    safe_max_output_tokens = max(160, min(int(max_output_tokens), 8000))
    safe_timeout_seconds = max(30, min(int(timeout_seconds), 120))

    body = {
        "model": model,
        "input": prompt,
        "max_output_tokens": safe_max_output_tokens,
    }

    req = urllib.request.Request(
        OPENAI_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=safe_timeout_seconds) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"OpenAI HTTP {exc.code}: {error_body[:300]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"OpenAI connection error: {exc}") from exc

    text = _extract_response_text(payload)
    if not text:
        raise RuntimeError("OpenAI returned empty text")

    return text.strip()

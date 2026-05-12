from __future__ import annotations

import re
import tempfile
import urllib.request
from pathlib import Path

from pypdf import PdfReader


GSTFI_FUND_CARD_SOURCES = {
    "2709.n": {
        "name": "Goldman Sachs Globalny Spółek Dywidendowych (kat. A)",
        "url": "https://www.gstfi.pl/informacje-i-dokumenty/dokumenty-funduszy/karty-funduszy?action=quotes.getFundCardFile&fundId=18&unitCategoryId=1",
        "source_type": "official_gstfi_fund_card_pdf",
    }
}


def _clean_pdf_text(raw: str) -> str:
    lines = [line.strip() for line in raw.splitlines()]
    out: list[str] = []
    buffer: list[str] = []

    for line in lines:
        if len(line) == 1 and line.isalpha():
            buffer.append(line)
            continue

        if buffer:
            out.append("".join(buffer))
            buffer = []

        if line:
            out.append(line)

    if buffer:
        out.append("".join(buffer))

    text = "\n".join(out)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def _extract_pdf_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    parts: list[str] = []

    for page_number, page in enumerate(reader.pages, start=1):
        raw = page.extract_text() or ""
        cleaned = _clean_pdf_text(raw)
        parts.append(f"\n\n===== PAGE {page_number} =====\n{cleaned}")

    return "".join(parts).strip()


def _window_around_keywords(text: str, keywords: list[str], before: int = 900, after: int = 1800) -> str:
    lower = text.lower()
    windows: list[str] = []

    for keyword in keywords:
        idx = lower.find(keyword.lower())
        if idx < 0:
            continue

        start = max(0, idx - before)
        end = min(len(text), idx + after)
        snippet = text[start:end].strip()

        if snippet and snippet not in windows:
            windows.append(snippet)

    if not windows:
        return text[:3500].strip()

    joined = "\n\n--- SOURCE CONTEXT WINDOW ---\n\n".join(windows)
    return joined[:6000].strip()


def get_official_source_extract(symbol: str) -> dict:
    source = GSTFI_FUND_CARD_SOURCES.get(symbol.lower())
    if not source:
        return {
            "available": False,
            "reason": "No configured official source for symbol.",
            "extract": "",
            "url": "",
            "name": "",
            "source_type": "",
        }

    with tempfile.NamedTemporaryFile(prefix="alpha_fund_card_", suffix=".pdf", delete=True) as tmp:
        req = urllib.request.Request(
            source["url"],
            headers={
                "User-Agent": "AlphaAnalyzer/1.0",
                "Accept": "application/pdf,*/*",
            },
            method="GET",
        )

        with urllib.request.urlopen(req, timeout=30) as response:
            content_type = response.headers.get("content-type", "")
            data = response.read()

        if b"%PDF" not in data[:1024]:
            return {
                "available": False,
                "reason": f"Downloaded source is not a PDF. content_type={content_type}",
                "extract": "",
                "url": source["url"],
                "name": source["name"],
                "source_type": source["source_type"],
            }

        Path(tmp.name).write_bytes(data)
        full_text = _extract_pdf_text(Path(tmp.name))

    keywords = [
        "fundusz źródło",
        "źródło",
        "Goldman Sachs Global Equity Income",
        "Global Equity Income",
        "O FUNDUSZU",
        "Benchmark",
        "SFDR",
    ]

    extract = _window_around_keywords(full_text, keywords)

    return {
        "available": True,
        "reason": "",
        "extract": extract,
        "url": source["url"],
        "name": source["name"],
        "source_type": source["source_type"],
        "text_chars": len(full_text),
        "extract_chars": len(extract),
    }

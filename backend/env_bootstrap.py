"""
Load .env from every common location so API keys work regardless of cwd
(e.g. uvicorn started from repo root vs backend/).

Also force-reads GROQ_API_KEY from backend/.env with several encodings — python-dotenv
can miss UTF-16 / Windows Notepad "Unicode" files and some BOM variants.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

_BACKEND_DIR = Path(__file__).resolve().parent


def _read_text_try_encodings(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    for enc in ("utf-8-sig", "utf-8", "cp1252", "utf-16-le", "utf-16", "utf-16-be"):
        try:
            return path.read_text(encoding=enc)
        except (UnicodeDecodeError, OSError):
            continue
    return None


def _parse_env_value(content: str, key: str) -> Optional[str]:
    """Parse KEY=value from raw .env text (one assignment per line)."""
    key_lo = key.lower()
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        name, sep, val = line.partition("=")
        if sep != "=":
            continue
        if name.strip().lower() != key_lo:
            continue
        val = val.strip()
        if not val:
            return None
        if val[0] in "\"'":
            q = val[0]
            end = val.find(q, 1)
            if end != -1:
                return val[1:end]
        if "#" in val and not (val.startswith('"') or val.startswith("'")):
            val = val.split("#", 1)[0].strip()
        return val.strip().strip('"').strip("'").strip()
    return None


def _force_groq_key_from_backend_env() -> None:
    """Always merge GROQ_API_KEY from backend/.env into os.environ if the line exists."""
    text = _read_text_try_encodings(_BACKEND_DIR / ".env")
    if not text:
        return
    v = _parse_env_value(text, "GROQ_API_KEY")
    if v:
        os.environ["GROQ_API_KEY"] = v.strip()


def load_app_environment() -> None:
    backend_dir = _BACKEND_DIR
    candidates = [
        Path.cwd() / ".env",
        backend_dir.parent / ".env",
        backend_dir / ".env",
    ]
    seen = set()
    for raw in candidates:
        try:
            p = raw.resolve()
        except OSError:
            continue
        if p in seen:
            continue
        seen.add(p)
        if raw.is_file():
            load_dotenv(raw, override=True)

    # Last write wins for Groq: backend/.env is canonical for this service
    _force_groq_key_from_backend_env()

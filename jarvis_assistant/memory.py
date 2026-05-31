import json
import re

from .config import MAX_MEMORY_ITEMS, MEMORY_FILE

SENSITIVE_PATTERNS = [
    re.compile(r"\b[\w.+-]+@[\w.-]+\.\w+\b"),
    re.compile(r"\b(?:sk-|ghp_|github_pat_)[A-Za-z0-9_\-]{12,}\b"),
    re.compile(r"\b(?:password|şifre|sifre|token|api key|secret)\s*[:=]\s*\S+", re.IGNORECASE),
]


def load_json_list(path):
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    return data if isinstance(data, list) else []


def load_memory():
    return load_json_list(MEMORY_FILE)[-MAX_MEMORY_ITEMS:]


def save_memory(items):
    MEMORY_FILE.write_text(
        json.dumps(items[-MAX_MEMORY_ITEMS:], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def clear_memory():
    save_memory([])


def redact_sensitive(text):
    redacted = str(text)
    for pattern in SENSITIVE_PATTERNS:
        redacted = pattern.sub("[redacted]", redacted)
    return redacted


def remember_note(note):
    note = redact_sensitive(note).strip()
    if not note:
        return "What should I remember?"
    memory = load_memory()
    if note not in memory:
        memory.append(note[:500])
    save_memory(memory)
    return "I will remember that."


def memory_context():
    memory = load_memory()
    if not memory:
        return "No saved memory yet."
    return "\n".join(f"- {item}" for item in memory[-10:])

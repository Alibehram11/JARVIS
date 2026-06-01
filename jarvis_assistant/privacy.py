import re
import subprocess


LOCAL_ONLY_FILES = {
    "jarvis_memory.json",
    "jarvis_app_index.json",
    "jarvis_config.json",
    "yedek",
}

SENSITIVE_VALUE_PATTERNS = [
    re.compile(r"C:\\Users\\[^\\\s]+", re.IGNORECASE),
    re.compile(r"Users/[A-Za-z0-9_.-]+", re.IGNORECASE),
    re.compile(r"\b(?:sk-|ghp_|github_pat_)[A-Za-z0-9_\-]{12,}\b"),
    re.compile(r"\b[\w.+-]+@[\w.-]+\.\w+\b"),
    re.compile(r"\b(?:password|şifre|sifre|token|secret)\s*[:=]\s*[\"']?[^\"'\s,}]+", re.IGNORECASE),
]


def run_git(args):
    try:
        result = subprocess.run(
            ["git", *args],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        return "", f"git unavailable: {exc}"
    if result.returncode not in {0, 1}:
        return result.stdout.strip(), result.stderr.strip() or "git command failed"
    return result.stdout.strip(), ""


def tracked_files():
    output, error = run_git(["ls-files"])
    if error:
        return [], error
    return [line.strip() for line in output.splitlines() if line.strip()], ""


def privacy_report():
    files, error = tracked_files()
    if error:
        return f"Privacy check could not run: {error}"
    tracked_set = set(files)
    local_leaks = sorted(item for item in LOCAL_ONLY_FILES if any(path == item or path.startswith(f"{item}/") for path in tracked_set))
    findings = []
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as handle:
                text = handle.read()
        except OSError:
            continue
        if has_sensitive_value(text):
            findings.append(path)
    if local_leaks or findings:
        parts = ["Privacy check found possible issues."]
        if local_leaks:
            parts.append(f"Local-only files tracked: {len(local_leaks)}")
        if findings:
            parts.append(f"Files with sensitive-looking values: {len(findings)}")
        return " ".join(parts)
    return f"Privacy check passed. {len(files)} tracked files, no local-only files or obvious secrets found."


def tracked_files_report(limit=40):
    files, error = tracked_files()
    if error:
        return f"Tracked files could not be listed: {error}"
    shown = files[:limit]
    suffix = "" if len(files) <= limit else f"\n...and {len(files) - limit} more."
    return "Tracked files:\n" + "\n".join(f"- {path}" for path in shown) + suffix


def has_sensitive_value(text):
    for pattern in SENSITIVE_VALUE_PATTERNS:
        for match in pattern.finditer(text):
            value = match.group(0)
            if value.lower().startswith("c:\\users\\public"):
                continue
            return True
    return False

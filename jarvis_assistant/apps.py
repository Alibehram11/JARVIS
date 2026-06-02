import json
import os
import re
import shlex
from difflib import SequenceMatcher
from pathlib import Path

from .config import APP_INDEX_FILE
from .memory import load_json_list
from .platform_utils import is_linux, is_windows, launch_command, launch_path
from .safety import BLOCKED_APPS, DANGEROUS_WORDS
from .text_utils import normalize_text


def safe_search_dirs():
    if is_linux():
        dirs = [
            Path.home() / ".local/share/applications",
            Path("/usr/share/applications"),
            Path("/usr/local/share/applications"),
            Path.home() / "Desktop",
        ]
    elif is_windows():
        dirs = [
            Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
            Path(os.environ.get("PROGRAMDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
            Path(os.environ.get("USERPROFILE", "")) / "Desktop",
            Path(os.environ.get("PUBLIC", r"C:\Users\Public")) / "Desktop",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")),
            Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")),
        ]
    else:
        dirs = [Path("/Applications"), Path.home() / "Applications", Path.home() / "Desktop"]
    return [path for path in dirs if path and path.exists()]


def app_name_from_path(path):
    return re.sub(r"\s+", " ", Path(path).stem.replace(".lnk", "")).strip()


def parse_desktop_file(path):
    data = {}
    try:
        for line in Path(path).read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" not in line or line.startswith("#"):
                continue
            key, value = line.split("=", 1)
            data[key.strip()] = value.strip()
    except OSError:
        return None
    if data.get("NoDisplay", "").lower() == "true" or data.get("Hidden", "").lower() == "true":
        return None
    name = data.get("Name") or app_name_from_path(path)
    command = clean_desktop_exec(data.get("Exec", ""))
    if not command:
        return None
    return {"name": name, "path": str(path), "command": command, "type": "desktop"}


def clean_desktop_exec(command):
    command = re.sub(r"\s+%[fFuUdDnNickvm]", "", command or "").strip()
    if not command:
        return ""
    parts = shlex.split(command)
    if parts and parts[0] == "env":
        parts = parts[1:]
    while parts and "=" in parts[0] and not parts[0].startswith("/"):
        parts = parts[1:]
    return " ".join(shlex.quote(part) for part in parts)


def is_safe_app_name(name, path_parts=()):
    normalized = normalize_text(name)
    parts = {normalize_text(part) for part in path_parts}
    return bool(normalized) and normalized not in BLOCKED_APPS and not (parts & BLOCKED_APPS)


def is_safe_app_path(path):
    suffix = Path(path).suffix.lower()
    allowed_suffixes = {".lnk", ".exe", ".desktop", ".app"}
    if suffix not in allowed_suffixes:
        return False
    return is_safe_app_name(app_name_from_path(path), Path(path).parts)


def discover_app_candidates(root):
    if is_linux():
        patterns = ["*.desktop"]
    elif is_windows():
        patterns = ["*.lnk"]
        if root.name.lower() in {"program files", "program files (x86)", "programs"}:
            patterns.extend(["*.exe", "*/*.exe"])
    else:
        patterns = ["*.app"]
    candidates = []
    for pattern in patterns:
        try:
            candidates.extend(root.rglob(pattern) if "*" in pattern and "/" not in pattern else root.glob(pattern))
        except OSError:
            continue
    return candidates


def build_application_index():
    apps = {}
    for root in safe_search_dirs():
        for path in discover_app_candidates(root):
            if not is_safe_app_path(path):
                continue
            if Path(path).suffix.lower() == ".desktop":
                app = parse_desktop_file(path)
                if not app or not is_safe_app_name(app["name"], Path(path).parts):
                    continue
            else:
                name = app_name_from_path(path)
                app = {"name": name, "path": str(path), "type": "path"}
            key = normalize_text(app["name"])
            apps.setdefault(key, app)
    sorted_apps = sorted(apps.values(), key=lambda item: item["name"].lower())
    APP_INDEX_FILE.write_text(json.dumps(sorted_apps, ensure_ascii=False, indent=2), encoding="utf-8")
    return sorted_apps


def load_application_index(refresh=False):
    if refresh or not APP_INDEX_FILE.exists():
        return build_application_index()
    data = load_json_list(APP_INDEX_FILE)
    return data or build_application_index()


def find_application(name):
    wanted = normalize_text(name)
    if not wanted:
        return None
    if wanted in BLOCKED_APPS or any(word in wanted.split() for word in DANGEROUS_WORDS):
        return None
    normalized_apps = [(app, normalize_text(app.get("name", ""))) for app in load_application_index()]
    for app, app_name in normalized_apps:
        if wanted == app_name:
            return app
    for app, app_name in normalized_apps:
        if wanted in app_name.split():
            return app
    best = None
    best_score = 0
    for app, app_name in normalized_apps:
        if not app_name:
            continue
        if len(wanted) >= 5 and (wanted in app_name or app_name in wanted):
            return app
        score = SequenceMatcher(None, wanted, app_name).ratio()
        if score > best_score:
            best = app
            best_score = score
    return best if best_score >= 0.76 else None


def launch_application(app):
    if app.get("type") == "desktop" and app.get("command"):
        return launch_command(app["command"])
    return launch_path(app["path"])


def search_apps(query, limit=8):
    wanted = normalize_text(query)
    scored = []
    for app in load_application_index():
        app_name = normalize_text(app.get("name", ""))
        if not wanted or wanted in app_name:
            score = 1.0
        else:
            score = SequenceMatcher(None, wanted, app_name).ratio()
        if score >= 0.45:
            scored.append((score, app["name"]))
    return [name for _, name in sorted(scored, reverse=True)[:limit]]

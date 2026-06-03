import importlib
import json
import webbrowser
from dataclasses import dataclass
from urllib.parse import quote_plus, urlparse

from .ai import ask_model, classify_action
from .apps import find_application, launch_application
from .config import CMD_OPEN_PHRASES, KNOWN_SITES
from .home_control import is_room_action, run_room_action
from .hooks import emit_hook
from .internet_data import handle_internet_request
from .memory import remember_note
from .openjarvis_features import handle_openjarvis_feature
from .platform_utils import is_windows, open_terminal
from .safety import BLOCKED_APPS, is_dangerous_request
from .skills import handle_skill
from .text_utils import normalize_text

try:
    win32con = importlib.import_module("win32con")
    win32gui = importlib.import_module("win32gui")
except ImportError:
    win32con = None
    win32gui = None


@dataclass(frozen=True)
class ActionSpec:
    name: str
    safety: str
    description: str


ACTION_REGISTRY = {
    "open_web": ActionSpec("open_web", "safe", "Open a known website or safe HTTP URL."),
    "search_google": ActionSpec("search_google", "safe", "Open a Google search."),
    "open_app": ActionSpec("open_app", "guarded", "Open an installed application from the safe index."),
    "open_cmd": ActionSpec("open_cmd", "guarded", "Open Command Prompt only when asked."),
    "close_app": ActionSpec("close_app", "guarded", "Politely close a visible app window."),
    "room_light_on": ActionSpec("room_light_on", "scaffold", "Prepare future smart room light on."),
    "room_light_off": ActionSpec("room_light_off", "scaffold", "Prepare future smart room light off."),
    "room_fan_on": ActionSpec("room_fan_on", "scaffold", "Prepare future smart room fan on."),
    "room_fan_off": ActionSpec("room_fan_off", "scaffold", "Prepare future smart room fan off."),
    "room_scene": ActionSpec("room_scene", "scaffold", "Prepare future smart room scene."),
    "chat": ActionSpec("chat", "safe", "Normal conversation."),
    "blocked": ActionSpec("blocked", "blocked", "Unsafe request."),
}


def action_dict(action, target="", query=""):
    return {"action": action, "target": target, "query": query}


def parse_action(value):
    if isinstance(value, dict):
        parsed = value
    else:
        text = str(value or "").strip()
        if not text:
            return action_dict("chat")
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return parse_legacy_action(text)
    name = str(parsed.get("action", "chat")).strip()
    if name not in ACTION_REGISTRY:
        return action_dict("chat")
    return {
        "action": name,
        "target": str(parsed.get("target", "")).strip(),
        "query": str(parsed.get("query", "")).strip(),
    }


def parse_legacy_action(text):
    lowered = text.lower().strip()
    if lowered == "open_cmd":
        return action_dict("open_cmd")
    if lowered in {"chat", "blocked"}:
        return action_dict(lowered)
    for prefix, name, field in [
        ("open_web:", "open_web", "target"),
        ("search_google:", "search_google", "query"),
        ("open_app:", "open_app", "target"),
        ("close_app:", "close_app", "target"),
    ]:
        if lowered.startswith(prefix):
            payload = text.split(":", 1)[1].strip().strip("<> ")
            return action_dict(name, target=payload if field == "target" else "", query=payload if field == "query" else "")
    return action_dict("chat")


def open_application(name):
    app = find_application(name)
    if not app:
        return f"Güvenli listede {name} adlı bir uygulama bulamadım."
    if not launch_application(app):
        return f"{app['name']} başlatılamadı."
    return f"{app['name']} açılıyor."


def close_visible_window(name):
    if not is_windows():
        return "Pencere kapatma şu an yalnızca Windows üzerinde destekleniyor."
    if win32gui is None or win32con is None:
        return "Kapatma özelliği için pywin32 eksik."
    wanted = normalize_text(name)
    if not wanted or wanted in BLOCKED_APPS:
        return "Bu kapatma isteği güvenlik için engellendi."
    matches = []

    def callback(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd):
            return
        title = win32gui.GetWindowText(hwnd)
        if wanted in normalize_text(title):
            matches.append((hwnd, title))

    win32gui.EnumWindows(callback, None)
    if not matches:
        return f"{name} ile eşleşen açık pencere bulamadım."
    hwnd, title = matches[0]
    win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
    return f"{title or name} kapatılıyor."


def is_safe_url(url):
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def open_web_target(target):
    cleaned = normalize_text(target)
    url = KNOWN_SITES.get(cleaned)
    if not url and "." in cleaned:
        url = target if target.startswith(("http://", "https://")) else f"https://{target}"
    if not url or not is_safe_url(url):
        return "Sadece güvenli web adreslerini açabilirim."
    webbrowser.open(url)
    return f"{url} açılıyor."


def run_action(action_value):
    action = parse_action(action_value)
    name = action["action"]
    target = action["target"]
    query = action["query"]

    if name == "open_cmd":
        return open_terminal()
    if name == "blocked":
        return "Bunu güvenlik nedeniyle yapamam."
    if is_dangerous_request(json.dumps(action, ensure_ascii=False)):
        return "Bunu güvenlik nedeniyle yapamam."
    if name == "open_web":
        return open_web_target(target)
    if name == "search_google":
        if not query or is_dangerous_request(query):
            return "Bu aramayı güvenlik nedeniyle yapamam."
        webbrowser.open(f"https://www.google.com/search?q={quote_plus(query)}")
        return f"Google'da {query} aranıyor."
    if name == "open_app":
        return open_application(target)
    if name == "close_app":
        return close_visible_window(target)
    if is_room_action(name):
        return run_room_action(name, target)
    return ""


def first_matching_prefix(cleaned, prefixes):
    for prefix in prefixes:
        if cleaned.startswith(prefix):
            return cleaned.removeprefix(prefix).strip()
    return ""


def rule_based_action(text):
    cleaned = normalize_text(text)
    if not cleaned:
        return {}
    if cleaned in CMD_OPEN_PHRASES:
        return action_dict("open_cmd")
    if is_dangerous_request(cleaned):
        return action_dict("blocked")

    room_action = room_rule(cleaned)
    if room_action:
        return room_action

    search_target = first_matching_prefix(
        cleaned,
        ["search for ", "google search ", "look up ", "find ", "ara ", "google da ara ", "googleda ara "],
    )
    if search_target:
        return action_dict("search_google", query=search_target)
    if cleaned.startswith("google da ") and cleaned.endswith(" ara"):
        return action_dict("search_google", query=cleaned[len("google da ") : -len(" ara")].strip())
    if cleaned.startswith("googleda ") and cleaned.endswith(" ara"):
        return action_dict("search_google", query=cleaned[len("googleda ") : -len(" ara")].strip())
    if cleaned.endswith(" ara"):
        return action_dict("search_google", query=cleaned[: -len(" ara")].strip())

    close_target = first_matching_prefix(cleaned, ["close ", "kapat ", "close the ", "can you close "])
    if close_target:
        return action_dict("close_app", target=close_target)
    if cleaned.endswith(" kapat"):
        return action_dict("close_app", target=cleaned[: -len(" kapat")].strip())

    for site, url in KNOWN_SITES.items():
        if cleaned in {site, f"open {site}", f"{site} ac", f"{site} aç"}:
            return action_dict("open_web", target=url)

    open_target = first_matching_prefix(cleaned, ["open ", "launch ", "start ", "can you open ", "please open ", "ac ", "aç "])
    if open_target:
        if open_target in KNOWN_SITES:
            return action_dict("open_web", target=open_target)
        return action_dict("open_app", target=open_target)
    for suffix in [" yi aç", " yi ac", " i ac", " i aç", " u ac", " u aç", " ac", " aç"]:
        if cleaned.endswith(suffix):
            target = cleaned[: -len(suffix)].strip()
            if target in KNOWN_SITES:
                return action_dict("open_web", target=target)
            return action_dict("open_app", target=target)
    return {}


def room_rule(cleaned):
    on_words = {"ac", "aç", "yak", "on"}
    off_words = {"kapat", "sondur", "off"}
    words = set(cleaned.split())
    has_light = any(word.startswith(("isik", "isig", "lamba", "light")) for word in words)
    has_fan = any(word.startswith(("fan", "vantilator")) for word in words)
    if has_light:
        if words & on_words or "turn on" in cleaned:
            return action_dict("room_light_on", target="light")
        if words & off_words or "turn off" in cleaned:
            return action_dict("room_light_off", target="light")
    if has_fan:
        if words & on_words or "turn on" in cleaned:
            return action_dict("room_fan_on", target="fan")
        if words & off_words or "turn off" in cleaned:
            return action_dict("room_fan_off", target="fan")
    if "scene" in words or "sahne" in words:
        return action_dict("room_scene", target=cleaned)
    return {}


def handle_user_text(text):
    cleaned = normalize_text(text)
    if cleaned.startswith("remember that "):
        return remember_note(str(text)[len("remember that ") :].strip())
    for prefix in ["bunu hatirla ", "hatirla "]:
        if cleaned.startswith(prefix):
            return remember_note(cleaned.removeprefix(prefix).strip())
    openjarvis_answer = handle_openjarvis_feature(text)
    if openjarvis_answer:
        return openjarvis_answer
    internet_answer = handle_internet_request(text)
    if internet_answer:
        return internet_answer
    skill_answer = handle_skill(text)
    if skill_answer:
        return skill_answer
    action = rule_based_action(text) or parse_action(classify_action(text))
    if action["action"] == "blocked" and not is_dangerous_request(text):
        action = action_dict("chat")
    emit_hook("before_action", {"text": text, "action": action})
    answer = run_action(action)
    emit_hook("after_action", {"text": text, "action": action, "answer": answer})
    if answer:
        return answer
    return ask_model(text)

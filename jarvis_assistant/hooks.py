from collections import defaultdict, deque
from datetime import datetime


HOOKS = defaultdict(list)
HOOK_HISTORY = deque(maxlen=30)


def register_hook(event_name, callback):
    if not callable(callback):
        raise TypeError("Hook callback must be callable.")
    HOOKS[str(event_name)].append(callback)


def emit_hook(event_name, payload=None):
    event = str(event_name)
    data = dict(payload or {})
    HOOK_HISTORY.append(
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "event": event,
            "action": (data.get("action") or {}).get("action") if isinstance(data.get("action"), dict) else "",
        }
    )
    for callback in list(HOOKS.get(event, [])):
        callback(data)


def hooks_report():
    if not HOOK_HISTORY:
        return "Hooks are ready. No hook events have run yet."
    lines = ["Recent hook events:"]
    for item in list(HOOK_HISTORY)[-10:]:
        suffix = f" ({item['action']})" if item.get("action") else ""
        lines.append(f"- {item['time']} {item['event']}{suffix}")
    return "\n".join(lines)

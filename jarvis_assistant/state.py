DEVELOPER_MODE = False
VOICE_ENABLED = True
LAST_ANSWER = ""


def set_developer_mode(enabled):
    global DEVELOPER_MODE
    DEVELOPER_MODE = bool(enabled)


def is_developer_mode():
    return DEVELOPER_MODE


def set_voice_enabled(enabled):
    global VOICE_ENABLED
    VOICE_ENABLED = bool(enabled)


def is_voice_enabled():
    return VOICE_ENABLED


def set_last_answer(answer):
    global LAST_ANSWER
    LAST_ANSWER = str(answer or "").strip()


def get_last_answer():
    return LAST_ANSWER


def debug(label, value):
    if not DEVELOPER_MODE:
        return
    print(f"[dev] {label}: {value}")

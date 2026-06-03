import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
MEMORY_FILE = BASE_DIR / "jarvis_memory.json"
APP_INDEX_FILE = BASE_DIR / "jarvis_app_index.json"
CONFIG_FILE = BASE_DIR / "jarvis_config.json"

OPENAI_API_KEY = "lm-studio"
OPENAI_BASE_URL = "http://localhost:1234/v1"
OPENAI_MODEL = "google/gemma-3-4b"
MAX_OUTPUT_TOKENS = 150
MAX_MEMORY_ITEMS = 30

SPEECH_LANGUAGES = ["tr-TR", "en-US"]
LISTEN_PHRASE_SECONDS = 12
TTS_MODE = "auto"
DEFAULT_RESPONSE_LANGUAGE = "tr"
CONTEXT_TURNS = 6
ALLOW_CLOUD_STT_FALLBACK = True
DEFAULT_WEATHER_LOCATION = "Istanbul"
INTERNET_FETCH_TIMEOUT_SECONDS = 8
NEWS_RESULT_LIMIT = 5

OFFLINE_STT_MODEL_PATH = BASE_DIR / "models" / "faster-whisper-small"
OFFLINE_STT_LANGUAGE = "tr"
OFFLINE_STT_DEVICE = "cpu"
OFFLINE_STT_COMPUTE_TYPE = "int8"

PIPER_EXE_PATH = BASE_DIR / "tools" / "piper" / "piper.exe"
PIPER_VOICE_MODEL = BASE_DIR / "voices" / "tr_TR-fahrettin-medium.onnx"
PIPER_VOICE_CONFIG = BASE_DIR / "voices" / "tr_TR-fahrettin-medium.onnx.json"
PIPER_LENGTH_SCALE = 1.0
PIPER_VOLUME = 1.0
ALLOW_SYSTEM_TTS_FALLBACK = True
TTS_PROVIDER = "edge"
EDGE_TTS_VOICE = "tr-TR-AhmetNeural"
EDGE_TTS_RATE = "+0%"
EDGE_TTS_VOLUME = "+0%"

WAKE_WORD_ENABLED = False
WAKE_WORD_PHRASES = ["hey jarvis", "jarvis"]

HOME_CONTROL_ENABLED = False
HOME_ASSISTANT_URL = ""
HOME_ASSISTANT_TOKEN = ""
HOME_ASSISTANT_ENTITIES = {
    "light": "",
    "fan": "",
}

HARDWARE_CONTROL_ENABLED = False
HARDWARE_DRY_RUN = True
HARDWARE_ADAPTER = "disabled"
HARDWARE_SERIAL_PORT = ""
HARDWARE_SERIAL_BAUD = 115200
HARDWARE_HTTP_BASE_URL = ""
HARDWARE_HTTP_TIMEOUT_SECONDS = 3
HARDWARE_COMMANDS = {
    "room_light_on": "LIGHT_ON",
    "room_light_off": "LIGHT_OFF",
    "room_fan_on": "FAN_ON",
    "room_fan_off": "FAN_OFF",
    "room_scene": "SCENE",
}


def _load_user_config():
    if not CONFIG_FILE.exists():
        return {}
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _path_setting(settings, key, default):
    value = settings.get(key)
    if not value:
        return default
    path = Path(str(value)).expanduser()
    return path if path.is_absolute() else BASE_DIR / path


_USER_CONFIG = _load_user_config()

DEFAULT_RESPONSE_LANGUAGE = str(_USER_CONFIG.get("default_response_language", DEFAULT_RESPONSE_LANGUAGE))
LISTEN_PHRASE_SECONDS = int(_USER_CONFIG.get("listen_phrase_seconds", LISTEN_PHRASE_SECONDS))
ALLOW_CLOUD_STT_FALLBACK = bool(_USER_CONFIG.get("allow_cloud_stt_fallback", ALLOW_CLOUD_STT_FALLBACK))
DEFAULT_WEATHER_LOCATION = str(_USER_CONFIG.get("default_weather_location", DEFAULT_WEATHER_LOCATION))
INTERNET_FETCH_TIMEOUT_SECONDS = int(_USER_CONFIG.get("internet_fetch_timeout_seconds", INTERNET_FETCH_TIMEOUT_SECONDS))
NEWS_RESULT_LIMIT = int(_USER_CONFIG.get("news_result_limit", NEWS_RESULT_LIMIT))
OFFLINE_STT_MODEL_PATH = _path_setting(_USER_CONFIG, "offline_stt_model_path", OFFLINE_STT_MODEL_PATH)
OFFLINE_STT_LANGUAGE = str(_USER_CONFIG.get("offline_stt_language", OFFLINE_STT_LANGUAGE))
OFFLINE_STT_DEVICE = str(_USER_CONFIG.get("offline_stt_device", OFFLINE_STT_DEVICE))
OFFLINE_STT_COMPUTE_TYPE = str(_USER_CONFIG.get("offline_stt_compute_type", OFFLINE_STT_COMPUTE_TYPE))
PIPER_EXE_PATH = _path_setting(_USER_CONFIG, "piper_exe_path", PIPER_EXE_PATH)
PIPER_VOICE_MODEL = _path_setting(_USER_CONFIG, "piper_voice_model", PIPER_VOICE_MODEL)
PIPER_VOICE_CONFIG = _path_setting(_USER_CONFIG, "piper_voice_config", PIPER_VOICE_CONFIG)
PIPER_LENGTH_SCALE = float(_USER_CONFIG.get("piper_length_scale", PIPER_LENGTH_SCALE))
PIPER_VOLUME = float(_USER_CONFIG.get("piper_volume", PIPER_VOLUME))
ALLOW_SYSTEM_TTS_FALLBACK = bool(_USER_CONFIG.get("allow_system_tts_fallback", ALLOW_SYSTEM_TTS_FALLBACK))
TTS_PROVIDER = str(_USER_CONFIG.get("tts_provider", TTS_PROVIDER))
EDGE_TTS_VOICE = str(_USER_CONFIG.get("edge_tts_voice", EDGE_TTS_VOICE))
EDGE_TTS_RATE = str(_USER_CONFIG.get("edge_tts_rate", EDGE_TTS_RATE))
EDGE_TTS_VOLUME = str(_USER_CONFIG.get("edge_tts_volume", EDGE_TTS_VOLUME))
WAKE_WORD_ENABLED = bool(_USER_CONFIG.get("wake_word_enabled", WAKE_WORD_ENABLED))
HOME_CONTROL_ENABLED = bool(_USER_CONFIG.get("home_control_enabled", HOME_CONTROL_ENABLED))
HOME_ASSISTANT_URL = str(_USER_CONFIG.get("home_assistant_url", HOME_ASSISTANT_URL))
HOME_ASSISTANT_TOKEN = str(_USER_CONFIG.get("home_assistant_token", HOME_ASSISTANT_TOKEN))
HOME_ASSISTANT_ENTITIES = {
    **HOME_ASSISTANT_ENTITIES,
    **(_USER_CONFIG.get("home_assistant_entities") or {}),
}
HARDWARE_CONTROL_ENABLED = bool(_USER_CONFIG.get("hardware_control_enabled", HARDWARE_CONTROL_ENABLED))
HARDWARE_DRY_RUN = bool(_USER_CONFIG.get("hardware_dry_run", HARDWARE_DRY_RUN))
HARDWARE_ADAPTER = str(_USER_CONFIG.get("hardware_adapter", HARDWARE_ADAPTER))
HARDWARE_SERIAL_PORT = str(_USER_CONFIG.get("hardware_serial_port", HARDWARE_SERIAL_PORT))
HARDWARE_SERIAL_BAUD = int(_USER_CONFIG.get("hardware_serial_baud", HARDWARE_SERIAL_BAUD))
HARDWARE_HTTP_BASE_URL = str(_USER_CONFIG.get("hardware_http_base_url", HARDWARE_HTTP_BASE_URL))
HARDWARE_HTTP_TIMEOUT_SECONDS = int(_USER_CONFIG.get("hardware_http_timeout_seconds", HARDWARE_HTTP_TIMEOUT_SECONDS))
HARDWARE_COMMANDS = {
    **HARDWARE_COMMANDS,
    **(_USER_CONFIG.get("hardware_commands") or {}),
}

KNOWN_SITES = {
    "google": "https://www.google.com/",
    "youtube": "https://www.youtube.com/",
    "chatgpt": "https://chatgpt.com/",
    "chat gpt": "https://chatgpt.com/",
    "t3": "https://t3.chat/",
    "t3 chat": "https://t3.chat/",
    "github": "https://github.com/",
}

CMD_OPEN_PHRASES = {
    "cmd",
    "open cmd",
    "can you open cmd",
    "please open cmd",
    "cmd ac",
    "cmd aç",
    "command prompt",
    "open command prompt",
    "can you open command prompt",
    "please open command prompt",
    "komut istemi",
    "komut istemi ac",
    "komut istemi aç",
}

import importlib
import sys
import time

from .stt_whisper import OfflineWhisperRecognizer
from .tts_piper import CompositeSpeaker, EdgeTTSSpeaker, PiperSpeaker, SystemSpeaker
from .vad import audio_has_voice
from .. import state
from ..config import ALLOW_SYSTEM_TTS_FALLBACK, LISTEN_PHRASE_SECONDS, TTS_PROVIDER, WAKE_WORD_ENABLED, WAKE_WORD_PHRASES
from ..text_utils import clean_assistant_output, normalize_text


STT_ENGINE = None
TTS_ENGINE = None
LAST_SPOKEN = ""
LAST_SPOKEN_AT = 0.0


def init_tts_engine():
    edge = EdgeTTSSpeaker()
    piper = PiperSpeaker()
    system = SystemSpeaker() if ALLOW_SYSTEM_TTS_FALLBACK else None
    if TTS_PROVIDER == "piper":
        return CompositeSpeaker([piper, edge, system])
    if TTS_PROVIDER == "system":
        return CompositeSpeaker([system, edge, piper])
    return CompositeSpeaker([edge, piper, system])


def init_stt_engine():
    return OfflineWhisperRecognizer()


def set_tts_engine(engine):
    global TTS_ENGINE
    TTS_ENGINE = engine


def set_stt_engine(engine):
    global STT_ENGINE
    STT_ENGINE = engine


def speech_status():
    stt = STT_ENGINE or OfflineWhisperRecognizer()
    tts = TTS_ENGINE or init_tts_engine()
    return {
        "stt": stt.status(),
        "tts": tts.status(),
        "wake_word_enabled": WAKE_WORD_ENABLED,
        "wake_words": ", ".join(WAKE_WORD_PHRASES),
    }


def speak(text, language="tr"):
    global LAST_SPOKEN, LAST_SPOKEN_AT
    if TTS_ENGINE is None or not state.is_voice_enabled():
        return
    TTS_ENGINE.speak(str(text), language=language)
    LAST_SPOKEN = normalize_text(text)
    LAST_SPOKEN_AT = time.monotonic()


def say(text, language="tr"):
    output_encoding = sys.stdout.encoding or "utf-8"
    clean_text = clean_assistant_output(text)
    safe_text = clean_text.encode(output_encoding, errors="replace").decode(output_encoding)
    print(f"Jarvis: {safe_text}")
    state.set_last_answer(safe_text)
    speak(safe_text, language=language)


def looks_like_echo(text):
    if not LAST_SPOKEN:
        return False
    if time.monotonic() - LAST_SPOKEN_AT > 8:
        return False
    heard = normalize_text(text)
    return heard and (heard in LAST_SPOKEN or LAST_SPOKEN in heard)


def should_wake(text):
    if not WAKE_WORD_ENABLED:
        return True
    heard = normalize_text(text)
    return any(normalize_text(phrase) in heard for phrase in WAKE_WORD_PHRASES)


def strip_wake_word(text):
    cleaned = str(text)
    lowered = normalize_text(cleaned)
    for phrase in WAKE_WORD_PHRASES:
        normalized = normalize_text(phrase)
        if normalized in lowered:
            return cleaned.replace(phrase, "").strip(" ,.!?")
    return cleaned


def choose_best_candidate(candidates):
    if not candidates:
        return ""
    return candidates[0]["text"] if isinstance(candidates[0], dict) else str(candidates[0])


def listen_command(recognizer, source, choose_candidate=None):
    engine = STT_ENGINE or init_stt_engine()
    choose_candidate = choose_candidate or choose_best_candidate
    print("Listening...")
    audio = recognizer.listen(source, timeout=None, phrase_time_limit=LISTEN_PHRASE_SECONDS)
    if not audio_has_voice(audio):
        return ""
    candidates = engine.transcribe_audio_data(audio)
    if candidates:
        print("I heard these possibilities:")
        for index, candidate in enumerate(candidates[:3], start=1):
            text = candidate.get("text", "")
            confidence = candidate.get("confidence", 0.0)
            print(f"  {index}. {text} ({confidence:.2f})")
    text = choose_candidate(candidates)
    if not text or looks_like_echo(text) or not should_wake(text):
        return ""
    text = strip_wake_word(text)
    if text:
        print(f"You said: {text}")
    return text


def listen_once(recognizer, source, choose_best_candidate_callback):
    return listen_command(recognizer, source, choose_best_candidate_callback)


def optional_dependency(name):
    try:
        return importlib.import_module(name)
    except ImportError:
        return None

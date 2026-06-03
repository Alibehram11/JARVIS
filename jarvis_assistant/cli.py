import json
from urllib.request import Request, urlopen

import speech_recognition as sr

from . import state
from .actions import handle_user_text, rule_based_action
from .apps import build_application_index, search_apps
from .config import OPENAI_BASE_URL, OPENAI_MODEL
from .hooks import hooks_report
from .hardware import hardware_status
from .memory import clear_memory
from .openjarvis_features import handle_openjarvis_feature
from .platform_utils import current_platform
from .privacy import privacy_report, tracked_files_report
from .speech import init_stt_engine, init_tts_engine, listen_once, say, set_stt_engine, set_tts_engine, speech_status
from .skills import handle_skill
from .text_utils import normalize_text


def should_exit(text):
    return normalize_text(text) in {"exit", "quit", "bye", "cik", "çık", "stop jarvis", "kapat jarvis"}


def wants_type_mode(text):
    return normalize_text(text) in {
        "type",
        "type mode",
        "keyboard",
        "keyboard mode",
        "yaz",
        "yazi",
        "yazı",
        "yazi modu",
        "yazı modu",
    }


def wants_developer_mode(text):
    return normalize_text(text) in {"developer mode", "development mode", "dev mode", "change mode"}


def wants_normal_mode(text):
    return normalize_text(text) in {"normal mode", "user mode", "exit developer mode"}


def choose_best_candidate(candidates):
    if not candidates:
        return ""
    for candidate in candidates:
        text = candidate.get("text", "") if isinstance(candidate, dict) else str(candidate)
        if rule_based_action(text):
            return text
    best = candidates[0]
    return best.get("text", "") if isinstance(best, dict) else str(best)


def help_text():
    return (
        "Komutlar: uygulama/site aç, 'python ara', 'chrome kapat', 'ışığı aç', "
        "'remember that ...' veya 'hatırla ...', 'developer mode', '/apps chrome', "
        "'/diagnostics', '/voice test', 'mute voice', 'unmute voice', 'repeat', "
        "'privacy check', 'tracked files'."
    )


def check_lm_studio():
    try:
        request = Request(f"{OPENAI_BASE_URL}/models")
        with urlopen(request, timeout=3) as response:
            data = json.loads(response.read().decode("utf-8"))
        models = [item.get("id", "") for item in data.get("data", [])]
        if OPENAI_MODEL in models:
            say(f"LM Studio bağlı: {OPENAI_MODEL}")
        else:
            say("LM Studio çalışıyor, ama seçili model listede görünmedi.")
    except Exception as exc:
        say(f"LM Studio hazır değil: {exc}")


def diagnostics_text():
    status = speech_status()
    try:
        app_count = len(search_apps("", limit=10000))
    except Exception:
        app_count = 0
    return (
        "Diagnostics:\n"
        f"- LM Studio: {OPENAI_BASE_URL} / {OPENAI_MODEL}\n"
        f"- Platform: {current_platform()}\n"
        f"- STT: {status['stt']}\n"
        f"- TTS: {status['tts']}\n"
        f"- Voice output: {state.is_voice_enabled()}\n"
        f"- Hardware: {hardware_status()}\n"
        f"- Wake word: {status['wake_word_enabled']} ({status['wake_words']})\n"
        f"- App index matches: {app_count}"
    )


def handle_command(user_input):
    cleaned = normalize_text(user_input)
    if wants_developer_mode(user_input):
        state.set_developer_mode(True)
        return "Developer mode enabled. I will print prompts, raw AI outputs, and token usage when available."
    if wants_normal_mode(user_input):
        state.set_developer_mode(False)
        return "Developer mode disabled."
    if cleaned in {"help", "/help", "yardim", "yardım"}:
        return help_text()
    if cleaned in {"clear memory", "memory clear", "hafizayi temizle", "hafızayı temizle"}:
        clear_memory()
        return "Memory cleared."
    if cleaned in {"/diagnostics", "diagnostics", "durum", "sistem durumu"}:
        return diagnostics_text()
    if cleaned in {"/voice test", "voice test", "ses testi"}:
        return "Ses testi hazır. Beni duyuyorsan TTS çalışıyor; mikrofon için bir komut söyle."
    if cleaned in {"mute", "mute voice", "voice off", "sesi kapat", "konusma", "konuşma"}:
        state.set_voice_enabled(False)
        return "Voice output muted. I will keep writing responses."
    if cleaned in {"unmute", "unmute voice", "voice on", "sesi ac", "sesi aç", "konus", "konuş"}:
        state.set_voice_enabled(True)
        return "Voice output enabled."
    if cleaned in {"repeat", "repeat last", "tekrar et", "son cevabi tekrarla", "son cevabı tekrarla"}:
        return state.get_last_answer() or "Henüz tekrar edilecek bir cevap yok."
    if cleaned in {"privacy check", "privacy scan", "gizlilik kontrol", "gizlilik kontrolu"}:
        return privacy_report()
    if cleaned in {"tracked files", "git files", "gidecek dosyalar", "takipli dosyalar"}:
        return tracked_files_report()
    if cleaned in {"hooks", "/hooks", "hook status", "hook durumu"}:
        return hooks_report()
    if cleaned in {"hardware", "/hardware", "arduino", "esp32", "donanim", "donanım"}:
        return hardware_status()
    openjarvis_answer = handle_openjarvis_feature(user_input)
    if openjarvis_answer:
        return openjarvis_answer
    skill_answer = handle_skill(user_input)
    if skill_answer:
        return skill_answer
    if cleaned.startswith("/apps"):
        query = user_input[5:].strip()
        matches = search_apps(query)
        return "Eşleşen uygulamalar: " + (", ".join(matches) if matches else "bulunamadı")
    return handle_user_text(user_input)


def handle_and_say(user_input):
    try:
        say(handle_command(user_input))
    except Exception as exc:
        say(f"Bunu tamamlayamadım: {exc}")


def voice_loop():
    say("Hazırım.")
    print("Listening stays on. Speak when you want something, or say 'type mode' to write.")
    check_lm_studio()
    apps = build_application_index()
    say(f"Güvenli uygulama listesi hazır: {len(apps)} uygulama bulundu.")

    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 2
    recognizer.non_speaking_duration = 1

    try:
        with sr.Microphone() as source:
            print("Calibrating microphone...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            unclear_count = 0
            while True:
                user_input = listen_once(recognizer, source, choose_best_candidate)
                if not user_input:
                    unclear_count += 1
                    if unclear_count == 1 or unclear_count % 5 == 0:
                        print(f"No clear speech detected ({unclear_count}). Continuing to listen...")
                    continue
                unclear_count = 0
                if should_exit(user_input):
                    say("Görüşürüz.")
                    break
                if wants_type_mode(user_input):
                    typed = input("Type to Jarvis: ").strip()
                    if typed:
                        print(f"You typed: {typed}")
                        if should_exit(typed):
                            say("Görüşürüz.")
                            break
                        handle_and_say(typed)
                    print("Listening again...")
                    continue
                if normalize_text(user_input) in {"refresh apps", "uygulamalari yenile", "uygulamaları yenile"}:
                    apps = build_application_index()
                    say(f"Güvenli uygulama listesi yenilendi: {len(apps)} uygulama bulundu.")
                    continue
                handle_and_say(user_input)
    except KeyboardInterrupt:
        print()
        say("Görüşürüz.")
    except Exception as exc:
        say(f"Mikrofon hatası: {exc}")
        print("Falling back to type mode.")
        typed_loop()


def typed_loop():
    say("Yazı modu açık. Dinlemeye dönmek için /voice yaz.")
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            say("Görüşürüz.")
            break
        if not user_input:
            continue
        if should_exit(user_input):
            say("Görüşürüz.")
            break
        if normalize_text(user_input) in {"/voice", "voice", "listen", "listening"}:
            voice_loop()
            break
        if normalize_text(user_input) in {"/refresh", "refresh apps"}:
            apps = build_application_index()
            say(f"Güvenli uygulama listesi yenilendi: {len(apps)} uygulama bulundu.")
            continue
        handle_and_say(user_input)


def main(argv=None):
    argv = argv or []
    set_tts_engine(init_tts_engine())
    set_stt_engine(init_stt_engine())
    if len(argv) > 1 and argv[1].lower() in {"--type", "--text"}:
        typed_loop()
    else:
        voice_loop()

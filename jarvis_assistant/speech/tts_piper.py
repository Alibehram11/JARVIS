import importlib
import subprocess
import tempfile
import wave
from array import array
from pathlib import Path

from ..config import (
    PIPER_EXE_PATH,
    PIPER_LENGTH_SCALE,
    PIPER_VOLUME,
    PIPER_VOICE_CONFIG,
    PIPER_VOICE_MODEL,
)


class PiperSpeaker:
    def __init__(self):
        self.error = ""

    @property
    def available(self):
        return Path(PIPER_EXE_PATH).exists() and Path(PIPER_VOICE_MODEL).exists()

    def setup_hint(self):
        return (
            "Offline Turkish TTS is not ready. Place piper.exe at "
            f"{PIPER_EXE_PATH} and a Turkish voice model at {PIPER_VOICE_MODEL}."
        )

    def status(self):
        if not Path(PIPER_EXE_PATH).exists():
            return f"missing piper.exe: {PIPER_EXE_PATH}"
        if not Path(PIPER_VOICE_MODEL).exists():
            return f"missing Turkish voice model: {PIPER_VOICE_MODEL}"
        return f"ready: {PIPER_VOICE_MODEL}"

    def speak(self, text, language="tr"):
        if not self.available:
            self.error = self.setup_hint()
            print(self.error)
            return
        wav_path = ""
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
                wav_path = temp_audio.name
            command = [
                str(PIPER_EXE_PATH),
                "--model",
                str(PIPER_VOICE_MODEL),
                "--output_file",
                wav_path,
                "--length_scale",
                str(PIPER_LENGTH_SCALE),
            ]
            if Path(PIPER_VOICE_CONFIG).exists():
                command.extend(["--config", str(PIPER_VOICE_CONFIG)])
            subprocess.run(
                command,
                input=str(text),
                text=True,
                check=True,
                capture_output=True,
            )
            apply_volume(wav_path, PIPER_VOLUME)
            play_wav(wav_path)
        except Exception as exc:
            print(f"Piper TTS failed: {exc}")
        finally:
            if wav_path:
                try:
                    Path(wav_path).unlink()
                except OSError:
                    pass


class SystemSpeaker:
    def __init__(self):
        self.engine = None
        self.available = False
        self._init_engine()

    def _init_engine(self):
        win32com_client = None
        try:
            win32com_client = importlib.import_module("win32com.client")
        except ImportError:
            pass
        if win32com_client is not None:
            try:
                self.engine = win32com_client.Dispatch("SAPI.SpVoice")
                self.available = True
                return
            except Exception:
                self.engine = None
        try:
            pyttsx3 = importlib.import_module("pyttsx3")
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", 165)
            self.available = True
        except Exception:
            self.engine = None
            self.available = False

    def status(self):
        return "ready: Windows system voice" if self.available else "missing system TTS"

    def speak(self, text, language="tr"):
        if not self.available or self.engine is None:
            return
        try:
            if hasattr(self.engine, "Speak"):
                self.engine.Speak(str(text))
            else:
                self.engine.say(str(text))
                self.engine.runAndWait()
        except Exception as exc:
            print(f"System TTS failed: {exc}")


def play_wav(path):
    winsound = None
    try:
        winsound = importlib.import_module("winsound")
    except ImportError:
        pass
    if winsound is not None:
        winsound.PlaySound(str(path), winsound.SND_FILENAME)
        return
    playsound = None
    try:
        playsound = importlib.import_module("playsound")
    except ImportError:
        pass
    if playsound is not None:
        playsound.playsound(str(path))


def apply_volume(path, volume):
    if volume == 1.0:
        return
    try:
        with wave.open(path, "rb") as source:
            params = source.getparams()
            frames = source.readframes(source.getnframes())
        if params.sampwidth != 2:
            return
        samples = array("h")
        samples.frombytes(frames)
        factor = max(0.0, min(2.0, float(volume)))
        for index, sample in enumerate(samples):
            samples[index] = int(max(-32768, min(32767, sample * factor)))
        with wave.open(path, "wb") as target:
            target.setparams(params)
            target.writeframes(samples.tobytes())
    except Exception:
        return

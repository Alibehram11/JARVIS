import tempfile
from pathlib import Path

from ..config import (
    ALLOW_CLOUD_STT_FALLBACK,
    OFFLINE_STT_COMPUTE_TYPE,
    OFFLINE_STT_DEVICE,
    OFFLINE_STT_LANGUAGE,
    OFFLINE_STT_MODEL_PATH,
    SPEECH_LANGUAGES,
)


class OfflineWhisperRecognizer:
    def __init__(self):
        self.model = None
        self.error = ""
        self.warned_offline_missing = False
        self.warned_cloud_fallback = False

    @property
    def available(self):
        return self.model_path_ready() and self.package_ready()

    def model_path_ready(self):
        return Path(OFFLINE_STT_MODEL_PATH).exists()

    def package_ready(self):
        try:
            import faster_whisper  # noqa: F401
        except ImportError:
            return False
        return True

    def setup_hint(self):
        return (
            "Offline STT is not ready. Install faster-whisper, then place a local model at "
            f"{OFFLINE_STT_MODEL_PATH}. Jarvis will not download speech models automatically."
        )

    def status(self):
        if not self.package_ready():
            fallback = "cloud STT fallback enabled" if ALLOW_CLOUD_STT_FALLBACK else "no fallback"
            return f"missing package: faster-whisper ({fallback})"
        if not self.model_path_ready():
            fallback = "cloud STT fallback enabled" if ALLOW_CLOUD_STT_FALLBACK else "no fallback"
            return f"missing local model: {OFFLINE_STT_MODEL_PATH} ({fallback})"
        return f"ready: {OFFLINE_STT_MODEL_PATH}"

    def load_model(self):
        if self.model is not None:
            return self.model
        if not self.available:
            self.error = self.setup_hint()
            return None
        try:
            from faster_whisper import WhisperModel

            self.model = WhisperModel(
                str(OFFLINE_STT_MODEL_PATH),
                device=OFFLINE_STT_DEVICE,
                compute_type=OFFLINE_STT_COMPUTE_TYPE,
            )
        except Exception as exc:
            self.error = f"Offline STT failed to load: {exc}"
            return None
        return self.model

    def transcribe_audio_data(self, audio):
        model = self.load_model()
        if model is None:
            if self.error and not self.warned_offline_missing:
                print(self.error)
                self.warned_offline_missing = True
            return self.transcribe_with_cloud_fallback(audio)
        temp_path = ""
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
                temp_path = temp_audio.name
                temp_audio.write(audio.get_wav_data())
            segments, _ = model.transcribe(
                temp_path,
                language=OFFLINE_STT_LANGUAGE or None,
                beam_size=3,
                vad_filter=True,
                condition_on_previous_text=False,
            )
            candidates = []
            for segment in segments:
                text = segment.text.strip()
                if not text:
                    continue
                confidence = max(0.0, min(1.0, 1.0 + float(segment.avg_logprob or 0.0)))
                candidates.append({"text": text, "confidence": confidence})
            return sorted(candidates, key=lambda item: item["confidence"], reverse=True)[:3]
        except Exception as exc:
            print(f"Offline STT failed: {exc}")
            return []
        finally:
            if temp_path:
                try:
                    Path(temp_path).unlink()
                except OSError:
                    pass

    def transcribe_with_cloud_fallback(self, audio):
        if not ALLOW_CLOUD_STT_FALLBACK:
            return []
        try:
            import speech_recognition as sr
        except ImportError:
            return []
        if not self.warned_cloud_fallback:
            print("Using cloud STT fallback because the local Whisper model is not ready.")
            self.warned_cloud_fallback = True
        recognizer = sr.Recognizer()
        candidates = []
        for language in SPEECH_LANGUAGES:
            try:
                result = recognizer.recognize_google(audio, language=language, show_all=True)
            except Exception:
                continue
            alternatives = result.get("alternative", []) if isinstance(result, dict) else []
            for item in alternatives:
                transcript = item.get("transcript", "").strip()
                if transcript:
                    candidates.append(
                        {
                            "text": transcript,
                            "confidence": float(item.get("confidence", 0.55) or 0.55),
                            "source": f"google:{language}",
                        }
                    )
        unique = []
        seen = set()
        for candidate in sorted(candidates, key=lambda item: item["confidence"], reverse=True):
            key = candidate["text"].casefold()
            if key in seen:
                continue
            seen.add(key)
            unique.append(candidate)
        return unique[:3]

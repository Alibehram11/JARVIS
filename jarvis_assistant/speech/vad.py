try:
    import audioop
except ImportError:
    audioop = None


MIN_VOICE_RMS = 180


def audio_has_voice(audio):
    if audioop is None:
        return True
    try:
        raw = audio.get_raw_data()
        width = audio.sample_width
        rms = audioop.rms(raw, width)
    except Exception:
        return True
    return rms >= MIN_VOICE_RMS

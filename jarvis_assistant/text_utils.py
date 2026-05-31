import re
import unicodedata


def normalize_text(text):
    text = str(text).lower().strip()
    replacements = {
        "ı": "i",
        "ğ": "g",
        "ü": "u",
        "ş": "s",
        "ö": "o",
        "ç": "c",
        "Ä±": "i",
        "ÄŸ": "g",
        "Ã¼": "u",
        "ÅŸ": "s",
        "Ã¶": "o",
        "Ã§": "c",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9 .:/_-]+", " ", text).strip()


def looks_turkish(text):
    lowered = str(text).lower()
    if any(char in lowered for char in "çğıöşü"):
        return True
    words = set(re.findall(r"[a-zçğıöşü]+", lowered))
    return bool(words & {"ac", "aç", "kapat", "ara", "ışık", "isik", "fan", "teşekkür", "tesekkur"})


def clean_assistant_output(text):
    cleaned = str(text).strip()
    cleaned = re.sub(r"^(jarvis\s*:\s*)+", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"^(jarvis[,.! ]+){2,}", "Jarvis ", cleaned, flags=re.IGNORECASE).strip()
    return cleaned

import re
import unicodedata


TURKISH_REPLACEMENTS = {
    "ı": "i",
    "ğ": "g",
    "ü": "u",
    "ş": "s",
    "ö": "o",
    "ç": "c",
    "İ": "i",
}

MOJIBAKE_REPLACEMENTS = {
    "Ä±": "i",
    "ÄŸ": "g",
    "Ã¼": "u",
    "ÅŸ": "s",
    "Ã¶": "o",
    "Ã§": "c",
    "Ã„Â±": "i",
    "Ã„Å¸": "g",
    "ÃƒÂ¼": "u",
    "Ã…Å¸": "s",
    "ÃƒÂ¶": "o",
    "ÃƒÂ§": "c",
}

TURKISH_HINTS = {
    "ac",
    "aç",
    "kapat",
    "ara",
    "ışık",
    "isik",
    "fan",
    "teşekkür",
    "tesekkur",
    "hatırla",
    "hatirla",
}


def normalize_text(text):
    text = str(text).lower().strip()
    for old, new in {**TURKISH_REPLACEMENTS, **MOJIBAKE_REPLACEMENTS}.items():
        text = text.replace(old.lower(), new)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9 .:/_-]+", " ", text).strip()


def looks_turkish(text):
    lowered = str(text).lower()
    if any(char in lowered for char in "çğıöşü"):
        return True
    words = set(re.findall(r"[a-zçğıöşü]+", lowered))
    normalized_words = set(normalize_text(word) for word in words)
    return bool(words & TURKISH_HINTS or normalized_words & {normalize_text(word) for word in TURKISH_HINTS})


def clean_assistant_output(text):
    cleaned = str(text).strip()
    cleaned = re.sub(r"^(jarvis\s*:\s*)+", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"^(jarvis[,.! ]+){2,}", "Jarvis ", cleaned, flags=re.IGNORECASE).strip()
    return cleaned

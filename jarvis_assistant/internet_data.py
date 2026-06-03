import html
import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

from .config import DEFAULT_WEATHER_LOCATION, INTERNET_FETCH_TIMEOUT_SECONDS, NEWS_RESULT_LIMIT
from .text_utils import normalize_text


@dataclass(frozen=True)
class InternetRequest:
    kind: str
    query: str = ""
    location: str = ""


NEWS_STOPWORDS = {
    "bana",
    "internetden",
    "internetten",
    "internet",
    "oku",
    "anlat",
    "soyle",
    "soyler",
    "haber",
    "haberler",
    "haberi",
    "haberleri",
    "hakkinda",
    "hakkindaki",
    "hakinda",
    "hakindaki",
    "diyorum",
    "okuyup",
    "okuyp",
    "versin",
    "ver",
    "ile",
    "ve",
    "son",
    "latest",
    "news",
    "read",
    "tell",
    "about",
    "for",
    "me",
}

WEATHER_STOPWORDS = {
    "bana",
    "benim",
    "internetden",
    "internetten",
    "internet",
    "oku",
    "anlat",
    "soyle",
    "hava",
    "durumu",
    "durumum",
    "weather",
    "forecast",
    "bugun",
    "today",
    "my",
}


def parse_internet_request(text):
    cleaned = normalize_text(text)
    if not cleaned:
        return None
    if is_weather_request(cleaned):
        return InternetRequest("weather", location=extract_weather_location(cleaned))
    if is_news_request(cleaned):
        return InternetRequest("news", query=extract_news_query(cleaned))
    return None


def handle_internet_request(text):
    request = parse_internet_request(text)
    if request is None:
        return ""
    if request.kind == "weather":
        return fetch_weather(request.location)
    if request.kind == "news":
        return fetch_news(request.query)
    return ""


def is_news_request(cleaned):
    has_news_word = any(word in cleaned.split() for word in ("haber", "haberler", "haberi", "haberleri", "news"))
    wants_reading = any(word in cleaned.split() for word in ("oku", "anlat", "soyle", "read", "tell", "latest", "son"))
    return has_news_word and wants_reading


def is_weather_request(cleaned):
    return (
        "hava durumu" in cleaned
        or "hava durumum" in cleaned
        or cleaned.startswith("weather")
        or cleaned.startswith("forecast")
        or "weather today" in cleaned
    )


def extract_news_query(cleaned):
    words = [word for word in cleaned.split() if word not in NEWS_STOPWORDS]
    query = " ".join(words).strip()
    return query or "turkiye"


def extract_weather_location(cleaned):
    words = [word for word in cleaned.split() if word not in WEATHER_STOPWORDS]
    location = " ".join(words).strip()
    return location or DEFAULT_WEATHER_LOCATION


def fetch_news(query):
    url = google_news_url(query)
    try:
        raw = fetch_url(url)
        titles = parse_google_news_titles(raw)
    except Exception as exc:
        return f"Haberleri alamadim. Internet baglantisi veya Google News yaniti sorunlu olabilir. Hata: {exc}"
    if not titles:
        return f"{query} icin haber bulamadim."
    topic = query if query else "son haberler"
    lines = [f"{topic} hakkinda son haberler:"]
    for index, title in enumerate(titles[:NEWS_RESULT_LIMIT], start=1):
        lines.append(f"{index}. {title}")
    return "\n".join(lines)


def google_news_url(query):
    if query:
        return "https://news.google.com/rss/search?q=" + quote_plus(query) + "&hl=tr&gl=TR&ceid=TR:tr"
    return "https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr"


def parse_google_news_titles(raw_xml):
    root = ET.fromstring(raw_xml)
    titles = []
    for item in root.findall(".//item"):
        title = item.findtext("title") or ""
        title = clean_feed_text(title)
        if title:
            titles.append(title)
    return titles


def fetch_weather(location):
    url = "https://wttr.in/" + quote_plus(location) + "?format=j1&lang=tr"
    try:
        data = json.loads(fetch_url(url))
    except Exception as exc:
        return f"Hava durumunu alamadim. Internet baglantisi veya wttr.in yaniti sorunlu olabilir. Hata: {exc}"
    current = (data.get("current_condition") or [{}])[0]
    area = (data.get("nearest_area") or [{}])[0]
    place = first_value(area.get("areaName")) or location
    country = first_value(area.get("country"))
    desc = first_value(current.get("lang_tr")) or first_value(current.get("weatherDesc")) or "bilinmiyor"
    temp = current.get("temp_C", "?")
    feels = current.get("FeelsLikeC", "?")
    humidity = current.get("humidity", "?")
    wind = current.get("windspeedKmph", "?")
    label = f"{place}, {country}" if country else place
    return (
        f"{label} hava durumu: {desc}. "
        f"Sicaklik {temp} derece, hissedilen {feels} derece. "
        f"Nem %{humidity}, ruzgar {wind} kilometre saat."
    )


def first_value(value):
    if isinstance(value, list) and value:
        item = value[0]
        if isinstance(item, dict):
            return str(item.get("value", "")).strip()
        return str(item).strip()
    if isinstance(value, str):
        return value.strip()
    return ""


def clean_feed_text(value):
    text = html.unescape(str(value)).strip()
    text = re.sub(r"\s+", " ", text)
    return text


def fetch_url(url):
    request = Request(url, headers={"User-Agent": "JARVIS-local-assistant/1.0"})
    with urlopen(request, timeout=INTERNET_FETCH_TIMEOUT_SECONDS) as response:
        return response.read().decode("utf-8", errors="replace")

import math
import operator
import platform
import random
import secrets
import string
from dataclasses import dataclass

from .platform_utils import current_platform
from .text_utils import normalize_text


@dataclass(frozen=True)
class Skill:
    name: str
    summary: str
    examples: tuple[str, ...]


SKILLS = [
    Skill("calculate", "Safe arithmetic calculator.", ("calculate 2+2", "hesapla 12*8")),
    Skill("convert", "Length, mass, temperature, speed, and time conversions.", ("convert 10 km to miles", "25 c to f")),
    Skill("random", "Random numbers, choices, and passwords.", ("random number 1 10", "random password 16")),
    Skill("health", "BMI and BMR helpers.", ("bmi 70 1.75", "bmr male 25 180 75")),
    Skill("fun", "Jokes, facts, and boredom suggestions.", ("joke", "fact", "bored")),
    Skill("games", "Small game suggestions and scaffold.", ("games", "play hangman")),
    Skill("qr", "QR generation scaffold.", ("qr https://example.com",)),
    Skill("system", "Safe system summary.", ("system summary", "os info")),
    Skill("weather", "Weather scaffold, no API key required yet.", ("weather Istanbul",)),
    Skill("market", "Stock/crypto scaffold, no API key required yet.", ("stock AAPL", "crypto BTC")),
    Skill("commands", "Command catalog.", ("commands", "what can you do")),
    Skill("plugins", "Integrated hook/skill catalog.", ("plugins", "skills")),
]

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break, and it said: no problem, I will go to sleep.",
    "Debugging is like being a detective in a story where you are also the suspect.",
]

FACTS = [
    "The first computer mouse was made of wood.",
    "Python was named after Monty Python, not the snake.",
    "A local-first assistant can keep private data out of cloud services by design.",
]

BORED_IDEAS = [
    "Try a ten-minute room setup sprint: clean the desk, test the mic, and run diagnostics.",
    "Ask JARVIS to list apps, then pick one tool to improve your workflow.",
    "Sketch a tiny ESP32 light-control plan, but keep real device control disabled until tested.",
]

CONVERSIONS = {
    ("km", "miles"): lambda value: value * 0.621371,
    ("miles", "km"): lambda value: value / 0.621371,
    ("kg", "lb"): lambda value: value * 2.20462,
    ("lb", "kg"): lambda value: value / 2.20462,
    ("c", "f"): lambda value: value * 9 / 5 + 32,
    ("f", "c"): lambda value: (value - 32) * 5 / 9,
    ("m", "ft"): lambda value: value * 3.28084,
    ("ft", "m"): lambda value: value / 3.28084,
    ("kph", "mph"): lambda value: value * 0.621371,
    ("mph", "kph"): lambda value: value / 0.621371,
    ("minutes", "seconds"): lambda value: value * 60,
    ("seconds", "minutes"): lambda value: value / 60,
}

SAFE_OPERATORS = {
    ast_name: func
    for ast_name, func in {
        "Add": operator.add,
        "Sub": operator.sub,
        "Mult": operator.mul,
        "Div": operator.truediv,
        "Pow": operator.pow,
        "Mod": operator.mod,
        "USub": operator.neg,
    }.items()
}


def skills_report():
    lines = ["Available safe skills:"]
    for skill in SKILLS:
        lines.append(f"- {skill.name}: {skill.summary} Example: {skill.examples[0]}")
    return "\n".join(lines)


def command_catalog():
    return (
        "Core commands: open apps/sites, search Google, close windows, diagnostics, privacy check, "
        "tracked files, hooks, hardware, mute/unmute voice, repeat, remember/clear memory. "
        "Extra skills: calculate, convert, random, BMI/BMR, joke, fact, bored, games, QR scaffold, weather scaffold, market scaffold."
    )


def handle_skill(text):
    cleaned = normalize_text(text)
    if cleaned in {"skills", "plugins", "skill list", "plugin list"}:
        return skills_report()
    if cleaned in {"commands", "what can you do", "help skills", "neler yapabilirsin"}:
        return command_catalog()
    if cleaned.startswith("calculate ") or cleaned.startswith("hesapla "):
        expression = text.split(" ", 1)[1]
        return safe_calculate(expression)
    if cleaned.startswith("convert ") or " to " in cleaned:
        result = convert_units(cleaned)
        if result:
            return result
    if cleaned.startswith("random password"):
        return random_password(cleaned)
    if cleaned.startswith("random number") or cleaned.startswith("rastgele sayi"):
        return random_number(cleaned)
    if cleaned.startswith("random list") or cleaned.startswith("choose ") or cleaned.startswith("sec "):
        return random_choice(text)
    if cleaned.startswith("bmi "):
        return bmi(cleaned)
    if cleaned.startswith("bmr "):
        return bmr(cleaned)
    if cleaned in {"joke", "tell me a joke", "saka", "şaka"}:
        return random.choice(JOKES)
    if cleaned in {"fact", "random fact", "bilgi"}:
        return random.choice(FACTS)
    if cleaned in {"bored", "activity", "sikildim", "sıkıldım"}:
        return random.choice(BORED_IDEAS)
    if cleaned in {"games", "play game", "play hangman", "play wordle"}:
        return "Game scaffold ready: I can suggest Hangman, Wordle, Rock-Paper-Scissors, or Guess Number. Full game loops are planned."
    if cleaned.startswith("qr "):
        payload = text.split(" ", 1)[1].strip()
        return f"QR scaffold ready for: {payload}. I will add local PNG generation when qrcode is installed."
    if cleaned.startswith("weather "):
        return "Weather scaffold ready. Add a weather provider later; I will not send location data without explicit configuration."
    if cleaned.startswith("stock ") or cleaned.startswith("crypto "):
        return "Market scaffold ready. Add a market-data provider later; no symbol data is sent anywhere right now."
    if cleaned in {"system summary", "os info", "system info"}:
        return system_summary()
    return ""


def safe_calculate(expression):
    import ast

    def eval_node(node):
        if isinstance(node, ast.Expression):
            return eval_node(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp):
            op = SAFE_OPERATORS.get(type(node.op).__name__)
            if op is None:
                raise ValueError("unsupported operator")
            return op(eval_node(node.left), eval_node(node.right))
        if isinstance(node, ast.UnaryOp):
            op = SAFE_OPERATORS.get(type(node.op).__name__)
            if op is None:
                raise ValueError("unsupported operator")
            return op(eval_node(node.operand))
        raise ValueError("unsupported expression")

    try:
        tree = ast.parse(expression, mode="eval")
        result = eval_node(tree)
    except Exception:
        return "I can only calculate safe arithmetic expressions."
    return f"Result: {result:g}"


def convert_units(cleaned):
    parts = cleaned.replace("convert ", "").split()
    if len(parts) < 4 or parts[-2] != "to":
        return ""
    try:
        value = float(parts[0])
    except ValueError:
        return ""
    source = parts[1]
    target = parts[-1]
    converter = CONVERSIONS.get((source, target))
    if converter is None:
        return "I do not support that conversion yet."
    return f"{value:g} {source} = {converter(value):.4g} {target}"


def random_password(cleaned):
    parts = cleaned.split()
    length = 16
    if parts and parts[-1].isdigit():
        length = max(8, min(64, int(parts[-1])))
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "Generated password -> " + "".join(secrets.choice(alphabet) for _ in range(length))


def random_number(cleaned):
    numbers = [int(part) for part in cleaned.split() if part.lstrip("-").isdigit()]
    low, high = (1, 100) if len(numbers) < 2 else (numbers[0], numbers[1])
    if low > high:
        low, high = high, low
    return f"Random number: {random.randint(low, high)}"


def random_choice(text):
    cleaned = normalize_text(text)
    if cleaned.startswith("choose "):
        payload = text[len("choose ") :]
    elif cleaned.startswith("sec "):
        payload = text[len("sec ") :]
    elif cleaned.startswith("random list "):
        payload = text[len("random list ") :]
    else:
        payload = text
    items = [item.strip(" ,") for item in payload.replace("|", ",").split(",") if item.strip(" ,")]
    if not items:
        return "Give me a list of items to choose from."
    return "I choose: " + random.choice(items)


def bmi(cleaned):
    numbers = [float(part) for part in cleaned.split() if is_number(part)]
    if len(numbers) < 2:
        return "Usage: bmi <kg> <meters>"
    weight, height = numbers[0], numbers[1]
    if height <= 0:
        return "Height must be greater than zero."
    return f"BMI: {weight / (height * height):.1f}"


def bmr(cleaned):
    parts = cleaned.split()
    numbers = [float(part) for part in parts if is_number(part)]
    gender = "male" if "male" in parts or "erkek" in parts else "female"
    if len(numbers) < 3:
        return "Usage: bmr <male/female> <age> <cm> <kg>"
    age, height_cm, weight = numbers[0], numbers[1], numbers[2]
    base = 10 * weight + 6.25 * height_cm - 5 * age
    result = base + (5 if gender == "male" else -161)
    return f"BMR estimate: {result:.0f} kcal/day"


def system_summary():
    return (
        f"System: {platform.system()} {platform.release()} | "
        f"Python: {platform.python_version()} | Platform mode: {current_platform()}"
    )


def is_number(value):
    try:
        float(value)
        return True
    except ValueError:
        return False

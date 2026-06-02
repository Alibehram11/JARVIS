from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "assets" / "demo.gif"


FRAMES = [
    [
        "JARVIS Local Desktop Assistant",
        "",
        "You: /diagnostics",
        "Jarvis: STT, TTS, platform and privacy status are ready.",
    ],
    [
        "JARVIS Local Desktop Assistant",
        "",
        "You: Chrome'u ac",
        "Jarvis: Chrome aciliyor.",
    ],
    [
        "JARVIS Local Desktop Assistant",
        "",
        "You: isigi ac",
        "Jarvis: Smart room command prepared.",
    ],
    [
        "JARVIS Local Desktop Assistant",
        "",
        "You: privacy check",
        "Jarvis: Privacy check passed. No obvious secrets found.",
    ],
]


def load_font(size):
    for name in ["C:/Windows/Fonts/consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]:
        path = Path(name)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def draw_frame(lines, cursor_on):
    image = Image.new("RGB", (980, 480), "#101418")
    draw = ImageDraw.Draw(image)
    title_font = load_font(30)
    body_font = load_font(22)
    small_font = load_font(18)

    draw.rounded_rectangle((24, 24, 956, 456), radius=14, fill="#151b21", outline="#2c3a45", width=2)
    draw.ellipse((46, 46, 62, 62), fill="#ff5f57")
    draw.ellipse((72, 46, 88, 62), fill="#febc2e")
    draw.ellipse((98, 46, 114, 62), fill="#28c840")
    draw.text((132, 40), "jarvis --type", font=small_font, fill="#9fb1c1")

    y = 104
    for index, line in enumerate(lines):
        color = "#d8e5ef"
        font = body_font
        if index == 0:
            color = "#79d0ff"
            font = title_font
        if line.startswith("You:"):
            color = "#a7f3d0"
        if line.startswith("Jarvis:"):
            color = "#f8d37a"
        draw.text((64, y), line, font=font, fill=color)
        y += 50 if line else 28

    if cursor_on:
        draw.rectangle((64, 398, 78, 426), fill="#d8e5ef")
    return image


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    images = []
    durations = []
    for lines in FRAMES:
        images.append(draw_frame(lines, True))
        durations.append(900)
        images.append(draw_frame(lines, False))
        durations.append(250)
    images[0].save(
        OUTPUT,
        save_all=True,
        append_images=images[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(f"Generated {OUTPUT}")


if __name__ == "__main__":
    main()

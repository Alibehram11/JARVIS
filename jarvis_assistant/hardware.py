import json
from urllib import request
from urllib.parse import urlencode

from .config import (
    HARDWARE_ADAPTER,
    HARDWARE_COMMANDS,
    HARDWARE_CONTROL_ENABLED,
    HARDWARE_DRY_RUN,
    HARDWARE_HTTP_BASE_URL,
    HARDWARE_HTTP_TIMEOUT_SECONDS,
    HARDWARE_SERIAL_BAUD,
    HARDWARE_SERIAL_PORT,
)


SAFE_HARDWARE_ACTIONS = {
    "room_light_on",
    "room_light_off",
    "room_fan_on",
    "room_fan_off",
    "room_scene",
}


def hardware_status():
    return (
        f"Hardware adapter: {HARDWARE_ADAPTER}, enabled={HARDWARE_CONTROL_ENABLED}, "
        f"dry_run={HARDWARE_DRY_RUN}"
    )


def send_hardware_action(action, scene=""):
    if action not in SAFE_HARDWARE_ACTIONS:
        return ""
    command = HARDWARE_COMMANDS.get(action, "")
    if not command:
        return "Hardware command is not configured for this action."
    if scene and action == "room_scene":
        command = f"{command}:{scene}"
    if not HARDWARE_CONTROL_ENABLED:
        return "Hardware control is disabled. I prepared the Arduino/ESP32 command scaffold only."
    if HARDWARE_DRY_RUN:
        return f"Hardware dry-run: would send `{command}` through `{HARDWARE_ADAPTER}`."
    if HARDWARE_ADAPTER == "serial":
        return send_serial(command)
    if HARDWARE_ADAPTER == "http":
        return send_http(command)
    return "Hardware adapter is not configured. Use `serial` for Arduino USB or `http` for ESP32 network control."


def send_serial(command):
    if not HARDWARE_SERIAL_PORT:
        return "Serial hardware port is not configured."
    try:
        import serial
    except ImportError:
        return "Serial hardware needs pyserial. Install it only if you plan to use Arduino USB control."
    try:
        with serial.Serial(HARDWARE_SERIAL_PORT, HARDWARE_SERIAL_BAUD, timeout=2) as device:
            device.write((command + "\n").encode("utf-8"))
        return f"Sent serial hardware command: {command}."
    except Exception as exc:
        return f"Serial hardware command failed: {exc}"


def send_http(command):
    if not HARDWARE_HTTP_BASE_URL:
        return "HTTP hardware base URL is not configured."
    url = HARDWARE_HTTP_BASE_URL.rstrip("/") + "/command?" + urlencode({"cmd": command})
    payload = json.dumps({"command": command}).encode("utf-8")
    try:
        req = request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        with request.urlopen(req, timeout=HARDWARE_HTTP_TIMEOUT_SECONDS) as response:
            status = response.status
        return f"Sent HTTP hardware command: {command} ({status})."
    except Exception as exc:
        return f"HTTP hardware command failed: {exc}"

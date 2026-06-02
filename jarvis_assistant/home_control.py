from .config import HOME_ASSISTANT_ENTITIES, HOME_CONTROL_ENABLED
from .hardware import send_hardware_action


ROOM_ACTIONS = {
    "room_light_on": ("light", "turn_on"),
    "room_light_off": ("light", "turn_off"),
    "room_fan_on": ("fan", "turn_on"),
    "room_fan_off": ("fan", "turn_off"),
}


def run_room_action(action, scene=""):
    if action == "room_scene":
        return send_hardware_action(action, scene) or "Room control is not configured yet. I prepared the command scaffold for future scenes."
    device = ROOM_ACTIONS.get(action)
    if not device:
        return ""
    hardware_result = send_hardware_action(action)
    if hardware_result:
        return hardware_result
    domain, service = device
    entity_id = HOME_ASSISTANT_ENTITIES.get(domain, "")
    if not HOME_CONTROL_ENABLED or not entity_id:
        return "Room control is not configured yet. I prepared this command for future smart room setup."
    return (
        "Room control is configured in the scaffold, but live device calls are disabled in this version "
        "until you explicitly enable the Home Assistant adapter."
    )


def is_room_action(action):
    return action in ROOM_ACTIONS or action == "room_scene"

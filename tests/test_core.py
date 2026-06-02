import unittest

from jarvis_assistant.actions import parse_action, rule_based_action
from jarvis_assistant.apps import clean_desktop_exec
from jarvis_assistant.hooks import emit_hook, hooks_report
from jarvis_assistant.hardware import send_hardware_action
from jarvis_assistant.privacy import privacy_report
from jarvis_assistant.text_utils import normalize_text


class CoreBehaviorTests(unittest.TestCase):
    def test_turkish_open_and_room_commands(self):
        self.assertEqual(rule_based_action("Chrome'u aç")["action"], "open_app")
        self.assertEqual(rule_based_action("Google da yapay zeka ara")["action"], "search_google")
        self.assertEqual(rule_based_action("ışığı aç")["action"], "room_light_on")
        self.assertEqual(rule_based_action("fanı kapat")["action"], "room_fan_off")

    def test_dangerous_commands_are_blocked(self):
        self.assertEqual(rule_based_action("delete my files")["action"], "blocked")
        self.assertEqual(rule_based_action("powershell script run")["action"], "blocked")

    def test_invalid_model_action_becomes_chat(self):
        self.assertEqual(parse_action("not json at all")["action"], "chat")
        self.assertEqual(parse_action('{"action":"unknown_tool"}')["action"], "chat")

    def test_privacy_report_passes_for_tracked_files(self):
        self.assertIn("Privacy check", privacy_report())

    def test_hooks_are_integrated(self):
        emit_hook("test_event", {"action": {"action": "chat"}})
        self.assertIn("test_event", hooks_report())

    def test_normalize_turkish_text(self):
        self.assertEqual(normalize_text("ışığı aç"), "isigi ac")

    def test_linux_desktop_exec_cleanup(self):
        self.assertEqual(clean_desktop_exec("firefox %u"), "firefox")
        self.assertEqual(clean_desktop_exec("env FOO=bar app %F"), "app")

    def test_hardware_control_is_disabled_by_default(self):
        self.assertIn("disabled", send_hardware_action("room_light_on").lower())


if __name__ == "__main__":
    unittest.main()

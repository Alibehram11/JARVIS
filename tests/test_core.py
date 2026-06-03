import unittest
from pathlib import Path

from jarvis_assistant.actions import parse_action, rule_based_action
from jarvis_assistant.apps import clean_desktop_exec
from jarvis_assistant.hooks import emit_hook, hooks_report
from jarvis_assistant.hardware import send_hardware_action
from jarvis_assistant.internet_data import parse_internet_request
from jarvis_assistant.privacy import privacy_report
from jarvis_assistant.openjarvis_features import handle_openjarvis_feature
from jarvis_assistant.skills import handle_skill
from jarvis_assistant.speech.stt_whisper import OfflineWhisperRecognizer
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

    def test_extra_skills_from_upstream_ideas(self):
        self.assertEqual(handle_skill("calculate 2+2*3"), "Result: 8")
        self.assertIn("6.214", handle_skill("convert 10 km to miles"))
        self.assertIn("77", handle_skill("25 c to f"))
        self.assertTrue(handle_skill("random number 1 10").startswith("Random number:"))
        self.assertTrue(handle_skill("random password 8").startswith("Generated password ->"))
        self.assertIn("BMI:", handle_skill("bmi 70 1.75"))
        self.assertIn("BMR estimate:", handle_skill("bmr male 25 180 75"))
        self.assertTrue(handle_skill("joke"))
        self.assertTrue(handle_skill("fact"))
        self.assertIn("Game scaffold", handle_skill("games"))
        self.assertIn("QR scaffold", handle_skill("qr https://example.com"))
        self.assertIn("System:", handle_skill("system summary"))

    def test_openjarvis_framework_features(self):
        commands = [
            "openjarvis features",
            "engine status",
            "engine catalog",
            "engine recommend",
            "model catalog",
            "model recommend",
            "agent profiles",
            "tool registry",
            "memory index",
            "memory search",
            "workflow list",
            "morning digest",
            "scheduled monitor",
            "api status",
            "sdk example",
            "telemetry",
            "cost estimate",
            "energy profile",
            "hardware profile",
            "offline readiness",
            "learning status",
            "trace status",
            "deployment guide",
            "quickstart plan",
            "local first report",
        ]
        for command in commands:
            self.assertTrue(handle_openjarvis_feature(command), command)

    def test_arduino_esp32_ino_exists(self):
        path = Path("hardware/arduino_esp32_lights/arduino_esp32_lights.ino")
        self.assertTrue(path.exists())
        self.assertIn("LIGHT_ON", path.read_text(encoding="utf-8"))

    def test_stt_status_mentions_fallback_when_model_missing(self):
        status = OfflineWhisperRecognizer().status()
        if "missing" in status:
            self.assertIn("fallback", status)

    def test_internet_news_and_weather_commands_are_detected(self):
        news = parse_internet_request("Turkiye ve Trump hakkindaki haberleri oku")
        self.assertEqual(news.kind, "news")
        self.assertEqual(news.query, "turkiye trump")
        weather = parse_internet_request("hava durumum")
        self.assertEqual(weather.kind, "weather")
        self.assertTrue(weather.location)


if __name__ == "__main__":
    unittest.main()

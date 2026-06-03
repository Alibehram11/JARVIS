# JARVIS Local Desktop Assistant

JARVIS is a local-first desktop assistant for voice and typed commands on Windows and Linux. It uses LM Studio on `localhost` for chat and intent routing, keeps user-controlled memory local, and routes commands through explicit Python actions instead of executing raw AI-generated shell text.

![JARVIS terminal demo](assets/demo.gif)

## Why It Exists

The project explores a practical desktop assistant that can understand Turkish and English commands while keeping risky actions under control. The goal is not only to chat, but to safely help with everyday local tasks such as opening apps, searching the web, checking diagnostics, and remembering explicit notes.

## Core Features

- Voice mode and type mode from the terminal.
- LM Studio integration through `http://localhost:1234/v1`.
- Turkish answers by default, with Turkish and English command aliases.
- Local STT path with `faster-whisper`; models are never downloaded automatically at startup.
- Cloud STT fallback can keep voice mode working when the local Whisper model is missing.
- TTS provider options: Edge Neural voice, Piper, or Windows system voice.
- Wake phrase support for `hey jarvis` / `jarvis`.
- VAD check, silence handling, recognition candidates, and echo filtering.
- Explicit memory commands with simple sensitive-value redaction.
- `/diagnostics` for LM Studio, STT, TTS, wake phrase, and app index status.
- `privacy check` to scan tracked files for local-only files and obvious secret values.
- `tracked files` to show exactly what Git is tracking before publishing.
- Smart-room command scaffold for future light, fan, and scene control without live device calls.
- Hardware scaffold for future wired Arduino or local-network ESP32 light/fan control.
- Cross-platform app discovery for Windows shortcuts and Linux `.desktop` files.
- Integrated action hooks for future plugins, permissions, and device adapters.
- User-triggered internet reading for Google News RSS and wttr.in weather, with no API key required.
- Extra safe skills inspired by sukeesh/Jarvis: calculator, conversions, random generators, BMI/BMR, jokes, facts, games, QR scaffold, system summary, live news/weather, market scaffolds, and skill catalogs.
- OpenJarvis-inspired framework commands: engine catalog/status, model catalog/recommendations, agent profiles, workflow scaffolds, local API scaffold, telemetry, traces, learning status, and offline-readiness reports.

## Safety Model

JARVIS separates understanding from action. The AI can classify intent, but the application only performs actions that are implemented in its own command handlers.

Allowed action types include:

- opening known apps
- opening websites
- starting Google searches
- opening visible windows
- opening CMD
- showing diagnostics and help

Blocked action types include:

- install, uninstall, update, or download actions
- delete, edit, modify, registry, PowerShell, and script execution
- screenshots, recordings, and email actions
- arbitrary shell text returned by the model

Smart-room commands such as `isigi ac` are parsed, but they only return a setup message until a real adapter is explicitly configured.

Hardware control is also disabled by default. JARVIS can prepare commands for wired Arduino serial control or ESP32 HTTP control, but it stays in dry-run mode unless you explicitly enable it in local config.

## Architecture

```text
user voice/type input
        |
        v
speech recognition / text input
        |
        v
LM Studio local chat + intent routing
        |
        v
strict Python command router
        |
        v
approved local action or blocked safety response
```

Local files such as config, models, voices, memory, and app indexes are intentionally ignored by git.

## Hardware Control

JARVIS is ready for future room hardware without sending live commands by default:

- wired Arduino/ESP32 over serial
- ESP32 or another microcontroller over local HTTP
- allowlisted commands only: light on/off, fan on/off, scenes

See [docs/HARDWARE.md](docs/HARDWARE.md).

Arduino/ESP32 starter sketch:

```text
hardware/arduino_esp32_lights/arduino_esp32_lights.ino
```

## Extra Skills

Safe helper skills run locally before AI routing:

- `calculate 2+2*3`
- `convert 10 km to miles`
- `random number 1 10`
- `random password 16`
- `choose tea, coffee, water`
- `bmi 70 1.75`
- `bmr male 25 180 75`
- `joke`, `fact`, `bored`
- `games`
- `qr https://example.com`
- `system summary`
- `Turkiye ve Trump hakkindaki haberleri oku`
- `weather Istanbul`
- `hava durumum`
- `stock AAPL`, `crypto BTC`
- `skills`, `commands`

See [docs/UPSTREAM_COMPARISON.md](docs/UPSTREAM_COMPARISON.md) for what was added from `sukeesh/Jarvis` ideas and what was intentionally skipped for privacy/safety.

## OpenJarvis-Inspired Framework Commands

- `openjarvis features`
- `engine status`
- `engine catalog`
- `engine recommend`
- `model catalog`
- `model recommend`
- `agent profiles`
- `tool registry`
- `memory index`
- `memory search`
- `workflow list`
- `morning digest`
- `scheduled monitor`
- `api status`
- `sdk example`
- `telemetry`
- `cost estimate`
- `energy profile`
- `hardware profile`
- `offline readiness`
- `learning status`
- `trace status`
- `deployment guide`
- `quickstart plan`
- `local first report`

## Requirements

- Windows or Linux
- Python 3.10+
- LM Studio with a local model loaded
- Optional: local faster-whisper model for offline STT
- Optional: Piper executable and Turkish voice model for offline TTS

## Setup

Install Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Copy the example config:

```powershell
copy jarvis_config.example.json jarvis_config.json
```

Start LM Studio, load a local model such as `google/gemma-3-4b`, and start the local server at:

```text
http://localhost:1234/v1
```

For offline speech recognition, place a faster-whisper model at the path configured in `jarvis_config.json`, for example:

```text
models/faster-whisper-small
```

If the local model is missing, `allow_cloud_stt_fallback` can use SpeechRecognition's Google recognizer so voice mode still works. Set it to `false` in `jarvis_config.json` for strict offline-only speech.

For Piper TTS, place the executable and Turkish voice files at the configured paths, for example:

```text
tools/piper/piper.exe
voices/tr_TR-fahrettin-medium.onnx
voices/tr_TR-fahrettin-medium.onnx.json
```

## Run

Voice mode:

```powershell
python .\jarvis.py
```

Type mode:

```powershell
python .\jarvis.py --type
```

Or double-click:

```text
start_jarvis_agent.bat
```

## Useful Commands

- `developer mode` - show prompts, raw AI outputs, and token usage when available.
- `normal mode` - hide developer details.
- `remember that ...` or `hatirla ...` - save an explicit memory note.
- `clear memory` - clear saved notes.
- `/apps chrome` - list matching indexed apps in type mode.
- `/diagnostics` - show local system status.
- `/voice test` - test voice output.
- `mute voice` - stop spoken responses and keep terminal responses.
- `unmute voice` - turn speech back on.
- `repeat` or `tekrar et` - repeat the last response.
- `privacy check` - check tracked files before pushing.
- `tracked files` - show files currently tracked by Git.
- `hooks` - show recent action hook events.
- `skills` - show safe helper skills.
- `commands` - show the command catalog.

## Tests

```powershell
python -B -m unittest discover -s tests
```

## Privacy Before Publishing

```powershell
python .\jarvis.py --type
```

Then run:

```text
privacy check
tracked files
```

See [docs/PRIVACY.md](docs/PRIVACY.md).

## Suggested Demo Checklist

Before recording a demo GIF or video, run:

```powershell
python .\jarvis.py --type
```

Then show:

- `/diagnostics`
- a Turkish command such as `chrome ac`
- a safe blocked command such as `dosyalari sil`
- `privacy check`
- a memory command and `clear memory`

## Project Status

This is an active local assistant prototype. The strongest parts today are local LM Studio routing, bilingual command handling, diagnostics, privacy checks, explicit safety blocks, Linux/Windows app discovery, hooks, and hardware-control scaffolding.

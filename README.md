# JARVIS Local Desktop Assistant

Local-first desktop assistant with safe command routing, voice/type modes, and robotics hardware scaffolds.

![JARVIS terminal demo](assets/demo.gif)

## Problem

Desktop assistants are useful for automation, but they become risky when an AI model can execute raw shell commands or send private context to external services without clear user control.

## Solution

JARVIS separates understanding from action. LM Studio can help classify intent, but local Python handlers decide what the app is allowed to do. The project focuses on safe desktop automation, Turkish/English command handling, diagnostics, privacy checks, and future robotics hardware control.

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
- Hardware scaffold for future wired Arduino or local-network ESP32 light/fan control.
- User-triggered internet reading for Google News RSS and wttr.in weather, with no API key required.
- Safe helper skills: calculator, conversions, random generators, BMI/BMR, jokes, facts, games, QR scaffold, system summary, skill catalog, and command catalog.

## Safety Model

The AI can classify intent, but the application only performs actions implemented in explicit local command handlers.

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

Hardware control is disabled by default. JARVIS can prepare commands for wired Arduino serial control or ESP32 HTTP control, but it stays in dry-run mode unless explicitly enabled in local config.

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

Local files such as config, models, voices, memory, and app indexes are intentionally ignored by Git.

## Robotics / Hardware Control

JARVIS is ready for future room hardware without sending live commands by default:

- wired Arduino/ESP32 over serial
- ESP32 or another microcontroller over local HTTP
- allowlisted commands only: light on/off, fan on/off, scenes

See [docs/HARDWARE.md](docs/HARDWARE.md).

Arduino/ESP32 starter sketch:

```text
hardware/arduino_esp32_lights/arduino_esp32_lights.ino
```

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

For strict offline speech, set `allow_cloud_stt_fallback` to `false` in `jarvis_config.json`.

## Run

Voice mode:

```powershell
python .\jarvis.py
```

Type mode:

```powershell
python .\jarvis.py --type
```

## Verification

Run tests:

```powershell
python -B -m unittest discover -s tests
```

Before publishing, run type mode and check:

```text
privacy check
tracked files
/diagnostics
```

## Demo / Evidence

- Terminal demo GIF: `assets/demo.gif`
- Privacy notes: `docs/PRIVACY.md`
- Hardware notes: `docs/HARDWARE.md`
- Test suite: `tests/`
- Roadmap issue: tracked in GitHub Issues

## Useful Commands

- `developer mode`
- `normal mode`
- `remember that ...` or `hatirla ...`
- `clear memory`
- `/apps chrome`
- `/diagnostics`
- `/voice test`
- `mute voice`
- `unmute voice`
- `repeat` or `tekrar et`
- `privacy check`
- `tracked files`
- `hooks`
- `skills`
- `commands`

## Roadmap

- Package the assistant into a cleaner local desktop release.
- Add a short video demo that shows diagnostics, safety blocks, and hardware dry-run.
- Add more tests for command routing and privacy checks.
- Keep hardware adapters disabled by default and require explicit local configuration.

## Status

Active local assistant prototype. Strongest portfolio signals are safe command routing, privacy-aware local automation, diagnostics, tests, demo GIF, and robotics hardware scaffolding.

# Jarvis Local Desktop Assistant

Jarvis is a Windows terminal voice assistant. It uses LM Studio on `localhost` for chat and intent routing, and it is prepared for fully offline Turkish speech with faster-whisper and Piper.

## Features

- Terminal-first assistant with voice mode and type mode.
- Turkish and English command understanding; Turkish answers by default.
- Offline STT path with `faster-whisper` and no automatic model download.
- High-quality Turkish TTS with Edge Neural voice; Piper and Windows system TTS stay as fallbacks.
- Wake phrase setting for `hey jarvis` / `jarvis`.
- Continuous listening without spoken errors on silence.
- Basic VAD check to skip empty audio.
- Echo filter so Jarvis ignores its own recent spoken output.
- Three recognition candidates with confidence scores.
- Turkish and English aliases for open, search, close, help, memory, and room commands.
- Strict structured action router; the AI never runs shell text.
- Short chat context for follow-up questions.
- Explicit memory only with simple sensitive-value redaction.
- `/diagnostics` for LM Studio, STT, TTS, wake, and app index status.
- `/voice test` for quick speech output checking.
- `mute voice` / `unmute voice` to silence or restore spoken responses without leaving Jarvis.
- `repeat` / `tekrar et` to repeat the last Jarvis response.
- `privacy check` to scan tracked files for local-only files and obvious secret values.
- `tracked files` to list exactly what Git is tracking.
- Smart-room scaffold for future light/fan/scene control without live device calls.

## Safety

Jarvis can open apps, websites, Google searches, visible windows, and CMD. It blocks install, uninstall, delete, update, download, edit, modify, registry, PowerShell, scripts, screenshots, recordings, and email actions.

Smart-room commands like `ışığı aç` are parsed now, but they only return a setup message until you explicitly configure a future adapter.

## Turkish Voice Setup

For the clearest Turkish voice, Jarvis uses `edge-tts` with `tr-TR-AhmetNeural` by default. This sounds much better than the Windows system voice, but it needs internet while speaking.

For a fully offline voice later, put Piper and a Turkish voice model in the paths below. Jarvis does not download speech models at startup.

1. Install Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

2. Put a local faster-whisper model here, or change the path in `jarvis_config.json`:

```text
models/faster-whisper-small
```

3. Put Piper here:

```text
tools/piper/piper.exe
```

4. Put a Turkish Piper voice here, or change the paths in `jarvis_config.json`:

```text
voices/tr_TR-fahrettin-medium.onnx
voices/tr_TR-fahrettin-medium.onnx.json
```

Copy `jarvis_config.example.json` to `jarvis_config.json` for local settings. Set `tts_provider` to `edge`, `piper`, or `system`. `jarvis_config.json`, models, voices, memory, and app indexes are ignored by git.

## LM Studio Setup

1. Start LM Studio.
2. Load `google/gemma-3-4b`.
3. Start the local server at:

```text
http://localhost:1234/v1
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
- `remember that ...` or `hatırla ...` - save an explicit memory note.
- `clear memory` - clear saved notes.
- `/apps chrome` - list matching indexed apps in type mode.
- `/diagnostics` - show local system status.
- `/voice test` - test voice output.
- `mute voice` - stop speaking and keep terminal responses.
- `unmute voice` - turn speech back on.
- `repeat` or `tekrar et` - repeat the last response.
- `privacy check` - check whether tracked files look safe before pushing.
- `tracked files` - show the files currently tracked by Git.

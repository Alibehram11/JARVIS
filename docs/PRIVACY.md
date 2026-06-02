# Privacy And Publishing Protocol

Before pushing code, run:

```powershell
python .\jarvis.py --type
```

Then type:

```text
privacy check
tracked files
```

Local-only files must stay out of Git:

- `jarvis_config.json`
- `jarvis_memory.json`
- `jarvis_app_index.json`
- `jarvis_memory_backup_*.json`
- `models/`
- `voices/`
- `tools/piper/`
- `yedek/`
- `__pycache__/`

The repo should contain source code, docs, tests, and safe example config only.

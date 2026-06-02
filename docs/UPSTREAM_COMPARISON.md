# Upstream Feature Comparison

Inspired by [`sukeesh/Jarvis`](https://github.com/sukeesh/Jarvis), this project added a safer local-first version of several useful assistant features.

## Added

- Safe calculator: `calculate 2+2`
- Unit conversions: `convert 10 km to miles`
- Random number generator: `random number 1 10`
- Random password generator: `random password 16`
- Random choice helper: `choose tea, coffee, water`
- BMI helper: `bmi 70 1.75`
- BMR helper: `bmr male 25 180 75`
- Jokes: `joke`
- Facts: `fact`
- Bored/activity suggestions: `bored`
- Game scaffold: `games`
- QR scaffold: `qr https://example.com`
- System summary: `system summary`
- Weather scaffold: `weather Istanbul`
- Market scaffold: `stock AAPL`, `crypto BTC`
- Skill/plugin catalog: `skills`, `commands`

## Deliberately Not Added

These were skipped or left as scaffolds because they have higher privacy or safety risk:

- Screenshots and camera actions.
- File management or file organization.
- Image upload/editing services.
- PDF/webpage conversion that sends URLs or files elsewhere.
- Network scans, IP lookups, and speed tests.
- Live weather, stock, or crypto APIs without explicit user configuration.

## Where This Project Is Safer

- AI output is never executed as shell text.
- Local memory, app index, and config are ignored by Git.
- `privacy check` and `tracked files` can be run before publishing.
- Hardware control is disabled and dry-run by default.
- Network/API features are scaffolds until explicitly configured.

## OpenJarvis-Inspired Additions

Inspired by [`open-jarvis/OpenJarvis`](https://github.com/open-jarvis/OpenJarvis), this project also added local-first framework commands:

- Engine status/catalog/recommendation.
- Model catalog/recommendation.
- Agent profile scaffolds.
- Tool registry.
- Memory index/search scaffolds.
- Workflow list, morning digest, and scheduled monitor scaffolds.
- Local API status scaffold.
- Python SDK example.
- Local telemetry, cost, and energy profile scaffolds.
- Hardware profile and offline readiness reports.
- Learning and trace status scaffolds.
- Deployment and quickstart guides.
- Local-first report.

These are intentionally command-level scaffolds unless explicitly configured. They give JARVIS the architecture direction of OpenJarvis without silently starting daemons, indexing files, writing traces, or sending data to cloud services.

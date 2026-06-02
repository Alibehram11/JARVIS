from dataclasses import dataclass

from .config import OPENAI_BASE_URL, OPENAI_MODEL
from .hardware import hardware_status
from .platform_utils import current_platform
from .text_utils import normalize_text


@dataclass(frozen=True)
class OpenJarvisFeature:
    name: str
    command: str
    description: str


FEATURES = [
    OpenJarvisFeature("engine_status", "engine status", "Show the current local inference endpoint."),
    OpenJarvisFeature("engine_catalog", "engine catalog", "List supported future engine backends."),
    OpenJarvisFeature("engine_recommend", "engine recommend", "Recommend a safe local engine path."),
    OpenJarvisFeature("model_catalog", "model catalog", "List known local model families."),
    OpenJarvisFeature("model_recommend", "model recommend", "Recommend model classes by hardware profile."),
    OpenJarvisFeature("agent_profiles", "agent profiles", "List built-in agent profile scaffolds."),
    OpenJarvisFeature("tool_registry", "tool registry", "List tool categories available in JARVIS."),
    OpenJarvisFeature("memory_index", "memory index", "Explain local document indexing scaffold."),
    OpenJarvisFeature("memory_search", "memory search", "Explain local memory search scaffold."),
    OpenJarvisFeature("workflow_list", "workflow list", "List scheduled workflow scaffolds."),
    OpenJarvisFeature("morning_digest", "morning digest", "Show morning digest workflow scaffold."),
    OpenJarvisFeature("scheduled_monitor", "scheduled monitor", "Show scheduled monitor scaffold."),
    OpenJarvisFeature("api_status", "api status", "Show local API scaffold status."),
    OpenJarvisFeature("sdk_example", "sdk example", "Show a tiny Python SDK usage idea."),
    OpenJarvisFeature("telemetry", "telemetry", "Show latency/cost/energy telemetry scaffold."),
    OpenJarvisFeature("cost_estimate", "cost estimate", "Estimate current local model cost mode."),
    OpenJarvisFeature("energy_profile", "energy profile", "Show energy tracking scaffold."),
    OpenJarvisFeature("hardware_profile", "hardware profile", "Show hardware-aware assistant readiness."),
    OpenJarvisFeature("offline_readiness", "offline readiness", "Show what can run offline today."),
    OpenJarvisFeature("learning_status", "learning status", "Show local learning/traces scaffold."),
    OpenJarvisFeature("trace_status", "trace status", "Show trace capture privacy status."),
    OpenJarvisFeature("deployment_guide", "deployment guide", "Show service deployment suggestions."),
    OpenJarvisFeature("quickstart_plan", "quickstart plan", "Show a clean local setup sequence."),
    OpenJarvisFeature("local_first_report", "local first report", "Summarize local-first posture."),
]

ENGINE_BACKENDS = [
    "LM Studio",
    "Ollama scaffold",
    "llama.cpp scaffold",
    "vLLM scaffold",
    "SGLang scaffold",
    "LiteLLM scaffold",
    "OpenAI-compatible localhost endpoint",
]

MODEL_FAMILIES = [
    "Gemma 3",
    "Llama",
    "Mistral",
    "Qwen",
    "Phi",
    "TinyLlama",
]

AGENT_PROFILES = [
    "simple_chat",
    "desktop_operator",
    "research_digest",
    "code_helper",
    "scheduled_monitor",
    "hardware_room_assistant",
    "privacy_guard",
]

TOOLS = [
    "app launcher",
    "web opener",
    "Google search",
    "calculator",
    "unit converter",
    "privacy scanner",
    "hardware scaffold",
    "hooks",
    "safe skills",
]


def openjarvis_report():
    lines = ["OpenJarvis-inspired features:"]
    for feature in FEATURES:
        lines.append(f"- {feature.command}: {feature.description}")
    return "\n".join(lines)


def handle_openjarvis_feature(text):
    cleaned = normalize_text(text)
    if cleaned in {"openjarvis", "openjarvis features", "framework features"}:
        return openjarvis_report()
    if cleaned in {"engine status", "backend status", "inference status"}:
        return f"Engine status: using OpenAI-compatible local endpoint {OPENAI_BASE_URL} with model {OPENAI_MODEL}."
    if cleaned in {"engine catalog", "engines", "backends"}:
        return "Engine catalog: " + ", ".join(ENGINE_BACKENDS) + "."
    if cleaned in {"engine recommend", "recommend engine"}:
        return "Recommended engine: keep LM Studio now; add Ollama only if you want a second local backend."
    if cleaned in {"model catalog", "models", "model list"}:
        return "Model catalog: " + ", ".join(MODEL_FAMILIES) + "."
    if cleaned in {"model recommend", "recommend model"}:
        return "Model recommendation: small/4B models for speed, 7B-9B for quality, local quantized models for privacy."
    if cleaned in {"agent profiles", "agents", "agent list"}:
        return "Agent profile scaffolds: " + ", ".join(AGENT_PROFILES) + "."
    if cleaned in {"tool registry", "tools", "tool list"}:
        return "Tool registry: " + ", ".join(TOOLS) + "."
    if cleaned.startswith("memory index"):
        return "Memory index scaffold: point it at a local docs folder later; JARVIS will not index files until explicitly configured."
    if cleaned.startswith("memory search"):
        return "Memory search scaffold: local document retrieval is planned; no files are searched or uploaded right now."
    if cleaned in {"workflow list", "workflows", "scheduled workflows"}:
        return "Workflow scaffolds: morning digest, scheduled monitor, privacy audit, app index refresh, hardware heartbeat."
    if cleaned in {"morning digest", "daily digest"}:
        return "Morning digest scaffold: summarize diagnostics, privacy status, reminders, and selected local notes at a configured time."
    if cleaned in {"scheduled monitor", "monitor workflow"}:
        return "Scheduled monitor scaffold: watch only configured local signals; no background action is enabled by default."
    if cleaned in {"api status", "serve status", "local api"}:
        return "Local API scaffold: not running. Future mode can expose a localhost-only API after explicit approval."
    if cleaned in {"sdk example", "python sdk example"}:
        return "SDK idea: from jarvis_assistant.actions import handle_user_text; print(handle_user_text('diagnostics'))"
    if cleaned in {"telemetry", "telemetry status"}:
        return "Telemetry scaffold: local-only latency/cost counters planned; no analytics are sent."
    if cleaned in {"cost estimate", "cost status"}:
        return "Cost estimate: local LM Studio calls are treated as $0 API cost; power usage is not measured yet."
    if cleaned in {"energy profile", "energy status"}:
        return "Energy profile scaffold: GPU/CPU watt tracking can be added later with local sensors only."
    if cleaned in {"hardware profile", "hardware aware", "hardware status"}:
        return "Hardware profile: " + hardware_status()
    if cleaned in {"offline readiness", "offline status"}:
        return "Offline readiness: command routing, privacy checks, app index, skills, and hardware dry-run work locally; Edge TTS and Google search need network."
    if cleaned in {"learning status", "learning loop"}:
        return "Learning scaffold: disabled. Future traces stay local and require opt-in before storage."
    if cleaned in {"trace status", "traces"}:
        return "Trace status: disabled. No interaction traces are being written by default."
    if cleaned in {"deployment guide", "service guide"}:
        return "Deployment guide: run manually now; future options are Windows Task Scheduler, Linux systemd user service, or launchd on macOS."
    if cleaned in {"quickstart plan", "quickstart"}:
        return "Quickstart: install requirements, start LM Studio, run `python jarvis.py --type`, then try diagnostics and privacy check."
    if cleaned in {"local first report", "local first"}:
        return "Local-first report: memory/config/app index stay local and ignored by Git; cloud/network features remain optional or scaffolded."
    return ""

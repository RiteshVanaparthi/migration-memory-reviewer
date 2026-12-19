from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    hindsight_api_url: str
    hindsight_api_key: str
    hindsight_bank_id: str
    groq_api_key: str
    groq_model: str


def settings() -> Settings:
    return Settings(
        hindsight_api_url=os.getenv("HINDSIGHT_API_URL", "https://api.hindsight.ai").rstrip("/"),
        hindsight_api_key=os.getenv("HINDSIGHT_API_KEY", "").strip(),
        hindsight_bank_id=os.getenv("HINDSIGHT_BANK_ID", "schema-review-demo").strip(),
        groq_api_key=os.getenv("GROQ_API_KEY", "").strip(),
        groq_model=os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b").strip(),
    )


def band_agent_id(name: str, config_path: str | Path = "agent_config.yaml") -> str:
    path = Path(config_path)
    if not path.exists():
        raise RuntimeError(
            "Missing agent_config.yaml. Copy agent_config.yaml.example to "
            "agent_config.yaml and add the two Band agent IDs and API keys."
        )
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    agent = data.get(name) or {}
    agent_id = str(agent.get("agent_id", "")).strip()
    if not agent_id or agent_id.startswith("replace-"):
        raise RuntimeError(f"Set a real agent_id for '{name}' in {path}.")
    return agent_id


def require_hindsight(settings_value: Settings) -> None:
    if not settings_value.hindsight_api_key:
        raise RuntimeError("Set HINDSIGHT_API_KEY in .env before using Hindsight Cloud.")


def require_groq(settings_value: Settings) -> None:
    if not settings_value.groq_api_key:
        raise RuntimeError("Set GROQ_API_KEY in .env before requesting an AI review.")

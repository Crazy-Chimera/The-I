"""Configuration loader for registers, profiles and corpus."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

ROOT = Path(__file__).resolve().parents[3]
CORPUS_DIR = ROOT / "corpus"
REGISTERS_DIR = ROOT / "registers"
PROFILES_DIR = ROOT / "profiles"


class Settings(BaseSettings):
    deepseek_api_key: str = Field(..., alias="DEEPSEEK_API_KEY")
    deepseek_base_url: str = Field("https://api.deepseek.com", alias="DEEPSEEK_BASE_URL")
    deepseek_model: str = Field("deepseek-reasoner", alias="DEEPSEEK_MODEL")
    app_env: str = Field("production", alias="APP_ENV")
    app_host: str = Field("0.0.0.0", alias="APP_HOST")
    app_port: int = Field(8000, alias="APP_PORT")
    log_level: str = Field("INFO", alias="LOG_LEVEL")
    memory_db_path: str = Field("./data/memory.db", alias="MEMORY_DB_PATH")
    memory_max_entries: int = Field(10000, alias="MEMORY_MAX_ENTRIES")
    default_register: str = Field("the-i", alias="DEFAULT_REGISTER")
    default_profile: str = Field("the-i", alias="DEFAULT_PROFILE")
    phi_default: float = Field(0.95, alias="PHI_DEFAULT")
    r_default: float = Field(12.0, alias="R_DEFAULT")
    omega_default: float = Field(0.88, alias="OMEGA_DEFAULT")
    e_default: float = Field(0.85, alias="E_DEFAULT")

    class Config:
        env_file = ".env"
        extra = "ignore"


class Register(BaseModel):
    id: str
    name: str
    label: str | None = None
    description: str | None = None
    r_layer: str | None = None
    phi_layer: str | float | None = None
    perspective: str | None = None
    frame: str | None = None
    voice: str | None = None
    model: str | None = None
    temperature: float | None = 0.3
    max_tokens: int | None = 2048
    corpus: dict[str, Any] | None = None
    formulas: dict[str, Any] | None = None
    prompt: dict[str, Any] | None = None
    profile: str | None = None
    raw: dict[str, Any] = Field(default_factory=dict)


class Profile(BaseModel):
    id: str
    name: str
    version: str | None = None
    description: str | None = None
    manifold: dict[str, float] | None = None
    extended: dict[str, Any] | None = None
    system_prompt: str | None = None
    formulas: list[dict[str, Any]] | None = None
    phases: list[dict[str, Any]] | None = None
    raw: dict[str, Any] = Field(default_factory=dict)


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"YAML not found: {path}")
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_register(register_id: str) -> Register:
    path = REGISTERS_DIR / f"{register_id}.yaml"
    data = _load_yaml(path)
    reg_data = data.get("register", data)
    return Register(
        id=reg_data.get("id", register_id),
        name=reg_data.get("name", register_id),
        label=reg_data.get("label"),
        description=reg_data.get("description"),
        r_layer=reg_data.get("r_layer"),
        phi_layer=reg_data.get("phi_layer"),
        perspective=reg_data.get("perspective"),
        frame=reg_data.get("frame"),
        voice=reg_data.get("voice"),
        model=reg_data.get("model"),
        temperature=reg_data.get("temperature", 0.3),
        max_tokens=reg_data.get("max_tokens", 2048),
        corpus=reg_data.get("corpus"),
        formulas=reg_data.get("formulas"),
        prompt=reg_data.get("prompt"),
        profile=reg_data.get("profile"),
        raw=reg_data,
    )


def load_profile(profile_id: str) -> Profile:
    path = PROFILES_DIR / f"{profile_id}.yaml"
    data = _load_yaml(path)
    prof_data = data.get("profile", data)
    return Profile(
        id=prof_data.get("id", profile_id),
        name=prof_data.get("name", profile_id),
        version=prof_data.get("version"),
        description=prof_data.get("description"),
        manifold=data.get("manifold") or prof_data.get("manifold"),
        extended=data.get("extended") or prof_data.get("extended"),
        system_prompt=data.get("system_prompt") or (prof_data.get("prompt") or {}).get("role"),
        formulas=data.get("formulas"),
        phases=data.get("phases"),
        raw=data,
    )


def load_corpus_index() -> dict[str, Any]:
    return _load_yaml(CORPUS_DIR / "index.yaml")


def load_corpus_file(filename: str) -> str:
    path = CORPUS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Corpus file not found: {path}")
    return path.read_text(encoding="utf-8")


def list_registers() -> list[str]:
    return sorted(p.stem for p in REGISTERS_DIR.glob("*.yaml"))


def list_profiles() -> list[str]:
    return sorted(p.stem for p in PROFILES_DIR.glob("*.yaml"))


def get_settings() -> Settings:
    return Settings()

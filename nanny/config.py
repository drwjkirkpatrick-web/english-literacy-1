#!/usr/bin/env python3
"""Configuration Manager
Unified YAML/JSON config for all english-literacy-1 components.

Usage:
    from nanny.config import Config
    cfg = Config.load()
    print(cfg.model)  # "qwen2.5:3b"
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional

DEFAULT_CONFIG_PATH = Path.home() / ".config" / "english-literacy" / "config.json"


@dataclass
class ModelConfig:
    name: str = "qwen2.5:3b"
    host: str = "localhost"
    port: int = 11434
    temperature: float = 0.0
    num_ctx: int = 4096
    timeout: int = 120
    max_retries: int = 3


@dataclass
class TTSConfig:
    engine: str = "espeak"  # piper or espeak
    piper_model: str = ""
    piper_exe: str = "piper"
    espeak_exe: str = "espeak-ng"
    speed: float = 1.0


@dataclass
class ScaffoldingConfig:
    error_tolerance: int = 2
    fatigue_tolerance: int = 2
    break_duration_seconds: int = 30
    promotion_accuracy: float = 0.80
    promotion_min_attempts: int = 10
    max_session_attempts: int = 30


@dataclass
class EvalConfig:
    enabled: bool = True
    auto_review: bool = False
    max_review_iterations: int = 3
    min_score_threshold: float = 0.60


@dataclass
class Config:
    """Root configuration object."""
    model: ModelConfig = field(default_factory=ModelConfig)
    tts: TTSConfig = field(default_factory=TTSConfig)
    scaffolding: ScaffoldingConfig = field(default_factory=ScaffoldingConfig)
    eval: EvalConfig = field(default_factory=EvalConfig)
    data_dir: str = str(Path.home() / ".local" / "share" / "english-literacy")
    log_level: str = "INFO"
    log_file: Optional[str] = None

    @classmethod
    def load(cls, path: Optional[str] = None) -> "Config":
        """Load config from file, or return defaults if not found."""
        config_path = Path(path) if path else DEFAULT_CONFIG_PATH
        if config_path.exists():
            with open(config_path) as f:
                data = json.load(f)
            return cls._from_dict(data)
        return cls()

    @classmethod
    def _from_dict(cls, data: dict) -> "Config":
        """Create Config from nested dict."""
        return cls(
            model=ModelConfig(**data.get("model", {})),
            tts=TTSConfig(**data.get("tts", {})),
            scaffolding=ScaffoldingConfig(**data.get("scaffolding", {})),
            eval=EvalConfig(**data.get("eval", {})),
            data_dir=data.get("data_dir", str(Path.home() / ".local" / "share" / "english-literacy")),
            log_level=data.get("log_level", "INFO"),
            log_file=data.get("log_file"),
        )

    def save(self, path: Optional[str] = None):
        """Save config to file."""
        config_path = Path(path) if path else DEFAULT_CONFIG_PATH
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, "w") as f:
            json.dump(asdict(self), f, indent=2)

    @property
    def db_path(self) -> str:
        return os.path.join(self.data_dir, "phrases.db")

    @property
    def tracker_db_path(self) -> str:
        return os.path.join(self.data_dir, "progress.db")


def create_default_config(path: Optional[str] = None):
    """Create a default config file with annotations."""
    cfg = Config()
    cfg.save(path)
    print(f"Default config written to: {path or DEFAULT_CONFIG_PATH}")
    return cfg


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Configuration Manager")
    parser.add_argument("--init", action="store_true", help="Create default config")
    parser.add_argument("--path", type=str, help="Config file path")
    parser.add_argument("--show", action="store_true", help="Show current config")
    parser.add_argument("--set", type=str, help="Set a key (e.g., model.name=qwen2.5:3b)")
    args = parser.parse_args()

    if args.init:
        create_default_config(args.path)
    elif args.show:
        cfg = Config.load(args.path)
        print(json.dumps(asdict(cfg), indent=2))
    elif args.set:
        cfg = Config.load(args.path)
        key_path, value = args.set.split("=", 1)
        parts = key_path.split(".")
        obj = cfg
        for part in parts[:-1]:
            obj = getattr(obj, part)
        # Simple type inference
        target = getattr(obj, parts[-1])
        if isinstance(target, bool):
            value = value.lower() in ("true", "1", "yes")
        elif isinstance(target, int):
            value = int(value)
        elif isinstance(target, float):
            value = float(value)
        setattr(obj, parts[-1], value)
        cfg.save(args.path)
        print(f"Set {key_path} = {value}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

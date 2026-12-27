from __future__ import annotations

from pathlib import Path

import yaml

from umuannotator.config.paths import PathResolver


def load_config(path: str | Path) -> dict:
    with Path(path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_config_with_resolver(
    path: str | Path,
) -> tuple[dict, PathResolver]:
    """Load a configuration and its filesystem path resolver."""
    config = load_config(path)

    resolver = PathResolver.from_config(
        config=config,
        config_path=path,
    )

    return config, resolver
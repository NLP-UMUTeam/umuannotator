from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from umuannotator.config.loader import (
    load_config_with_resolver,
)
from umuannotator.config.paths import PathResolver

@dataclass(frozen=True)
class ServerConfiguration:
    """A discovered annotation configuration and its resources."""

    id: str
    path: Path
    config: dict
    resolver: PathResolver

def discover_configurations(
    config_dir: str | Path = "configs",
) -> dict[str, ServerConfiguration]:
    """Discover server-enabled YAML configurations."""
    directory = Path(config_dir).resolve()

    if not directory.is_dir():
        raise FileNotFoundError(
            f"Configuration directory not found: {directory}"
        )

    configurations = {}

    for path in sorted(directory.iterdir()):
        if not path.is_file():
            continue

        if path.suffix.lower() not in {".yml", ".yaml"}:
            continue

        config, resolver = load_config_with_resolver(path)

        if not config.get("server", {}).get("enabled", True):
            continue

        config_id = path.stem

        if config_id in configurations:
            raise ValueError(
                f"Duplicate configuration id: {config_id}"
            )

        configurations[config_id] = ServerConfiguration(
            id=config_id,
            path=path,
            config=config,
            resolver=resolver,
        )

    return configurations


def describe_configuration(
    configuration: ServerConfiguration,
) -> dict:
    """Build the public description of a configuration."""
    config_id = configuration.id
    config = configuration.config

    metadata = config.get("metadata", {})
    ontology = config.get("ontology", {})

    return {
        "id": config_id,
        "name": metadata.get("name", config_id),
        "description": metadata.get("description", "").strip(),
        "language": ontology.get("language", "es"),
        "preprocessors": [
            item["name"]
            for item in config.get("preprocessors", [])
        ],
        "annotators": [
            {
                "name": item["name"],
                "color": item.get("color"),
            }
            for item in config.get("annotators", [])
        ],
        "annotation_enrichers": [
            item["name"]
            for item in config.get("annotation_enrichers", [])
        ],
        "relation_extractors": [
            item["name"]
            for item in config.get("relation_extractors", [])
        ],
        "relation_enrichers": [
            item["name"]
            for item in config.get("relation_enrichers", [])
        ],
    }
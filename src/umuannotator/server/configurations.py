from __future__ import annotations

from pathlib import Path

from umuannotator.config.loader import load_config


def discover_configurations(
    config_dir: str | Path = "configs",
) -> dict[str, dict]:
    """Discover server-enabled YAML configurations."""
    directory = Path(config_dir)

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

        config = load_config(str(path))

        if not config.get("server", {}).get("enabled", True):
            continue

        config_id = path.stem

        if config_id in configurations:
            raise ValueError(
                f"Duplicate configuration id: {config_id}"
            )

        configurations[config_id] = config

    return configurations


def describe_configuration(
    config_id: str,
    config: dict,
) -> dict:
    """Build the public description of a configuration."""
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
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PathResolver:
    """Resolve filesystem paths relative to a configuration base directory."""

    base_dir: Path

    @classmethod
    def from_config(
        cls,
        config: dict,
        config_path: str | Path | None = None,
    ) -> PathResolver:
        """Build a resolver using configuration and environment settings."""
        base_dir = config.get("base_dir")

        if base_dir:
            path = Path(base_dir).expanduser()

            if not path.is_absolute():
                if config_path is None:
                    raise ValueError(
                        "A relative base_dir requires a configuration path."
                    )

                path = (
                    Path(config_path).resolve().parent
                    / path
                )

            return cls(base_dir=path.resolve())

        environment_base_dir = os.environ.get(
            "UMUANNOTATOR_BASE_DIR"
        )

        if environment_base_dir:
            return cls(
                base_dir=Path(
                    environment_base_dir
                ).expanduser().resolve()
            )

        return cls(base_dir=Path.cwd())

    def resolve(self, path: str | Path) -> Path:
        """Resolve a filesystem path against the base directory."""
        resource_path = Path(path).expanduser()

        if resource_path.is_absolute():
            return resource_path

        return (self.base_dir / resource_path).resolve()
from __future__ import annotations

from dataclasses import dataclass
from threading import RLock

from umuannotator.document.model import Document
from umuannotator.pipeline import AnnotationPipeline
from umuannotator.pipeline.runner import (
    annotate_text,
    build_pipeline_from_config,
)
from umuannotator.server.configurations import (
    ServerConfiguration,
)


@dataclass(frozen=True)
class LoadedPipeline:
    """An initialized annotation pipeline and its context."""

    pipeline: AnnotationPipeline
    context: dict


class PipelineManager:
    """Manage annotation pipelines with lazy initialization."""

    def __init__(
        self,
        configurations: dict[str, ServerConfiguration],
    ):
        self._configurations = configurations
        self._pipelines: dict[str, LoadedPipeline] = {}
        self._lock = RLock()

    def get_pipeline(
        self,
        config_id: str,
    ) -> LoadedPipeline:
        """Return an existing pipeline or initialize it."""
        with self._lock:
            if config_id not in self._configurations:
                raise KeyError(
                    f"Unknown configuration: {config_id}"
                )

            if config_id not in self._pipelines:
                configuration = self._configurations[
                    config_id
                ]

                pipeline, context = build_pipeline_from_config(
                    configuration.config,
                    resolver=configuration.resolver,
                )

                self._pipelines[config_id] = LoadedPipeline(
                    pipeline=pipeline,
                    context=context,
                )

            return self._pipelines[config_id]

    def loaded_configurations(self) -> list[str]:
        """Return the identifiers of initialized pipelines."""
        with self._lock:
            return sorted(self._pipelines)

    def annotate(
        self,
        config_id: str,
        text: str,
        metadata: dict | None = None,
    ) -> Document:
        """Annotate a text using a reusable pipeline."""
        with self._lock:
            loaded = self.get_pipeline(config_id)

            return annotate_text(
                text,
                pipeline=loaded.pipeline,
                pipeline_context=loaded.context,
                metadata=metadata,
            )
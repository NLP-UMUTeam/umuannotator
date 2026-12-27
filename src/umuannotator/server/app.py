from __future__ import annotations

import os
import logging

from contextlib import asynccontextmanager
from importlib.metadata import version
from fastapi import FastAPI, HTTPException
from umuannotator.server.configurations import (
    describe_configuration,
    discover_configurations,
)

from umuannotator.server.pipelines import PipelineManager
from umuannotator.serialization.documents import serialize_document
from umuannotator.server.schemas import AnalyzeRequest

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load configurations and initialize the pipeline manager."""
    config_dir = os.environ.get(
        "UMUANNOTATOR_CONFIG_DIR",
        "configs",
    )

    app.state.configurations = discover_configurations(
        config_dir
    )

    app.state.pipeline_manager = PipelineManager(
        app.state.configurations
    )

    yield

app = FastAPI(
    title="UMUAnnotator API",
    version=version("umuannotator"),
    description=(
        "HTTP API for semantic and linguistic annotation."
    ),
    lifespan=lifespan,
)


@app.get("/health")
def health():
    """Return the current status of the annotation service."""
    return {
        "status": "ok",
        "service": "umuannotator",
        "version": app.version,
        "available_configurations": len(
            app.state.configurations
        ),
        "loaded_configurations": (
            app.state.pipeline_manager.loaded_configurations()
        ),
    }


@app.get("/capabilities")
def capabilities():
    """Return available annotation configurations."""
    return {
        "configurations": [
            describe_configuration(configuration)
            for configuration
            in app.state.configurations.values()
        ],
        "output_profiles": [
            "compact",
            "full",
        ],
    }

@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    """Annotate a single text using a selected configuration."""
    if request.config_id not in app.state.configurations:
        raise HTTPException(
            status_code=404,
            detail=(
                f"Unknown configuration: {request.config_id}"
            ),
        )

    try:
        document = app.state.pipeline_manager.annotate(
            config_id=request.config_id,
            text=request.text,
            metadata=request.metadata,
        )

        return serialize_document(
            document,
            output_profile=request.output_profile,
        )

    except Exception as exc:
        logger.exception(
            "Annotation failed for configuration %s",
            request.config_id,
        )

        raise HTTPException(
            status_code=500,
            detail="An error occurred during annotation.",
        ) from exc
from __future__ import annotations

import os

from contextlib import asynccontextmanager
from importlib.metadata import version

from fastapi import FastAPI

from umuannotator.server.configurations import (
    describe_configuration,
    discover_configurations,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load available configurations at startup."""
    config_dir = os.environ.get(
        "UMUANNOTATOR_CONFIG_DIR",
        "configs",
    )

    app.state.configurations = discover_configurations(
        config_dir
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
    }


@app.get("/capabilities")
def capabilities():
    """Return available annotation configurations."""
    return {
        "configurations": [
            describe_configuration(
                config_id,
                config,
            )
            for config_id, config
            in app.state.configurations.items()
        ],
        "output_profiles": [
            "compact",
            "full",
        ],
    }
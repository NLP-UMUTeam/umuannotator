from __future__ import annotations

import typer
import os
from pathlib import Path

app = typer.Typer()


@app.callback(invoke_without_command=True)
def serve(
    host: str = typer.Option(
        "127.0.0.1",
        "--host",
        help="Host address to bind the server to.",
    ),
    port: int = typer.Option(
        8010,
        "--port",
        min=1,
        max=65535,
        help="Port to bind the server to.",
    ),
    config_dir: Path = typer.Option(
        Path("configs"),
        "--config-dir",
        envvar="UMUANNOTATOR_CONFIG_DIR",
        exists=True,
        file_okay=False,
        dir_okay=True,
        readable=True,
        resolve_path=True,
        help="Directory containing YAML configurations.",
    ),
    reload: bool = typer.Option(
        False,
        "--reload",
        help="Enable automatic reload for development.",
    ),
) -> None:
    """Start the UMUAnnotator HTTP API server."""
    try:
        import uvicorn
    except ImportError as exc:
        typer.echo(
            "Server dependencies are not installed. "
            "Install UMUAnnotator with the 'server' extra.",
            err=True,
        )
        raise typer.Exit(code=1) from exc

    os.environ["UMUANNOTATOR_CONFIG_DIR"] = str(
        config_dir.resolve()
    )

    uvicorn.run(
        "umuannotator.server.app:app",
        host=host,
        port=port,
        reload=reload,
    )
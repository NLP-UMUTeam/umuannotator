from copy import deepcopy
from pathlib import Path

import pytest

from umuannotator.config.paths import PathResolver


def test_resolve_absolute_path(tmp_path):
    resolver = PathResolver(
        base_dir=tmp_path / "project",
    )

    path = tmp_path / "shared" / "ontology.owl"

    assert resolver.resolve(path) == path


def test_resolve_relative_path(tmp_path):
    resolver = PathResolver(base_dir=tmp_path)

    assert resolver.resolve(
        "resources/news.owl"
    ) == tmp_path / "resources" / "news.owl"


def test_absolute_base_dir(tmp_path):
    resolver = PathResolver.from_config(
        config={"base_dir": str(tmp_path)},
    )

    assert resolver.base_dir == tmp_path


def test_relative_base_dir(tmp_path):
    config_path = tmp_path / "configs" / "news.yml"

    resolver = PathResolver.from_config(
        config={"base_dir": ".."},
        config_path=config_path,
    )

    assert resolver.base_dir == tmp_path


def test_environment_base_dir(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "UMUANNOTATOR_BASE_DIR",
        str(tmp_path),
    )

    resolver = PathResolver.from_config(config={})

    assert resolver.base_dir == tmp_path


def test_config_base_dir_overrides_environment(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setenv(
        "UMUANNOTATOR_BASE_DIR",
        str(tmp_path / "environment"),
    )

    resolver = PathResolver.from_config(
        config={"base_dir": str(tmp_path / "project")},
    )

    assert resolver.base_dir == tmp_path / "project"


def test_fallback_to_current_directory(
    tmp_path,
    monkeypatch,
):
    monkeypatch.delenv(
        "UMUANNOTATOR_BASE_DIR",
        raising=False,
    )
    monkeypatch.chdir(tmp_path)

    resolver = PathResolver.from_config(config={})

    assert resolver.base_dir == Path.cwd()


def test_relative_base_dir_requires_config_path():
    with pytest.raises(
        ValueError,
        match="relative base_dir",
    ):
        PathResolver.from_config(
            config={"base_dir": ".."},
        )


def test_expand_user(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))

    resolver = PathResolver(
        base_dir=tmp_path / "project",
    )

    assert resolver.resolve(
        "~/resources/news.owl"
    ) == tmp_path / "resources" / "news.owl"


def test_original_config_is_not_modified(tmp_path):
    config = {
        "base_dir": "..",
        "ontology": {
            "path": "resources/news.owl",
        },
    }

    original = deepcopy(config)

    resolver = PathResolver.from_config(
        config=config,
        config_path=tmp_path / "configs" / "news.yml",
    )

    resolver.resolve(config["ontology"]["path"])

    assert config == original
from __future__ import annotations

from typing import Any
from umuannotator.config.paths import PathResolver

class PreprocessorFactory:
    def create(
        self,
        name: str,
        *,
        language: str = "es",
        resolver: PathResolver | None = None,
        **kwargs: Any,
    ):
        if name == "stanza":
            from umuannotator.preprocessors.stanza import (
                StanzaPreprocessor,
            )

            cache_dir = kwargs.get(
                "cache_dir",
                ".cache/stanza",
            )

            if resolver is not None:
                cache_dir = str(
                    resolver.resolve(cache_dir)
                )

            return StanzaPreprocessor(
                language=kwargs.get(
                    "language",
                    language,
                ),
                processors=kwargs.get(
                    "processors",
                    "tokenize,pos,lemma,ner",
                ),
                cache_dir=cache_dir,
                use_cache=kwargs.get(
                    "use_cache",
                    True,
                ),
                metadata_key=kwargs.get(
                    "metadata_key",
                    "stanza",
                ),
                tokenize_no_ssplit=kwargs.get(
                    "tokenize_no_ssplit",
                    True,
                ),
            )

        raise ValueError(
            f"Unknown preprocessor: {name}"
        )


def build_preprocessors(
    configs: list,
    *,
    language: str = "es",
    resolver: PathResolver | None = None,
):
    factory = PreprocessorFactory()
    preprocessors = []

    for item in configs:
        if isinstance(item, str):
            name = item
            params = {}
        else:
            name = item["name"]
            params = {
                key: value
                for key, value in item.items()
                if key != "name"
            }

        preprocessors.append(
            factory.create(
                name,
                language=language,
                resolver=resolver,
                **params,
            )
        )
    return preprocessors
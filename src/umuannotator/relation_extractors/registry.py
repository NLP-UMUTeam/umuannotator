from __future__ import annotations

from typing import Any

from umuannotator.config.paths import PathResolver


class RelationExtractorFactory:
    def create(
        self,
        name: str,
        *,
        language: str = "es",
        resolver: PathResolver | None = None,
        **kwargs: Any,
    ):
        if name == "stanza-dependency":
            from umuannotator.relation_extractors.stanza_dependency import (
                StanzaDependencyRelationExtractor,
            )

            return StanzaDependencyRelationExtractor(
                metadata_key=kwargs.get(
                    "metadata_key",
                    "stanza",
                ),
                source=kwargs.get(
                    "source",
                    "stanza-dependency",
                ),
            )

        if name == "reported-speech":
            from umuannotator.relation_extractors.reported_speech import (
                ReportedSpeechRelationExtractor,
            )

            source = kwargs.get("source")

            if source is None:
                raise ValueError(
                    "reported-speech relation extractor "
                    "requires source"
                )

            return ReportedSpeechRelationExtractor(
                source=source,
                resolver=resolver,
            )

        if name == "copular-predication":

            from umuannotator.relation_extractors.copular_predication import (
                CopularPredicationRelationExtractor,
            )

            return CopularPredicationRelationExtractor(
                metadata_key=kwargs.get(
                    "metadata_key",
                    "stanza",
                ),
            )

        raise ValueError(
            f"Unknown relation extractor: {name}"
        )


def build_relation_extractors(
    configs: list,
    *,
    language: str = "es",
    resolver: PathResolver | None = None,
):
    factory = RelationExtractorFactory()

    relation_extractors = []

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

        relation_extractors.append(
            factory.create(
                name,
                language=language,
                resolver=resolver,
                **params,
            )
        )

    return relation_extractors
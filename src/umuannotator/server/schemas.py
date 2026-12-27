from __future__ import annotations

from typing import Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class AnalyzeRequest(BaseModel):
    """Request for single-document annotation."""

    model_config = ConfigDict(
        extra="forbid",
    )

    config_id: str = Field(
        min_length=1,
        description="Annotation configuration identifier.",
        examples=["news_relations_es"],
    )

    text: str = Field(
        min_length=1,
        description="Text to annotate.",
        examples=[
            "Pedro Sánchez anunció ayer nuevas medidas."
        ],
    )

    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Optional document metadata.",
    )

    output_profile: Literal["compact", "full"] = Field(
        default="full",
        description="Document serialization profile.",
    )

    @field_validator("config_id")
    @classmethod
    def validate_config_id(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError(
                "Configuration identifier cannot be empty."
            )

        return value

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError(
                "Text cannot be empty."
            )

        return value
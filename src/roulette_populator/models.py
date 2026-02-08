"""Pydantic models for extracted topics."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, HttpUrl, field_validator


class TopicCandidate(BaseModel):
    """Represents a topic extracted from the model before ID assignment."""

    name: str = Field(..., min_length=1)
    link: HttpUrl | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        """Normalize topic names by trimming whitespace.

        Args:
            value: Raw topic name.

        Returns:
            Cleaned topic name.
        """

        return " ".join(value.strip().split())

    @field_validator("link", mode="before")
    @classmethod
    def normalize_link(cls, value: Any) -> Any:
        """Normalize empty links to None.

        Args:
            value: Raw link value.

        Returns:
            None if value is empty or null-like, otherwise original value.
        """

        if value is None:
            return None
        if isinstance(value, str) and not value.strip():
            return None
        if isinstance(value, str) and value.strip().lower() == "null":
            return None
        return value


class TopicsPayload(BaseModel):
    """Container for structured extraction output."""

    topics: list[TopicCandidate] = Field(default_factory=list)


class Topic(BaseModel):
    """Represents a fully populated topic entry."""

    id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    link: HttpUrl | None = None
    sheet_name: str = Field(..., min_length=1)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        """Normalize topic names by trimming whitespace.

        Args:
            value: Raw topic name.

        Returns:
            Cleaned topic name.
        """

        return " ".join(value.strip().split())

    @field_validator("sheet_name")
    @classmethod
    def strip_sheet_name(cls, value: str) -> str:
        """Normalize sheet names by trimming whitespace.

        Args:
            value: Raw sheet name.

        Returns:
            Cleaned sheet name.
        """

        return " ".join(value.strip().split())

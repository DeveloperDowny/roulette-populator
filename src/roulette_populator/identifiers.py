"""Identifier helpers."""

from __future__ import annotations

import uuid


def new_topic_id() -> str:
    """Generate a new unique identifier for a topic.

    Returns:
        A unique ID string.
    """

    return str(uuid.uuid4())

"""Topic transformation utilities."""

from __future__ import annotations

from roulette_populator.identifiers import new_topic_id
from roulette_populator.models import Topic, TopicCandidate


def dedupe_candidates(candidates: list[TopicCandidate]) -> list[TopicCandidate]:
    """Dedupe candidates by normalized name.

    Args:
        candidates: Raw topic candidates.

    Returns:
        Dedupe list preserving order.
    """

    seen: set[str] = set()
    unique: list[TopicCandidate] = []
    for candidate in candidates:
        key = candidate.name.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(candidate)
    return unique


def assign_ids(candidates: list[TopicCandidate], sheet_name: str) -> list[Topic]:
    """Assign unique IDs to topic candidates.

    Args:
        candidates: Deduped candidates.
        sheet_name: Sheet name to associate with topics.

    Returns:
        Topics with IDs.
    """

    return [
        Topic(id=new_topic_id(), name=c.name, link=c.link, sheet_name=sheet_name)
        for c in candidates
    ]

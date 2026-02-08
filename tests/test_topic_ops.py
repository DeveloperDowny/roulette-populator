from roulette_populator.models import TopicCandidate
from roulette_populator.topic_ops import assign_ids, dedupe_candidates


def test_dedupe_candidates_by_name() -> None:
    candidates = [
        TopicCandidate(name="Alpha"),
        TopicCandidate(name=" alpha "),
        TopicCandidate(name="Beta"),
    ]

    result = dedupe_candidates(candidates)

    assert [item.name for item in result] == ["Alpha", "Beta"]


def test_assign_ids_adds_sheet_name() -> None:
    candidates = [TopicCandidate(name="Alpha")]

    result = assign_ids(candidates, sheet_name="Sheet A")

    assert result[0].name == "Alpha"
    assert result[0].sheet_name == "Sheet A"
    assert result[0].id

import json
from pathlib import Path

from typer.testing import CliRunner

from roulette_populator.cli import app
from roulette_populator.models import TopicCandidate


runner = CliRunner()


def _write_input(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "input.txt"
    path.write_text(content, encoding="utf-8")
    return path


def test_cli_dry_run_adds_sheet_name(monkeypatch, tmp_path) -> None:
    candidates = [
        TopicCandidate(name="Alpha"),
        TopicCandidate(name="Beta", link="https://example.com/beta"),
    ]

    def fake_extract_topics(text, config):
        return candidates

    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017")
    monkeypatch.setattr("roulette_populator.cli.extract_topics", fake_extract_topics)

    input_path = _write_input(tmp_path, "noise text")
    result = runner.invoke(app, ["run", "--input", str(input_path), "--dry-run"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert len(payload) == 2
    assert {item["name"] for item in payload} == {"Alpha", "Beta"}
    assert {item["sheet_name"] for item in payload} == {"input"}


def test_cli_sheet_name_override(monkeypatch, tmp_path) -> None:
    candidates = [TopicCandidate(name="Alpha")]

    def fake_extract_topics(text, config):
        return candidates

    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017")
    monkeypatch.setattr("roulette_populator.cli.extract_topics", fake_extract_topics)

    input_path = _write_input(tmp_path, "noise text")
    result = runner.invoke(
        app, ["run", "--input", str(input_path), "--dry-run", "--sheet-name", "Custom"]
    )

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload[0]["sheet_name"] == "Custom"

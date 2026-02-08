"""Command-line interface for roulette-populator."""

from __future__ import annotations

import asyncio
import json
import logging
import sys
from pathlib import Path

import typer
from pydantic import ValidationError

from roulette_populator.config import AppConfig, load_config
from roulette_populator.db import DatabaseClient
from roulette_populator.extractor import ExtractionError, extract_topics
from roulette_populator.io_utils import FileReadError, read_text_file
from roulette_populator.models import Topic
from roulette_populator.topic_ops import assign_ids, dedupe_candidates

app = typer.Typer(help="Populate roulette_db topics from text input.")
logger = logging.getLogger(__name__)


def _load_config() -> AppConfig:
    """Load configuration and present friendly validation errors.

    Returns:
        Application configuration.

    Raises:
        SystemExit: If configuration is invalid.
    """

    try:
        return load_config()
    except ValidationError as exc:
        message = exc.errors()[0].get("msg", "Invalid configuration")
        logger.error("Configuration error: %s", message)
        raise SystemExit(f"Configuration error: {message}") from exc


def _emit_json(payload: object) -> None:
    """Write JSON payload to stdout.

    Args:
        payload: Object to serialize.
    """

    json.dump(payload, sys.stdout, indent=2)
    sys.stdout.write("\n")


def _load_text(path: Path) -> str:
    """Read input text and handle errors.

    Args:
        path: Path to the input file.

    Returns:
        The file contents.
    """

    try:
        return read_text_file(path)
    except FileReadError as exc:
        logger.error("Failed to read input file: %s", path)
        raise typer.Exit(code=2) from exc


def extract_with_sheet_name(text: str, config: AppConfig, sheet_name: str) -> list[Topic]:
    """Extract topics and assign a sheet name.

    Args:
        text: Input text to parse.
        config: Application configuration.
        sheet_name: Sheet name to attach to all topics.

    Returns:
        List of topic objects.
    """

    candidates = extract_topics(text, config)
    logger.info("Extracted %d raw candidates", len(candidates))
    deduped = dedupe_candidates(candidates)
    logger.info("Deduped to %d unique topics", len(deduped))
    return assign_ids(deduped, sheet_name)


async def _insert_topics(config: AppConfig, topics: list[Topic]) -> int:
    """Insert topics into MongoDB.

    Args:
        config: Application configuration.
        topics: Topics to insert.

    Returns:
        Number of inserted documents.
    """

    db = DatabaseClient(config.mongodb_uri)
    try:
        return await db.insert_topics(topics)
    finally:
        logger.info("Closing database client")
        await db.close()


@app.command()
def run(
    input: Path = typer.Option(..., "--input", help="Path to the input text file."),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Print extracted topics without inserting."
    ),
    limit: int | None = typer.Option(
        None, "--limit", min=1, help="Optional maximum number of topics to insert."
    ),
    sheet_name: str | None = typer.Option(
        None, "--sheet-name", help="Optional sheet name for all topics."
    ),
) -> None:
    """Extract topics and populate the database."""

    logger.info("Starting roulette-populator run")
    config = _load_config()
    text = _load_text(input)
    resolved_sheet_name = sheet_name or input.stem
    logger.info("Using sheet name: %s", resolved_sheet_name)

    try:
        topics = extract_with_sheet_name(text, config, resolved_sheet_name)
    except ExtractionError as exc:
        logger.exception("Extraction error")
        print(f"Extraction error: {exc}", file=sys.stderr)
        raise typer.Exit(code=3) from exc

    if limit is not None:
        topics = topics[:limit]
        logger.info("Applied limit, %d topics remain", len(topics))

    if dry_run:
        logger.info("Dry-run enabled; skipping database insert")
        _emit_json([topic.model_dump(mode="json") for topic in topics])
        return

    try:
        inserted = asyncio.run(_insert_topics(config, topics))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Database error during insert")
        print(f"Database error: {exc}", file=sys.stderr)
        raise typer.Exit(code=4) from exc

    logger.info("Inserted %d topics", inserted)
    _emit_json({"inserted": inserted})


def main() -> None:
    """CLI entrypoint for console scripts."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    app()


if __name__ == "__main__":
    main()

# AGENTS.md

## Project Preferences
- Use LangGraph for extraction only; do not perform database insertion via AI/MCP.
- Insert directly into the database using async programming wherever possible.
- Prefer clean architecture and separation of concerns.
- Use Pydantic models for structured data validation and serialization.
- Use type hints everywhere.
- Use Google-style docstrings.
- Keep code readable and maintainable with small, focused functions.
- Prefer Typer for CLI applications.
- Add structured logging via `logger = logging.getLogger(__name__)`.

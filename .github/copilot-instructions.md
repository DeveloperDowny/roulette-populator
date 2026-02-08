# Copilot Instructions for Roulette Populator

## Project Overview

A CLI application that extracts structured data from unstructured text files using GenAI (Gemini) and populates a MongoDB database. The system uses an MCP server to interact with the database and LangGraph for AI orchestration.

**Core Flow:**
1. Accept file path to a text file (may contain noise/unstructured content)
2. Use Gemini model via LangGraph to extract topics in structured format
3. Return JSON objects with `id`, `name`, and `link` fields
4. Populate these topics into MongoDB `roulette_db` database, `topics` collection via MCP server

## Technology Stack

- **AI/ML:** LangGraph, Google Gemini Chat Model
- **Data Validation:** Pydantic
- **Database:** MongoDB (via MCP server)
- **Language:** Python (with type hints and Google-style docstrings)

## Code Standards

- **Type hints:** Required everywhere
- **Docstrings:** Google style
- **Architecture:** Clean coding principles
- **Data validation:** Use Pydantic models for all structured data

## Development Setup

### Environment
- Python environment with Pydantic, LangGraph, and Gemini dependencies configured
- MongoDB database connection (roulette_db)

### Build/Test Commands
Not yet defined in this project. When adding testing infrastructure:
- Set up pytest or unittest framework
- Include both unit tests (isolated logic) and integration tests (MCP server, database)

## Key Architecture Decisions

1. **MCP Server Integration:** The application relies on MCP servers for database communication, not direct MongoDB drivers. Ensure all database operations route through the configured MCP server.

2. **LangGraph-based Extraction:** Topic extraction leverages LangGraph chains orchestrated with Gemini. New extraction logic should follow this pattern, not bypass it with direct API calls.

3. **Pydantic Models:** All data structures representing topics and extraction results must be Pydantic models for validation and serialization.

## Common Patterns

- **JSON Output Format:**
  ```python
  {
      "id": <unique_id>,
      "name": <topic_name>,
      "link": <url_or_null>
  }
  ```

- **Type Hints:** Every function parameter and return type must be annotated
- **Docstring Format:** Follow Google style (Args, Returns, Raises sections)

## Known Constraints

- Topic extraction quality depends on input file clarity; document assumptions about expected input format
- MCP server availability is critical; handle connection failures gracefully

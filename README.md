## About
- cli program to populate database
- input file path to a txt file
- the txt file contains list of items in unstructured form and can contain the list items with other noise text
- the program using GenAI to extract all such items in the following format:
    - ```
       {
        "id": <unique id>,
        "name": <topic name>,
        "link": <null or link to the topic article/study material>,
        "sheet_name": <string>
       }
      ```
- the program inserts these topics directly into roulette_db MongoDB database in topics collection

## Development Setup
- uv
- pydantic
- langgraph
- gemini chat model in langgraph
- motor (async MongoDB driver)
- google style docstrings
- use type hints everywhere
- use clean coding principles

## Quick Start

### 1) Create a virtual env and install deps
```powershell
uv venv
. .\venv\Scripts\Activate.ps1
uv pip install -e .
```

### 2) Configure environment
Set these environment variables:
- `GEMINI_API_KEY`: API key for the Gemini model
- `GEMINI_MODEL`: optional, default `gemini-1.5-pro`
- `MONGODB_URI`: MongoDB connection string

Example (PowerShell):
```powershell
$env:GEMINI_API_KEY="YOUR_KEY"
$env:MONGODB_URI="mongodb://localhost:27017"
```

### 3) Run
```powershell
roulette-populator --input path\to\items.txt --dry-run
roulette-populator --input path\to\items.txt --sheet-name "My Sheet"
roulette-populator --input path\to\items.txt
```

## Insert Behavior
- Dedupe by normalized topic name in memory.
- Insert into `roulette_db.topics`.
- `sheet_name` defaults to the input filename (without extension) unless `--sheet-name` is provided.

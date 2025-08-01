# Knowledge Agent

A minimal agentic search system using Agno, Pydantic, and Exa.

## Setup

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export EXA_API_KEY=your_exa_api_key
```

## Usage

```sh
python main.py
```

### CLI Arguments

- `--no-domain`: Ignore domain filtering and search all sources
- `--limit <number>`: Limit the number of articles processed (for testing)

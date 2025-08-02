# Knowledge Agent

A minimal agentic semantic search and information retrieval system using Agno, Pydantic, and Exa.

## Introduction
### Aim
This project is a minimal agentic search system using Agno, Pydantic, and Exa. The goal is to provide a simple, yet effective, way to search for and summarize relevant content based on user interests and context. The idea is to combine semantic search (through long-form descriptions) by using Exa with an agentic summarization step (using Agno) to provide a more personalized and relevant experience.

### Who is this for?
This is for anyone who wants to build a custom search system for their specific needs. It is not a general-purpose search system, but rather a starting point for building a custom one. It can be used for personal knowledge management, professional research, or any other use case where you need to stay up-to-date on specific topics.

### Why not just use a general-purpose search engine?
General-purpose search engines are great for finding information, but they are not very good at understanding the context of the user's and their personal interests. This leads to a lot of irrelevant results. This project aims to solve this problem by using a long-form description of the user's interests and context to generate a more personalized and relevant search query. Furthermore, this project is interfaced using CLI commands and can take arguments to limit the number of articles processed (for testing) and limit domains (URLs) to only specific domains. This makes it minimal enough to run in a pipeline to use daily, weekly or monthly CRON jobs. This can also be integrated with note-taking apps like Notion to create an entirely personalized and tailored content information retrieval system that can be used to stay up-to-date on specific topics and interests.

## Table of Contents
- [Tech Stack](#tech-stack)
- [Requirements](#requirements)
- [Setup](#setup)
- [Usage](#usage)
    - [Configuring the user's interests](#configuring-the-users-interests)
    - [Execution](#execution)
    - [CLI Arguments](#cli-arguments)
- [Contributing](#contributing)
- [Contact](#contact)

## Tech Stack
- [Agno](https://www.agno.com/) for agentic summarization
- [Pydantic](https://pydantic.dev/) for data modeling
- [Exa](https://exa.ai/) for semantic search

## Requirements
- Python 3.8+
- OpenAI API Key
- Exa API Key

## Setup

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=your_openai_api_key
export EXA_API_KEY=your_exa_api_key
```

## Usage
### Prerequisites
The project uses the `user_config.yaml` file (rename the `user_config_example.yaml` file) to instantiate the user's interests, context, and filters. These will be used to filter and rank the search results through Exa and Agno.

The user's interests are defined as a list of topics, each with a description and a list of domains to search. The description is used to generate a more personalized and relevant search query through Exa. The domains are used to limit the search to specific sources.

### Configuring the user's interests
#### Interests object
- `topic`: The topic of the interest. This will be used to generate the search query.

- `description`: The description of the interest. This should be a long-form description of the interest. It is recommended to include specific keywords and phrases that are relevant to the interest. This will be used to generate the search query through Exa.

- `domain`: A list of domains to search. This is used to limit the search to specific sources. It is recommended to include specific domains that are relevant to the interest. This will be used to generate the search query through Exa. This will only be used if the `--no-domain` flag is not passed to the CLI.

- `example_response`: An example response that the user would like to see. This is used to generate a more personalized and relevant summary through Agno. It is recommended to include specific keywords and phrases that are relevant to the interest. This will be used to generate the summary prompt through Agno. This is not necessary, but it is recommended to provide more personalized and relevant output.

#### Filters object
- `exclude_keywords`: A list of keywords to exclude from the search results. This is useful for excluding sponsored content or advertisements. This will be used to filter the search results through Exa.

- `min_relevance_score`: The minimum relevance score for a search result to be included. This will be used to filter the search results through Exa. Generally it is not recommended to change this value.

#### Context object
- `user_context`: A description of the user's context. This should include information about the user's role, goals, and interests. This will be used to generate the summary prompt through Agno.

### Execution
```sh
python scripts/main.py
```

### CLI Arguments
- `--no-domain`: Ignore domain filtering and search all sources
- `--limit <number>`: Limit the number of articles processed (for testing)

## To-dos
- [x] Add Exa search query to include daily or weekly results (Added 02/08/2025)
- [x] Add arguments for filtering by date (Added 02/08/2025)
- [ ] Add arguments for verbose logging
- [ ] Add documentation for Pydantic models
- [ ] Add options to ExaSearchTool to make it more configurable
- [ ] Improve summarization using DSPy
- [ ] Implement Notion integration
- [ ] Implement Trend detection

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. The project is meant to be a starting point for building a custom search system, so feel free to modify it to your needs in any way you see fit.

## Contact

If you have any questions or feedback, please feel free to contact me at kallemickelborg@gmail.com
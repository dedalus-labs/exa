# Exa MCP Server (Python)

A Python MCP server for the [Exa AI Search API](https://exa.ai/), built with the [Dedalus MCP framework](https://github.com/dedalus-labs/dedalus-mcp-python).

## Features

- **exa_search** - Search the web using Exa's AI-powered search
- **exa_find_similar** - Find pages similar to a given URL
- **exa_get_contents** - Get the contents of specific URLs

## Installation

```bash
# Clone the repository
git clone https://github.com/dedalus-labs/exa-mcp-python.git
cd exa-mcp-python

# Install dependencies with uv
uv sync
```

## Configuration

Create a `.env` file with your Exa API key:

```bash
EXA_API_KEY=your_api_key_here
```

Get your API key from [Exa Dashboard](https://dashboard.exa.ai/).

## Usage

### Running the Server

```bash
uv run python src/main.py
```

The server will start on `http://localhost:3010/mcp`.

### Testing with the Client

```bash
uv run python src/client.py
```

## Tools

### exa_search

Search the web using Exa's neural search.

**Parameters:**
- `query` (required): Search query
- `num_results` (optional): Number of results (default: 10, max: 100)
- `search_type` (optional): "neural" or "keyword" (default: "neural")
- `use_autoprompt` (optional): Let Exa optimize the query (default: true)
- `include_domains` (optional): List of domains to include
- `exclude_domains` (optional): List of domains to exclude

### exa_find_similar

Find pages similar to a given URL.

**Parameters:**
- `url` (required): URL to find similar pages for
- `num_results` (optional): Number of results (default: 10)
- `include_domains` (optional): List of domains to include
- `exclude_domains` (optional): List of domains to exclude

### exa_get_contents

Get the full contents of specific URLs.

**Parameters:**
- `urls` (required): List of URLs to get contents for

## License

MIT

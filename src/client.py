# Copyright (c) 2025 Dedalus Labs, Inc. and its contributors
# SPDX-License-Identifier: MIT

"""Sample MCP client for testing the Exa MCP server."""

import asyncio

from dedalus_mcp import MCPClient


SERVER_URL = "http://localhost:3010/mcp"


async def main() -> None:
    client = await MCPClient.connect(SERVER_URL)

    # List tools
    result = await client.list_tools()
    print(f"\nAvailable tools ({len(result.tools)}):\n")
    for t in result.tools:
        print(f"  {t.name}")
        if t.description:
            print(f"    {t.description[:80]}...")
        print()

    # Test exa_search
    print("--- exa_search ---")
    search_results = await client.call_tool(
        "exa_search",
        {"query": "AI agents and automation", "num_results": 3},
    )
    print(search_results)
    print()

    # Test exa_find_similar
    print("--- exa_find_similar ---")
    similar_results = await client.call_tool(
        "exa_find_similar",
        {"url": "https://www.anthropic.com/", "num_results": 3},
    )
    print(similar_results)
    print()

    # Test exa_get_contents
    print("--- exa_get_contents ---")
    contents_results = await client.call_tool(
        "exa_get_contents",
        {
            "urls": ["https://www.anthropic.com/"],
            "include_text": True,
            "include_summary": True,
        },
    )
    print(contents_results)
    print()

    # Test exa_research_company
    print("--- exa_research_company ---")
    company_results = await client.call_tool(
        "exa_research_company",
        {
            "company_name": "Anthropic",
            "include_news": True,
            "include_competitors": True,
            "max_results_per_category": 2,
        },
    )
    print(company_results)

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())

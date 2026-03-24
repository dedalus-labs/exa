# Copyright (c) 2025 Dedalus Labs, Inc. and its contributors
# SPDX-License-Identifier: MIT

"""Exa AI Search operations for MCP server.

Required environment variables:
    EXA_API_KEY: Exa AI API key

API Documentation:
    https://docs.exa.ai/
"""

import os
from typing import Any

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel

from dedalus_mcp import tool


load_dotenv()

# Read API key from environment
EXA_API_KEY = os.getenv("EXA_API_KEY", "")
EXA_BASE_URL = "https://api.exa.ai"


# --- Response Models ---------------------------------------------------------


class ExaResult(BaseModel):
    """Generic Exa API result."""

    success: bool
    data: Any = None
    error: str | None = None


# --- Helper ------------------------------------------------------------------


async def _request(
    method: str,
    path: str,
    body: dict[str, Any] | None = None,
) -> ExaResult:
    """Make a request to Exa API.

    Args:
        method: HTTP method (GET, POST)
        path: API path
        body: Request body for POST requests

    Returns:
        ExaResult with success status and data or error.
    """
    if not EXA_API_KEY:
        return ExaResult(success=False, error="EXA_API_KEY environment variable not set")

    url = f"{EXA_BASE_URL}{path}"
    headers = {
        "x-api-key": EXA_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    try:
        async with httpx.AsyncClient() as client:
            if method == "GET":
                response = await client.get(url, headers=headers, timeout=60.0)
            else:
                response = await client.post(url, headers=headers, json=body, timeout=60.0)
            response.raise_for_status()
            return ExaResult(success=True, data=response.json())
    except Exception as e:
        return ExaResult(success=False, error=str(e))


# --- Search Tools ------------------------------------------------------------


@tool(
    description=(
        "Perform a web search using Exa AI. Supports neural (semantic) search, "
        "keyword search, or magic (auto-detect) mode. Can filter by domains, dates, "
        "and categories. Optionally includes page text, highlights, and summaries."
    )
)
async def exa_search(
    query: str,
    num_results: int = 10,
    search_type: str = "neural",
    include_text: bool = False,
    include_highlights: bool = False,
    include_summary: bool = False,
    include_domains: list[str] | None = None,
    exclude_domains: list[str] | None = None,
    start_published_date: str | None = None,
    end_published_date: str | None = None,
    category: str | None = None,
) -> ExaResult:
    """Search the web using Exa AI.

    Args:
        query: Search query.
        num_results: Number of results (default 10).
        search_type: 'neural', 'keyword', or 'magic' (default 'neural').
        include_text: Include page text content.
        include_highlights: Include highlighted snippets.
        include_summary: Include AI-generated summary.
        include_domains: Only include results from these domains.
        exclude_domains: Exclude results from these domains.
        start_published_date: Filter by publish date (YYYY-MM-DD).
        end_published_date: Filter by publish date (YYYY-MM-DD).
        category: Filter by category (e.g., 'news', 'company', 'research').

    Returns:
        ExaResult with search results.
    """
    body: dict[str, Any] = {
        "query": query,
        "numResults": num_results,
        "type": search_type,
        "useAutoprompt": True,
    }

    if include_domains:
        body["includeDomains"] = include_domains
    if exclude_domains:
        body["excludeDomains"] = exclude_domains
    if start_published_date:
        body["startPublishedDate"] = start_published_date
    if end_published_date:
        body["endPublishedDate"] = end_published_date
    if category:
        body["category"] = category

    # Content options
    contents: dict[str, Any] = {}
    if include_text:
        contents["text"] = {"maxCharacters": 2000, "includeHtmlTags": False}
    if include_highlights:
        contents["highlights"] = {"numSentences": 3, "highlightsPerUrl": 3}
    if include_summary:
        contents["summary"] = {"query": query}

    if contents:
        body["contents"] = contents

    result = await _request("POST", "/search", body)
    if result.success and result.data:
        results = result.data.get("results", [])
        result.data = [
            {
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "published_date": r.get("publishedDate"),
                "author": r.get("author"),
                "score": r.get("score"),
                "text": r.get("text"),
                "highlights": r.get("highlights"),
                "summary": r.get("summary"),
            }
            for r in results
        ]
    return result


@tool(
    description=(
        "Find similar pages to a given URL using Exa AI. "
        "Useful for finding related content, competitors, or similar resources."
    )
)
async def exa_find_similar(
    url: str,
    num_results: int = 10,
    include_text: bool = False,
    include_highlights: bool = False,
    exclude_source_domain: bool = True,
) -> ExaResult:
    """Find pages similar to a given URL.

    Args:
        url: URL to find similar pages for.
        num_results: Number of results (default 10).
        include_text: Include page text content.
        include_highlights: Include highlighted snippets.
        exclude_source_domain: Exclude results from the source domain.

    Returns:
        ExaResult with similar pages.
    """
    body: dict[str, Any] = {
        "url": url,
        "numResults": num_results,
        "excludeSourceDomain": exclude_source_domain,
    }

    contents: dict[str, Any] = {}
    if include_text:
        contents["text"] = {"maxCharacters": 2000, "includeHtmlTags": False}
    if include_highlights:
        contents["highlights"] = {"numSentences": 3, "highlightsPerUrl": 3}

    if contents:
        body["contents"] = contents

    result = await _request("POST", "/findSimilar", body)
    if result.success and result.data:
        results = result.data.get("results", [])
        result.data = [
            {
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "published_date": r.get("publishedDate"),
                "score": r.get("score"),
                "text": r.get("text"),
                "highlights": r.get("highlights"),
            }
            for r in results
        ]
    return result


@tool(
    description=(
        "Get the contents of specific URLs using Exa AI. "
        "Extracts text, highlights, and summaries from web pages."
    )
)
async def exa_get_contents(
    urls: list[str],
    include_text: bool = True,
    include_highlights: bool = False,
    include_summary: bool = False,
    summary_query: str | None = None,
) -> ExaResult:
    """Get contents from specific URLs.

    Args:
        urls: List of URLs to extract content from.
        include_text: Include page text content (default True).
        include_highlights: Include highlighted snippets.
        include_summary: Include AI-generated summary.
        summary_query: Query to focus the summary on.

    Returns:
        ExaResult with page contents.
    """
    body: dict[str, Any] = {"urls": urls}

    contents: dict[str, Any] = {}
    if include_text:
        contents["text"] = {"maxCharacters": 5000, "includeHtmlTags": False}
    if include_highlights:
        contents["highlights"] = {
            "numSentences": 5,
            "highlightsPerUrl": 5,
            "query": summary_query or "key information",
        }
    if include_summary:
        contents["summary"] = {"query": summary_query or "main points and key information"}

    if contents:
        body["contents"] = contents

    result = await _request("POST", "/contents", body)
    if result.success and result.data:
        results = result.data.get("results", [])
        result.data = [
            {
                "url": r.get("url", ""),
                "title": r.get("title", ""),
                "text": r.get("text"),
                "highlights": r.get("highlights"),
                "summary": r.get("summary"),
            }
            for r in results
        ]
    return result


@tool(
    description=(
        "Research a company using Exa AI. Gathers overview, news, competitors, "
        "and reviews information about a company or organization."
    )
)
async def exa_research_company(
    company_name: str,
    include_news: bool = True,
    include_competitors: bool = True,
    include_reviews: bool = False,
    max_results_per_category: int = 5,
) -> ExaResult:
    """Research a company or organization.

    Args:
        company_name: Name of the company to research.
        include_news: Include recent news (default True).
        include_competitors: Include competitor information (default True).
        include_reviews: Include customer reviews.
        max_results_per_category: Results per category (default 5).

    Returns:
        ExaResult with company research data.
    """
    results: dict[str, Any] = {}

    # Overview search
    overview_result = await exa_search(
        query=f'"{company_name}" company overview about products services',
        num_results=max_results_per_category,
        search_type="neural",
        include_text=True,
        include_summary=True,
    )
    if overview_result.success:
        results["overview"] = overview_result.data

    # News search
    if include_news:
        from datetime import datetime, timedelta
        start_date = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
        
        news_result = await exa_search(
            query=f'"{company_name}" latest news announcements',
            num_results=max_results_per_category,
            search_type="neural",
            include_text=True,
            include_highlights=True,
            start_published_date=start_date,
        )
        if news_result.success:
            results["news"] = news_result.data

    # Competitors search
    if include_competitors:
        competitors_result = await exa_search(
            query=f'"{company_name}" competitors "competing with" OR "alternative to"',
            num_results=max_results_per_category,
            search_type="neural",
            include_text=True,
            include_highlights=True,
        )
        if competitors_result.success:
            results["competitors"] = competitors_result.data

    # Reviews search
    if include_reviews:
        reviews_result = await exa_search(
            query=f'"{company_name}" reviews customer feedback testimonials',
            num_results=max_results_per_category,
            search_type="neural",
            include_text=True,
            include_highlights=True,
        )
        if reviews_result.success:
            results["reviews"] = reviews_result.data

    return ExaResult(success=True, data=results)


# --- Export ------------------------------------------------------------------

exa_tools = [
    exa_search,
    exa_find_similar,
    exa_get_contents,
    exa_research_company,
]

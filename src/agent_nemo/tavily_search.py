"""Tavily web search tool for NAT.

Searches the web for current information using the Tavily API.
Registered as NAT function type ``tavily_search``.

Example YAML config::

    functions:
      tavily_search:
        _type: tavily_search
        max_results: 3

Requires:
    Environment variable ``TAVILY_API_KEY`` to be set.
"""

import logging
import os

from pydantic import Field

from nat.builder.builder import Builder
from nat.builder.function_info import FunctionInfo
from nat.cli.register_workflow import register_function
from nat.data_models.function import FunctionBaseConfig

logger = logging.getLogger(__name__)


class TavilySearchConfig(FunctionBaseConfig, name="tavily_search"):
    """Configuration for the Tavily web search tool.

    Attributes:
        max_results: Maximum number of search results to return.
        description: Tool description shown to the agent for tool selection.
    """

    max_results: int = Field(default=3, description="Maximum number of search results to return")
    description: str = Field(
        default="Search the web for current information. Use this for recent events, news, or anything that requires up-to-date data.",
    )


@register_function(config_type=TavilySearchConfig)
async def tavily_search_function(config: TavilySearchConfig, builder: Builder):
    """Registers the Tavily search tool with NAT.

    Args:
        config: Tool configuration from YAML.
        builder: NAT builder instance.

    Yields:
        FunctionInfo wrapping the async search function.

    Raises:
        ValueError: If ``TAVILY_API_KEY`` is not set.
    """
    from tavily import AsyncTavilyClient

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY environment variable is not set")

    client = AsyncTavilyClient(api_key=api_key)

    async def _search(query: str) -> str:
        """Searches the web via Tavily and returns formatted results.

        Args:
            query: The search query string.

        Returns:
            Formatted search results with title, URL, and content per result,
            separated by ``---``. Returns a message if no results found.
        """
        response = await client.search(query=query, max_results=config.max_results)
        results = response.get("results", [])
        if not results:
            return "No search results found."

        formatted = []
        for r in results:
            title = r.get("title", "No title")
            url = r.get("url", "")
            content = r.get("content", "")
            formatted.append(f"Title: {title}\nURL: {url}\nContent: {content}")

        return "\n\n---\n\n".join(formatted)

    yield FunctionInfo.from_fn(_search, description=config.description)

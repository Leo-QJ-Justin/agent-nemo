"""Wikipedia lookup tool for NAT.

Fetches article summaries from the Wikipedia REST API. Intentionally
overlaps with ``tavily_search`` to stress-test tool selection.
Registered as NAT function type ``wikipedia_lookup``.

Example YAML config::

    functions:
      wikipedia_lookup:
        _type: wikipedia_lookup
"""

import asyncio
import logging

import httpx
from pydantic import Field

from nat.builder.builder import Builder
from nat.builder.function_info import FunctionInfo
from nat.cli.register_workflow import register_function
from nat.data_models.function import FunctionBaseConfig

logger = logging.getLogger(__name__)

WIKIPEDIA_API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary"


def format_wikipedia_response(data: dict) -> str:
    """Formats a Wikipedia REST API summary response into readable text.

    Args:
        data: Raw JSON response from the Wikipedia summary endpoint.

    Returns:
        Formatted string with title, summary, and URL. Returns a
        "not found" message if the article doesn't exist.
    """
    if data.get("type", "").endswith("not_found"):
        return f"Wikipedia article not found for '{data.get('title', 'unknown')}'."

    title = data.get("title", "Unknown")
    extract = data.get("extract", "No summary available.")
    url = data.get("content_urls", {}).get("desktop", {}).get("page", "")

    parts = [f"Title: {title}", f"Summary: {extract}"]
    if url:
        parts.append(f"URL: {url}")
    return "\n".join(parts)


class WikipediaLookupConfig(FunctionBaseConfig, name="wikipedia_lookup"):
    """Configuration for the Wikipedia lookup tool.

    Attributes:
        description: Tool description shown to the agent for tool selection.
    """

    description: str = Field(
        default="Look up factual information on Wikipedia. Use this for well-established facts, historical information, or encyclopedic knowledge.",
    )


@register_function(config_type=WikipediaLookupConfig)
async def wikipedia_lookup_function(config: WikipediaLookupConfig, builder: Builder):
    """Registers the Wikipedia lookup tool with NAT.

    Args:
        config: Tool configuration from YAML.
        builder: NAT builder instance.

    Yields:
        FunctionInfo wrapping the async lookup function.
    """

    semaphore = asyncio.Semaphore(1)

    async def _lookup(topic: str) -> str:
        """Looks up a topic on Wikipedia and returns its summary.

        Uses a semaphore to serialize requests and avoid Wikipedia's
        rate limit (403 Too Many Requests).

        Args:
            topic: The Wikipedia article title to look up.

        Returns:
            Formatted article summary, or an error message if not found
            or rate-limited.
        """
        async with semaphore:
            encoded_topic = topic.replace(" ", "_")
            url = f"{WIKIPEDIA_API_URL}/{encoded_topic}"
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers={"User-Agent": "agent-nemo/0.1.0"}, follow_redirects=True)
                if response.status_code == 404:
                    return f"Wikipedia article not found for '{topic}'."
                if response.status_code == 403:
                    await asyncio.sleep(1)
                    response = await client.get(url, headers={"User-Agent": "agent-nemo/0.1.0"}, follow_redirects=True)
                    if response.status_code != 200:
                        return f"Wikipedia is rate-limited right now. Try using tavily_search instead."
                response.raise_for_status()
                return format_wikipedia_response(response.json())

    yield FunctionInfo.from_fn(_lookup, description=config.description)

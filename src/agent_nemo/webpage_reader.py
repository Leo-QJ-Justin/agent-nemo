"""Webpage reader tool for NAT.

Fetches a URL and extracts readable text content using ``httpx`` and
``beautifulsoup4``. Supports tool chaining with ``tavily_search``.
Registered as NAT function type ``webpage_reader``.

Example YAML config::

    functions:
      webpage_reader:
        _type: webpage_reader
        max_chars: 5000
"""

import logging

import httpx
from bs4 import BeautifulSoup
from pydantic import Field

from nat.builder.builder import Builder
from nat.builder.function_info import FunctionInfo
from nat.cli.register_workflow import register_function
from nat.data_models.function import FunctionBaseConfig

logger = logging.getLogger(__name__)


def extract_text_from_html(html: str, max_chars: int) -> str:
    """Extracts readable text from HTML, stripping non-content elements.

    Removes ``<script>``, ``<style>``, ``<nav>``, ``<footer>``, and
    ``<header>`` tags before extracting text. Truncates to ``max_chars``
    with an ellipsis if the content exceeds the limit.

    Args:
        html: Raw HTML string.
        max_chars: Maximum characters to return.

    Returns:
        Cleaned text content, truncated with ``...`` if necessary.
    """
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    text = soup.get_text(separator="\n", strip=True)
    if len(text) > max_chars:
        return text[:max_chars] + "..."
    return text


class WebpageReaderConfig(FunctionBaseConfig, name="webpage_reader"):
    """Configuration for the webpage reader tool.

    Attributes:
        max_chars: Maximum characters to extract from the page.
        description: Tool description shown to the agent for tool selection.
    """

    max_chars: int = Field(default=5000, description="Maximum characters to extract from the page")
    description: str = Field(
        default="Fetch and read the content of a specific URL. Use this when you have a URL and need to read its contents.",
    )


@register_function(config_type=WebpageReaderConfig)
async def webpage_reader_function(config: WebpageReaderConfig, builder: Builder):
    """Registers the webpage reader tool with NAT.

    Args:
        config: Tool configuration from YAML.
        builder: NAT builder instance.

    Yields:
        FunctionInfo wrapping the async URL reader.
    """

    async def _read(url: str) -> str:
        """Fetches a URL and extracts its text content.

        Args:
            url: The URL to fetch.

        Returns:
            Extracted text content, or an error message if the fetch fails.
        """
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
                response = await client.get(url, headers={"User-Agent": "agent-nemo/0.1.0"})
                response.raise_for_status()
                return extract_text_from_html(response.text, config.max_chars)
        except httpx.HTTPStatusError as e:
            return f"Error fetching URL: HTTP {e.response.status_code}"
        except httpx.RequestError as e:
            return f"Error fetching URL: {e}"

    yield FunctionInfo.from_fn(_read, description=config.description)

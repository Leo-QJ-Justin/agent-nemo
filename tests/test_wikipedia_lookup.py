"""Tests for the Wikipedia lookup tool's response formatting."""

from agent_nemo.wikipedia_lookup import format_wikipedia_response


def test_format_wikipedia_response_success():
    """Formats a complete Wikipedia response with all fields."""
    raw = {
        "title": "Python (programming language)",
        "extract": "Python is a high-level programming language.",
        "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Python_(programming_language)"}},
    }
    result = format_wikipedia_response(raw)
    assert "Python (programming language)" in result
    assert "high-level programming language" in result
    assert "https://en.wikipedia.org" in result


def test_format_wikipedia_response_missing_fields():
    """Handles a response with only a title and no other fields."""
    raw = {"title": "Test"}
    result = format_wikipedia_response(raw)
    assert "Test" in result


def test_format_wikipedia_response_not_found():
    """Returns a not-found message for missing articles."""
    raw = {"title": "Not found.", "type": "https://mediawiki.org/wiki/HyperSwitch/errors/not_found"}
    result = format_wikipedia_response(raw)
    assert "not found" in result.lower()

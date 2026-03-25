"""Tests for the webpage reader tool's HTML text extraction."""

from agent_nemo.webpage_reader import extract_text_from_html


def test_extract_text_basic():
    """Extracts plain text from simple HTML."""
    html = "<html><body><p>Hello world</p></body></html>"
    result = extract_text_from_html(html, max_chars=5000)
    assert "Hello world" in result


def test_extract_text_strips_scripts():
    """Removes script tags and their content."""
    html = "<html><body><script>alert('x')</script><p>Content here</p></body></html>"
    result = extract_text_from_html(html, max_chars=5000)
    assert "alert" not in result
    assert "Content here" in result


def test_extract_text_strips_styles():
    """Removes style tags and their content."""
    html = "<html><body><style>.x{color:red}</style><p>Visible text</p></body></html>"
    result = extract_text_from_html(html, max_chars=5000)
    assert "color" not in result
    assert "Visible text" in result


def test_extract_text_truncation():
    """Truncates long content to max_chars with ellipsis."""
    html = "<html><body><p>" + "a" * 100 + "</p></body></html>"
    result = extract_text_from_html(html, max_chars=50)
    assert len(result) <= 53  # 50 + "..."


def test_extract_text_empty():
    """Returns empty string for body-less HTML."""
    html = "<html><body></body></html>"
    result = extract_text_from_html(html, max_chars=5000)
    assert result.strip() == ""

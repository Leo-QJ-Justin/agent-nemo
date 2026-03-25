"""Tests for the calculator tool's expression evaluation logic."""

from agent_nemo.calculator import evaluate_expression


def test_basic_arithmetic():
    """Evaluates simple addition."""
    assert evaluate_expression("2 + 3") == "5"


def test_multiplication():
    """Evaluates multiplication with larger numbers."""
    assert evaluate_expression("245 * 17") == "4165"


def test_division():
    """Evaluates division, returning whole number without decimal."""
    assert evaluate_expression("100 / 4") == "25"


def test_complex_expression():
    """Evaluates an expression with parentheses and mixed operators."""
    assert evaluate_expression("(10 + 5) * 3 - 2") == "43"


def test_division_by_zero():
    """Returns an error message for division by zero."""
    result = evaluate_expression("1 / 0")
    assert "error" in result.lower()


def test_invalid_expression():
    """Returns an error message for non-mathematical input."""
    result = evaluate_expression("import os")
    assert "error" in result.lower()

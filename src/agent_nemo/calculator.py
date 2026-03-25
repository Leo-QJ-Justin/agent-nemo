"""Safe math expression evaluator tool for NAT.

Evaluates arithmetic expressions using ``numexpr`` for sandboxed execution.
Registered as NAT function type ``calculator``.

Example YAML config::

    functions:
      calculator:
        _type: calculator
"""

import logging

import numexpr
from pydantic import Field

from nat.builder.builder import Builder
from nat.builder.function_info import FunctionInfo
from nat.cli.register_workflow import register_function
from nat.data_models.function import FunctionBaseConfig

logger = logging.getLogger(__name__)


def evaluate_expression(expression: str) -> str:
    """Evaluates a mathematical expression safely using numexpr.

    Args:
        expression: A math expression string (e.g. ``"245 * 17"``).

    Returns:
        The result as a string. Whole-number floats are returned without
        a decimal point (e.g. ``"25"`` not ``"25.0"``). Returns an error
        message for invalid expressions.
    """
    try:
        result = numexpr.evaluate(expression)
        value = result.item()
        if isinstance(value, float) and value == int(value):
            return str(int(value))
        return str(value)
    except Exception as e:
        return f"Error evaluating expression: {e}"


class CalculatorConfig(FunctionBaseConfig, name="calculator"):
    """Configuration for the calculator tool.

    Attributes:
        description: Tool description shown to the agent for tool selection.
    """

    description: str = Field(
        default="Evaluate a mathematical expression. Supports arithmetic operations: +, -, *, /, ** (power), and parentheses.",
    )


@register_function(config_type=CalculatorConfig)
async def calculator_function(config: CalculatorConfig, builder: Builder):
    """Registers the calculator tool with NAT.

    Args:
        config: Tool configuration from YAML.
        builder: NAT builder instance.

    Yields:
        FunctionInfo wrapping the expression evaluator.
    """

    async def _calculate(expression: str) -> str:
        """Evaluates a math expression and returns the result.

        Args:
            expression: A math expression string.

        Returns:
            The computed result as a string, or an error message.
        """
        return evaluate_expression(expression)

    yield FunctionInfo.from_fn(_calculate, description=config.description)

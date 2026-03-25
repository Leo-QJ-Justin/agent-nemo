"""NAT component discovery module.

This module is referenced by the ``nat.components`` entry-point in
``pyproject.toml``. Importing it triggers all ``@register_function``
decorators in the tool modules, making them available to NAT workflows.
"""

import agent_nemo.tavily_search  # noqa: F401
import agent_nemo.wikipedia_lookup  # noqa: F401
import agent_nemo.calculator  # noqa: F401
import agent_nemo.webpage_reader  # noqa: F401

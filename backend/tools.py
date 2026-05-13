from langchain_core.tools import tool


@tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers and return the result."""
    return a + b


@tool
def subtract_numbers(a: float, b: float) -> float:
    """Subtract b from a and return the result."""
    return a - b


@tool
def multiply_numbers(a: float, b: float) -> float:
    """Multiply two numbers and return the result."""
    return a * b


TOOLS = [add_numbers, subtract_numbers, multiply_numbers]
TOOLS_BY_NAME = {tool.name: tool for tool in TOOLS}

"""Helpers that several parsers share."""

import operator


OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}


def number(text):
    return float(text) if "." in text or "e" in text or "E" in text else int(text)


def unquote(text):
    return text[1:-1]


def fold(items):
    """Apply `[value, operator, value, ...]` from left to right."""
    result = items[0]
    for i in range(1, len(items), 2):
        result = OPS[items[i]](result, items[i + 1])
    return result


STRING_RE = r'"(?:[^"\\]|\\.)*"'


NUMBER_RE = r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?"

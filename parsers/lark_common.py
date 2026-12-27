"""Grammars and actions that Swiftlet and Lark both use."""


LR_JSON = r"""
start: value
?value: object | array | string | number
    | "true" -> true
    | "false" -> false
    | "null" -> null
object: "{" pair ("," pair)* "}" | "{" "}"
array: "[" value ("," value)* "]" | "[" "]"
pair: string ":" value
string: STRING
number: NUMBER
STRING: /"(?:[^"\\]|\\.)*"/
NUMBER: /-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/
WS: /[ \t\r\n]+/
%ignore WS
"""


LR_ARITHMETIC = r"""
start: expr
?expr: expr "+" term -> add
    | expr "-" term -> sub
    | term
?term: term "*" atom -> mul
    | term "/" atom -> div
    | atom
atom: INT
INT: /[0-9]+/
WS: /[ \t\r\n]+/
%ignore WS
"""


def rule_methods():
    """The actions of Swiftlet and Lark. Both get the children of a rule as a list."""
    return {
        "start": lambda self, c: c[0],
        "string": lambda self, c: c[0],
        "number": lambda self, c: c[0],
        "atom": lambda self, c: c[0],
        "true": lambda self, c: True,
        "false": lambda self, c: False,
        "null": lambda self, c: None,
        "object": lambda self, c: dict(c),
        "array": lambda self, c: c,
        "pair": lambda self, c: (c[0], c[1]),
        "add": lambda self, c: c[0] + c[1],
        "sub": lambda self, c: c[0] - c[1],
        "mul": lambda self, c: c[0] * c[1],
        "div": lambda self, c: c[0] / c[1],
    }

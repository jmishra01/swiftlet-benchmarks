"""parsimonious, a PEG library."""

from .common import fold, number


def parsimonious_json():
    from parsimonious import Grammar, NodeVisitor

    grammar = Grammar(r"""
        start    = ws value
        value    = (string / number / object / array / true / false / null) ws
        object   = "{" ws (pair (comma pair)*)? "}"
        array    = "[" ws (value (comma value)*)? "]"
        pair     = string ws ":" ws value
        comma    = "," ws
        string   = ~'"(?:[^"\\\\]|\\\\.)*"'
        number   = ~"-?[0-9]+(?:[.][0-9]+)?(?:[eE][+-]?[0-9]+)?"
        true     = "true"
        false    = "false"
        null     = "null"
        ws       = ~"[ \t\r\n]*"
    """)

    def items(optional):
        if not isinstance(optional, list):
            return []
        first, rest = optional[0]
        more = [pair[1] for pair in rest] if isinstance(rest, list) else []
        return [first, *more]

    class Visitor(NodeVisitor):
        def visit_start(self, node, c):
            return c[1]

        def visit_value(self, node, c):
            return c[0][0]

        def visit_object(self, node, c):
            return dict(items(c[2]))

        def visit_array(self, node, c):
            return items(c[2])

        def visit_pair(self, node, c):
            return (c[0], c[4])

        def visit_string(self, node, c):
            return node.text[1:-1]

        def visit_number(self, node, c):
            return number(node.text)

        def visit_true(self, node, c):
            return True

        def visit_false(self, node, c):
            return False

        def visit_null(self, node, c):
            return None

        def generic_visit(self, node, c):
            return c or node

    visitor = Visitor()
    return lambda text: visitor.visit(grammar.parse(text))


def parsimonious_arithmetic():
    from parsimonious import Grammar, NodeVisitor

    grammar = Grammar(r"""
        start   = ws expr
        expr    = term (addop term)*
        term    = integer (mulop integer)*
        addop   = ~"[+-]" ws
        mulop   = ~"[*/]" ws
        integer = ~"[0-9]+" ws
        ws      = ~"[ \t\r\n]*"
    """)

    class Visitor(NodeVisitor):
        def visit_start(self, node, c):
            return c[1]

        def visit_expr(self, node, c):
            first, rest = c
            pairs = rest if isinstance(rest, list) else []
            return fold([first, *(x for pair in pairs for x in pair)])

        visit_term = visit_expr

        def visit_addop(self, node, c):
            return node.text[0]

        visit_mulop = visit_addop

        def visit_integer(self, node, c):
            return int(node.text)

        def generic_visit(self, node, c):
            return c or node

    visitor = Visitor()
    return lambda text: visitor.visit(grammar.parse(text))


PARSERS = [
    ("parsimonious", "parsimonious", parsimonious_json, parsimonious_arithmetic),
]

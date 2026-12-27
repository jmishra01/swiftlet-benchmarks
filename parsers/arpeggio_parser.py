"""Arpeggio, a PEG library."""

from .common import NUMBER_RE, STRING_RE, fold, number


def arpeggio_json():
    from arpeggio import (EOF, Optional, ParserPython, PTNodeVisitor, RegExMatch, ZeroOrMore,
                          visit_parse_tree)

    def string():
        return RegExMatch(STRING_RE)

    def num():
        return RegExMatch(NUMBER_RE)

    def true():
        return "true"

    def false():
        return "false"

    def null():
        return "null"

    def value():
        return [string, num, obj, array, true, false, null]

    def pair():
        return string, ":", value

    def obj():
        return "{", Optional(pair, ZeroOrMore(",", pair)), "}"

    def array():
        return "[", Optional(value, ZeroOrMore(",", value)), "]"

    def document():
        return value, EOF

    class Visitor(PTNodeVisitor):
        def visit_string(self, node, c):
            return node.value[1:-1]

        def visit_num(self, node, c):
            return number(node.value)

        def visit_true(self, node, c):
            return True

        def visit_false(self, node, c):
            return False

        def visit_null(self, node, c):
            # Arpeggio drops children that are `None`, so a marker stands in for it.
            return NULL

        def visit_value(self, node, c):
            return c[0]

        def visit_pair(self, node, c):
            return (c[0], None if c[1] is NULL else c[1])

        def visit_obj(self, node, c):
            return dict(list(c))

        def visit_array(self, node, c):
            return [None if x is NULL else x for x in c]

        def visit_document(self, node, c):
            return c[0]

    NULL = object()
    parser = ParserPython(document)
    visitor = Visitor()
    return lambda text: visit_parse_tree(parser.parse(text), visitor)


def arpeggio_arithmetic():
    from arpeggio import (EOF, ParserPython, PTNodeVisitor, RegExMatch, ZeroOrMore,
                          visit_parse_tree)

    def integer():
        return RegExMatch(r"[0-9]+")

    def addop():
        return RegExMatch(r"[+-]")

    def mulop():
        return RegExMatch(r"[*/]")

    def term():
        return integer, ZeroOrMore(mulop, integer)

    def expr():
        return term, ZeroOrMore(addop, term)

    def document():
        return expr, EOF

    class Visitor(PTNodeVisitor):
        def visit_integer(self, node, c):
            return int(node.value)

        def visit_addop(self, node, c):
            return node.value

        visit_mulop = visit_addop

        def visit_term(self, node, c):
            return fold(c)

        visit_expr = visit_term

        def visit_document(self, node, c):
            return c[0]

    parser = ParserPython(document)
    visitor = Visitor()
    return lambda text: visit_parse_tree(parser.parse(text), visitor)


PARSERS = [
    ("Arpeggio", "arpeggio", arpeggio_json, arpeggio_arithmetic),
]

"""SLY, an LALR generator."""

from .common import OPS, number


def sly_json():
    from sly import Lexer, Parser

    class JsonLexer(Lexer):
        tokens = {STRING, NUMBER, TRUE, FALSE, NULL}  # noqa: F821
        literals = {"{", "}", "[", "]", ":", ","}
        ignore = " \t\r\n"
        STRING = r'"(?:[^"\\]|\\.)*"'
        NUMBER = r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?"
        TRUE = "true"
        FALSE = "false"
        NULL = "null"

    class JsonParser(Parser):
        tokens = JsonLexer.tokens
        start = "value"

        @_("STRING")  # noqa: F821
        def value(self, p):
            return p[0][1:-1]

        @_("NUMBER")  # noqa: F821
        def value(self, p):  # noqa: F811
            return number(p[0])

        @_("TRUE")  # noqa: F821
        def value(self, p):  # noqa: F811
            return True

        @_("FALSE")  # noqa: F821
        def value(self, p):  # noqa: F811
            return False

        @_("NULL")  # noqa: F821
        def value(self, p):  # noqa: F811
            return None

        @_("object", "array")  # noqa: F821
        def value(self, p):  # noqa: F811
            return p[0]

        @_('"{" "}"')  # noqa: F821
        def object(self, p):
            return {}

        @_('"{" pairs "}"')  # noqa: F821
        def object(self, p):  # noqa: F811
            return dict(p[1])

        @_('"[" "]"')  # noqa: F821
        def array(self, p):
            return []

        @_('"[" values "]"')  # noqa: F821
        def array(self, p):  # noqa: F811
            return p[1]

        @_("pair")  # noqa: F821
        def pairs(self, p):
            return [p[0]]

        @_('pairs "," pair')  # noqa: F821
        def pairs(self, p):  # noqa: F811
            p[0].append(p[2])
            return p[0]

        @_("value")  # noqa: F821
        def values(self, p):
            return [p[0]]

        @_('values "," value')  # noqa: F821
        def values(self, p):  # noqa: F811
            p[0].append(p[2])
            return p[0]

        @_('STRING ":" value')  # noqa: F821
        def pair(self, p):
            return (p[0][1:-1], p[2])

    lexer, parser = JsonLexer(), JsonParser()
    return lambda text: parser.parse(lexer.tokenize(text))


def sly_arithmetic():
    from sly import Lexer, Parser

    class ArithmeticLexer(Lexer):
        tokens = {INT}  # noqa: F821
        literals = {"+", "-", "*", "/"}
        ignore = " \t\r\n"
        INT = r"[0-9]+"

    class ArithmeticParser(Parser):
        tokens = ArithmeticLexer.tokens
        start = "expr"

        @_('expr "+" term', 'expr "-" term')  # noqa: F821
        def expr(self, p):
            return OPS[p[1]](p[0], p[2])

        @_("term")  # noqa: F821
        def expr(self, p):  # noqa: F811
            return p[0]

        @_('term "*" INT', 'term "/" INT')  # noqa: F821
        def term(self, p):
            return OPS[p[1]](p[0], int(p[2]))

        @_("INT")  # noqa: F821
        def term(self, p):  # noqa: F811
            return int(p[0])

    lexer, parser = ArithmeticLexer(), ArithmeticParser()
    return lambda text: parser.parse(lexer.tokenize(text))


PARSERS = [
    ("SLY", "sly", sly_json, sly_arithmetic),
]

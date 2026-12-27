"""rply, an LR generator."""

from .common import NUMBER_RE, OPS, STRING_RE, number


def rply_json():
    from rply import LexerGenerator, ParserGenerator

    lg = LexerGenerator()
    tokens = [("STRING", STRING_RE), ("NUMBER", NUMBER_RE), ("TRUE", "true"), ("FALSE", "false"),
              ("NULL", "null"), ("{", r"\{"), ("}", r"\}"), ("[", r"\["), ("]", r"\]"),
              (":", ":"), (",", ",")]
    for name, pattern in tokens:
        lg.add(name, pattern)
    lg.ignore(r"[ \t\r\n]+")
    pg = ParserGenerator([name for name, _ in tokens])

    @pg.production("value : STRING")
    def string(p):
        return p[0].value[1:-1]

    @pg.production("value : NUMBER")
    def num(p):
        return number(p[0].value)

    @pg.production("value : TRUE")
    def true(p):
        return True

    @pg.production("value : FALSE")
    def false(p):
        return False

    @pg.production("value : NULL")
    def null(p):
        return None

    @pg.production("value : object")
    @pg.production("value : array")
    def compound(p):
        return p[0]

    @pg.production("object : { }")
    def empty_object(p):
        return {}

    @pg.production("object : { pairs }")
    def obj(p):
        return dict(p[1])

    @pg.production("array : [ ]")
    def empty_array(p):
        return []

    @pg.production("array : [ values ]")
    def array(p):
        return p[1]

    @pg.production("pairs : pair")
    @pg.production("values : value")
    def first(p):
        return [p[0]]

    @pg.production("pairs : pairs , pair")
    @pg.production("values : values , value")
    def rest(p):
        p[0].append(p[2])
        return p[0]

    @pg.production("pair : STRING : value")
    def pair(p):
        return (p[0].value[1:-1], p[2])

    lexer, parser = lg.build(), pg.build()
    return lambda text: parser.parse(lexer.lex(text))


def rply_arithmetic():
    from rply import LexerGenerator, ParserGenerator

    lg = LexerGenerator()
    tokens = [("INT", r"[0-9]+"), ("+", r"\+"), ("-", "-"), ("*", r"\*"), ("/", "/")]
    for name, pattern in tokens:
        lg.add(name, pattern)
    lg.ignore(r"[ \t\r\n]+")
    pg = ParserGenerator([name for name, _ in tokens])

    @pg.production("expr : expr + term")
    @pg.production("expr : expr - term")
    def expr(p):
        return OPS[p[1].value](p[0], p[2])

    @pg.production("expr : term")
    def single(p):
        return p[0]

    @pg.production("term : term * INT")
    @pg.production("term : term / INT")
    def term(p):
        return OPS[p[1].value](p[0], int(p[2].value))

    @pg.production("term : INT")
    def integer(p):
        return int(p[0].value)

    lexer, parser = lg.build(), pg.build()
    return lambda text: parser.parse(lexer.lex(text))


PARSERS = [
    ("rply", "rply", rply_json, rply_arithmetic),
]

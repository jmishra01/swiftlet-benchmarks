"""TatSu, a PEG library."""

from .common import fold, number


def tatsu_json():
    import tatsu

    model = tatsu.compile(r"""
        @@grammar::Json
        start  = value $ ;
        value  = string | number | object | array | true | false | null ;
        object = '{' @:','.{pair} '}' ;
        array  = '[' @:','.{value} ']' ;
        pair   = string ':' value ;
        string = /"(?:[^"\\]|\\.)*"/ ;
        number = /-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/ ;
        true   = 'true' ;
        false  = 'false' ;
        null   = 'null' ;
    """)

    class Actions:
        def start(self, ast):
            return ast

        def string(self, ast):
            return ast[1:-1]

        def number(self, ast):
            return number(ast)

        def true(self, ast):
            return True

        def false(self, ast):
            return False

        def null(self, ast):
            return None

        def object(self, ast):
            return dict(ast)

        def array(self, ast):
            return list(ast)

        def pair(self, ast):
            return (ast[0], ast[2])

    actions = Actions()
    return lambda text: model.parse(text, semantics=actions)


def tatsu_arithmetic():
    import tatsu

    model = tatsu.compile(r"""
        @@grammar::Arithmetic
        start  = expr $ ;
        expr   = term {addop term} ;
        term   = number {mulop number} ;
        addop  = '+' | '-' ;
        mulop  = '*' | '/' ;
        number = /[0-9]+/ ;
    """)

    def chain(ast):
        first, rest = ast
        return fold([first, *(x for pair in rest for x in pair)])

    class Actions:
        def number(self, ast):
            return int(ast)

        def expr(self, ast):
            return chain(ast)

        def term(self, ast):
            return chain(ast)

    actions = Actions()
    return lambda text: model.parse(text, semantics=actions)


PARSERS = [
    ("TatSu", "tatsu", tatsu_json, tatsu_arithmetic),
]

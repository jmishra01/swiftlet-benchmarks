"""PLY, an LALR generator."""

import sys
import tempfile
import time
from types import SimpleNamespace

from .common import OPS, number


def ply_lexer(name):
    """Build a lexer from the `t_` names of the caller. PLY's check of those names looks at the
    whole file, which has two lexers, so it is turned off."""
    import ply.lex

    caller = sys._getframe(1)
    with tempfile.TemporaryDirectory() as directory:
        return ply.lex.lex(module=SimpleNamespace(__module__=__name__, **caller.f_locals), optimize=True,
                           lextab=f"lextab_{name}_{time.monotonic_ns()}", outputdir=directory)


def ply_json():
    import ply.lex
    import ply.yacc

    tokens = ("STRING", "NUMBER", "TRUE", "FALSE", "NULL")  # noqa: F841 (PLY reads it)
    literals = "{}[]:,"  # noqa: F841 (PLY reads it)
    t_ignore = " \t\r\n"  # noqa: F841 (PLY reads it)

    def t_STRING(t):
        r'"(?:[^"\\]|\\.)*"'
        t.value = t.value[1:-1]
        return t

    def t_NUMBER(t):
        r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?"
        t.value = number(t.value)
        return t

    def t_TRUE(t):
        r"true"
        t.value = True
        return t

    def t_FALSE(t):
        r"false"
        t.value = False
        return t

    def t_NULL(t):
        r"null"
        t.value = None
        return t

    def t_error(t):
        raise SyntaxError(t.value[:20])

    def p_value(p):
        """value : STRING
                 | NUMBER
                 | TRUE
                 | FALSE
                 | NULL
                 | object
                 | array"""
        p[0] = p[1]

    def p_object(p):
        """object : '{' '}'
                  | '{' pairs '}'"""
        p[0] = dict(p[2]) if len(p) == 4 else {}

    def p_array(p):
        """array : '[' ']'
                 | '[' values ']'"""
        p[0] = p[2] if len(p) == 4 else []

    def p_pairs(p):
        """pairs : pair
                 | pairs ',' pair"""
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[1].append(p[3])
            p[0] = p[1]

    def p_values(p):
        """values : value
                  | values ',' value"""
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[1].append(p[3])
            p[0] = p[1]

    def p_pair(p):
        """pair : STRING ':' value"""
        p[0] = (p[1], p[3])

    def p_error(p):
        raise SyntaxError(repr(p))

    lexer = ply_lexer("json")
    parser = ply.yacc.yacc(start="value", write_tables=False, debug=False,
                           errorlog=ply.yacc.NullLogger())
    return lambda text: parser.parse(text, lexer=lexer.clone())


def ply_arithmetic():
    import ply.lex
    import ply.yacc

    tokens = ("INT",)  # noqa: F841 (PLY reads it)
    literals = "+-*/"  # noqa: F841 (PLY reads it)
    t_ignore = " \t\r\n"  # noqa: F841 (PLY reads it)

    def t_INT(t):
        r"[0-9]+"
        t.value = int(t.value)
        return t

    def t_error(t):
        raise SyntaxError(t.value[:20])

    def p_expr(p):
        """expr : expr '+' term
                | expr '-' term
                | term"""
        p[0] = p[1] if len(p) == 2 else OPS[p[2]](p[1], p[3])

    def p_term(p):
        """term : term '*' INT
                | term '/' INT
                | INT"""
        p[0] = p[1] if len(p) == 2 else OPS[p[2]](p[1], p[3])

    def p_error(p):
        raise SyntaxError(repr(p))

    lexer = ply_lexer("arithmetic")
    parser = ply.yacc.yacc(start="expr", write_tables=False, debug=False,
                           errorlog=ply.yacc.NullLogger())
    return lambda text: parser.parse(text, lexer=lexer.clone())


PARSERS = [
    ("PLY", "ply", ply_json, ply_arithmetic),
]

"""funcparserlib, parser combinators."""

from .common import NUMBER_RE, STRING_RE, fold, number, unquote


def funcparserlib_json():
    from funcparserlib.lexer import TokenSpec, make_tokenizer
    from funcparserlib.parser import finished, forward_decl, many, maybe, tok

    tokenize = make_tokenizer(
        [
            TokenSpec("space", r"[ \t\r\n]+"),
            TokenSpec("string", STRING_RE),
            TokenSpec("number", NUMBER_RE),
            TokenSpec("name", r"true|false|null"),
            TokenSpec("op", r"[{}\[\]:,]"),
        ]
    )

    def op(c):
        return -tok("op", c)

    def items(first_and_rest):
        if first_and_rest is None:
            return []
        first, rest = first_and_rest
        return [first, *rest]

    value = forward_decl()
    string = tok("string") >> unquote
    pair = string + op(":") + value >> tuple
    obj = op("{") + maybe(pair + many(op(",") + pair)) + op("}") >> (lambda x: dict(items(x)))
    array = op("[") + maybe(value + many(op(",") + value)) + op("]") >> items
    value.define(
        string
        | (tok("number") >> number)
        | obj
        | array
        | (tok("name", "true") >> (lambda _: True))
        | (tok("name", "false") >> (lambda _: False))
        | (tok("name", "null") >> (lambda _: None))
    )
    document = value + -finished
    return lambda text: document.parse([t for t in tokenize(text) if t.type != "space"])


def funcparserlib_arithmetic():
    from funcparserlib.lexer import TokenSpec, make_tokenizer
    from funcparserlib.parser import finished, many, tok

    tokenize = make_tokenizer(
        [
            TokenSpec("space", r"[ \t\r\n]+"),
            TokenSpec("int", r"[0-9]+"),
            TokenSpec("op", r"[-+*/]"),
        ]
    )

    def chain(item, ops):
        sign = tok("op", ops[0]) | tok("op", ops[1])
        return item + many(sign + item) >> (
            lambda x: fold([x[0], *(y for pair in x[1] for y in pair)])
        )

    integer = tok("int") >> int
    document = chain(chain(integer, "*/"), "+-") + -finished
    return lambda text: document.parse([t for t in tokenize(text) if t.type != "space"])


PARSERS = [
    ("funcparserlib", "funcparserlib", funcparserlib_json, funcparserlib_arithmetic),
]

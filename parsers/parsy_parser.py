"""parsy, parser combinators."""

from .common import NUMBER_RE, STRING_RE, fold, number, unquote


def parsy_json():
    from parsy import forward_declaration, regex, string

    space = regex(r"[ \t\r\n]*")

    def lexeme(parser):
        return parser << space

    lb, rb, lk, rk, colon, comma = (lexeme(string(c)) for c in "{}[]:,")
    value = forward_declaration()
    quoted = lexeme(regex(STRING_RE)).map(unquote)
    num = lexeme(regex(NUMBER_RE)).map(number)
    true = lexeme(string("true")).result(True)
    false = lexeme(string("false")).result(False)
    null = lexeme(string("null")).result(None)
    pair = (quoted << colon).bind(lambda key: value.map(lambda item: (key, item)))
    obj = (lb >> pair.sep_by(comma) << rb).map(dict)
    array = lk >> value.sep_by(comma) << rk
    value.become(quoted | num | obj | array | true | false | null)
    return (space >> value).parse


def parsy_arithmetic():
    from parsy import regex, seq

    space = regex(r"[ \t\r\n]*")
    integer = regex(r"[0-9]+").map(int) << space

    def chain(item, ops):
        rest = seq(regex(ops) << space, item).many()
        return seq(item, rest).combine(
            lambda first, pairs: fold([first, *(x for pair in pairs for x in pair)])
        )

    return (space >> chain(chain(integer, r"[*/]"), r"[+-]")).parse


PARSERS = [
    ("parsy", "parsy", parsy_json, parsy_arithmetic),
]

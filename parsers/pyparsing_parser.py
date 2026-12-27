"""pyparsing, parser combinators."""

from .common import NUMBER_RE, STRING_RE, fold, number


def pyparsing_json():
    import pyparsing as pp

    value = pp.Forward()
    string = pp.Regex(STRING_RE).set_parse_action(lambda t: t[0][1:-1])
    num = pp.Regex(NUMBER_RE).set_parse_action(lambda t: number(t[0]))
    true = pp.Literal("true").set_parse_action(pp.replace_with(True))
    false = pp.Literal("false").set_parse_action(pp.replace_with(False))
    null = pp.Literal("null").set_parse_action(pp.replace_with(None))
    lb, rb, lk, rk, colon = map(pp.Suppress, "{}[]:")
    pair = (string + colon + value).set_parse_action(lambda t: [(t[0], t[1])])
    obj = lb + pp.Optional(pp.DelimitedList(pair)) + rb
    obj.set_parse_action(lambda t: [dict(t.as_list())])
    array = lk + pp.Optional(pp.DelimitedList(value)) + rk
    array.set_parse_action(lambda t: [t.as_list()])
    value <<= string | num | obj | array | true | false | null
    return lambda text: value.parse_string(text, parse_all=True)[0]


def pyparsing_arithmetic():
    import pyparsing as pp

    integer = pp.Regex(r"[0-9]+").set_parse_action(lambda t: int(t[0]))
    term = integer + pp.ZeroOrMore(pp.one_of("* /") + integer)
    term.set_parse_action(lambda t: fold(t))
    expr = term + pp.ZeroOrMore(pp.one_of("+ -") + term)
    expr.set_parse_action(lambda t: fold(t))
    return lambda text: expr.parse_string(text, parse_all=True)[0]


PARSERS = [
    ("pyparsing", "pyparsing", pyparsing_json, pyparsing_arithmetic),
]

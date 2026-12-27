"""Lark, with LALR and Earley."""

from .common import number
from .lark_common import LR_ARITHMETIC, LR_JSON, rule_methods


def lark_parser(grammar, algorithm, cython=False):
    import lark

    value = (lambda t: t.value) if cython else str
    methods = rule_methods()
    methods["string"] = lambda self, c: value(c[0])[1:-1]
    methods["number"] = lambda self, c: number(value(c[0]))
    methods["atom"] = lambda self, c: int(value(c[0]))
    # The tree of a long sum is deep, so the Earley tree needs the transformer that does not recurse.
    base = lark.Transformer if algorithm == "lalr" else lark.visitors.Transformer_NonRecursive
    actions = type("Actions", (base,), methods)()

    options = {}
    if cython:
        import lark_cython

        options["_plugins"] = lark_cython.plugins
    if algorithm == "lalr":
        # The transformer runs during parsing, so no tree is built.
        parser = lark.Lark(grammar, parser="lalr", transformer=actions, **options)
        return parser.parse
    parser = lark.Lark(grammar, parser="earley")
    return lambda text: actions.transform(parser.parse(text))


PARSERS = [
    ("Lark LALR", "lark",
     lambda: lark_parser(LR_JSON, "lalr"), lambda: lark_parser(LR_ARITHMETIC, "lalr")),
    ("Lark Earley", "lark",
     lambda: lark_parser(LR_JSON, "earley"), lambda: lark_parser(LR_ARITHMETIC, "earley")),
]

"""Swiftlet, with LALR and Earley."""

from .common import number, unquote
from .lark_common import LR_ARITHMETIC, LR_JSON, rule_methods


def swiftlet_parser(grammar, algorithm):
    import swiftlet

    actions = type("Actions", (swiftlet.Transformer,), rule_methods())(
        token_callback={"STRING": unquote, "NUMBER": number, "INT": int}
    )
    parser = swiftlet.Swiftlet(grammar, algorithm=algorithm, keep_all_tokens=False)
    return lambda text: parser.parse(text, transformer=actions)


PARSERS = [
    ("Swiftlet LALR", "swiftlet",
     lambda: swiftlet_parser(LR_JSON, "lalr"), lambda: swiftlet_parser(LR_ARITHMETIC, "lalr")),
    ("Swiftlet Earley", "swiftlet",
     lambda: swiftlet_parser(LR_JSON, "earley"), lambda: swiftlet_parser(LR_ARITHMETIC, "earley")),
]

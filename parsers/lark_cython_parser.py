"""Lark LALR with the compiled lexer and parser of lark-cython."""

from .lark_common import LR_ARITHMETIC, LR_JSON
from .lark_parser import lark_parser


PARSERS = [
    ("Lark LALR + lark-cython", "lark-cython",
     lambda: lark_parser(LR_JSON, "lalr", True), lambda: lark_parser(LR_ARITHMETIC, "lalr", True)),
]

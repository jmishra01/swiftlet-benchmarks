"""One module for each library. Each has a `PARSERS` list of
`(label, distribution on PyPI, factory for JSON, factory for arithmetic or None)`.
"""

from . import (
    swiftlet_parser,
    lark_parser,
    lark_cython_parser,
    pe_parser,
    ply_parser,
    sly_parser,
    rply_parser,
    funcparserlib_parser,
    parsy_parser,
    pyparsing_parser,
    parsimonious_parser,
    arpeggio_parser,
    textx_parser,
    tatsu_parser,
    antlr_parser,
    tree_sitter_parser,
    stdlib_parser,
)

LIBRARIES = [
    entry
    for module in (
        swiftlet_parser,
        lark_parser,
        lark_cython_parser,
        pe_parser,
        ply_parser,
        sly_parser,
        rply_parser,
        funcparserlib_parser,
        parsy_parser,
        pyparsing_parser,
        parsimonious_parser,
        arpeggio_parser,
        textx_parser,
        tatsu_parser,
        antlr_parser,
        tree_sitter_parser,
        stdlib_parser,
    )
    for entry in module.PARSERS
]

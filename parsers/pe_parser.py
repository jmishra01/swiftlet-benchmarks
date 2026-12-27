"""pe, a PEG library."""

from .common import fold, number


def pe_json():
    import pe
    from pe.actions import Constant, Pack

    parser = pe.compile(
        r"""
        Start  <- Spacing Value !.
        Value  <- Object / Array / String / Number / True / False / Null
        Object <- "{" Spacing (Pair ("," Spacing Pair)*)? "}" Spacing
        Pair   <- String ":" Spacing Value
        Array  <- "[" Spacing (Value ("," Spacing Value)*)? "]" Spacing
        String <- ["] ~( ("\\" . / ![\\"] .)* ) ["] Spacing
        Number <- ~( "-"? [0-9]+ ("." [0-9]+)? ([eE] [-+]? [0-9]+)? ) Spacing
        True   <- "true" Spacing
        False  <- "false" Spacing
        Null   <- "null" Spacing
        Spacing <- [ \t\r\n]*
        """,
        actions={
            "Object": lambda *pairs: dict(pairs),
            "Pair": lambda key, item: (key, item),
            "Array": Pack(list),
            "Number": number,
            "True": Constant(True),
            "False": Constant(False),
            "Null": Constant(None),
        },
        flags=pe.OPTIMIZE,
    )
    return lambda text: parser.match(text, flags=pe.STRICT | pe.MEMOIZE).value()


def pe_arithmetic():
    import pe

    parser = pe.compile(
        r"""
        Start   <- Spacing Expr !.
        Expr    <- Term (AddOp Term)*
        Term    <- Integer (MulOp Integer)*
        AddOp   <- ~[-+] Spacing
        MulOp   <- ~[*/] Spacing
        Integer <- ~([0-9]+) Spacing
        Spacing <- [ \t\r\n]*
        """,
        actions={
            "Expr": lambda *items: fold(items),
            "Term": lambda *items: fold(items),
            "Integer": int,
        },
        flags=pe.OPTIMIZE,
    )
    return lambda text: parser.match(text, flags=pe.STRICT | pe.MEMOIZE).value()


PARSERS = [
    ("pe", "pe", pe_json, pe_arithmetic),
]

"""textX, a language workbench built on Arpeggio."""

from .common import fold, number


def textx_json():
    from textx import metamodel_from_str

    model = metamodel_from_str(r"""
        Document: value=Value;
        Value: Obj | Arr | Str | Num | TrueLit | FalseLit | NullLit;
        Obj: '{' pairs*=Pair[','] '}';
        Arr: '[' values*=Value[','] ']';
        Pair: key=Str ':' value=Value;
        Str: /"(?:[^"\\]|\\.)*"/;
        Num: /-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/;
        TrueLit: 'true';
        FalseLit: 'false';
        NullLit: 'null';
    """)

    def convert(node):
        if isinstance(node, str):
            if node[0] == '"':
                return node[1:-1]
            if node == "true":
                return True
            if node == "false":
                return False
            if node == "null":
                return None
            return number(node)
        if type(node).__name__ == "Obj":
            return {pair.key[1:-1]: convert(pair.value) for pair in node.pairs}
        return [convert(item) for item in node.values]

    return lambda text: convert(model.model_from_str(text).value)


def textx_arithmetic():
    from textx import metamodel_from_str

    model = metamodel_from_str(r"""
        Expr: items=Term (items=AddOp items=Term)*;
        Term: items=INT (items=MulOp items=INT)*;
        AddOp: '+' | '-';
        MulOp: '*' | '/';
    """)

    def convert(node):
        return fold([x if isinstance(x, (int, str)) else convert(x) for x in node.items])

    return lambda text: convert(model.model_from_str(text))


PARSERS = [
    ("textX", "textX", textx_json, textx_arithmetic),
]

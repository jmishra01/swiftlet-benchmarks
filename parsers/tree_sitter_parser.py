"""tree-sitter, with its prebuilt JSON grammar."""

from .common import number


def tree_sitter_json():
    import tree_sitter
    import tree_sitter_json as grammar

    parser = tree_sitter.Parser(tree_sitter.Language(grammar.language()))

    def convert(node):
        kind = node.type
        if kind == "object":
            return {
                convert(pair.child_by_field_name("key")): convert(pair.child_by_field_name("value"))
                for pair in node.named_children
            }
        if kind == "array":
            return [convert(child) for child in node.named_children]
        if kind == "string":
            return node.text[1:-1].decode()
        if kind == "number":
            return number(node.text.decode())
        return {"true": True, "false": False, "null": None}[kind]

    def parse(text):
        root = parser.parse(text.encode()).root_node
        if root.has_error:
            raise SyntaxError("tree-sitter error")
        return convert(root.named_children[0])

    return parse


PARSERS = [
    ("tree-sitter (C, JSON only)", "tree-sitter", tree_sitter_json, None),
]

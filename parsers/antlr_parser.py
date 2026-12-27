"""ANTLR4. It needs Java and the tool jar, given by ANTLR_JAR."""

import atexit
import functools
import importlib
import os
import shutil
import subprocess
import sys
import tempfile

from .common import fold, number


@functools.cache
def antlr_generate(name):
    """Run the ANTLR tool, which is a build step, and import the Python code that it writes."""
    jar = os.environ.get("ANTLR_JAR")
    if not jar:
        raise RuntimeError("set ANTLR_JAR to the path of the ANTLR tool jar")
    directory = tempfile.mkdtemp(prefix="antlr-")
    atexit.register(shutil.rmtree, directory, ignore_errors=True)
    shutil.copy(os.path.join(os.path.dirname(__file__), "grammars", f"{name}.g4"), directory)
    subprocess.run(
        ["java", "-jar", os.path.abspath(jar), "-Dlanguage=Python3", "-visitor", "-no-listener",
         f"{name}.g4"],
        cwd=directory, check=True,
    )
    sys.path.append(directory)
    return tuple(
        getattr(importlib.import_module(f"{name}{kind}"), f"{name}{kind}")
        for kind in ("Lexer", "Parser", "Visitor")
    )


def antlr_parser(lexer_class, parser_class, visitor):
    from antlr4 import CommonTokenStream, InputStream
    from antlr4.error.ErrorStrategy import BailErrorStrategy

    def parse(text):
        parser = parser_class(CommonTokenStream(lexer_class(InputStream(text))))
        parser._errHandler = BailErrorStrategy()
        return visitor.visit(parser.document())

    return parse


def antlr_json():
    from antlr4 import TerminalNode

    lexer_class, parser_class, base = antlr_generate("AntlrJson")

    class Visitor(base):
        def visitDocument(self, ctx):
            return self.visit(ctx.value())

        def visitValue(self, ctx):
            child = ctx.getChild(0)
            if not isinstance(child, TerminalNode):
                return self.visit(child)
            text = child.symbol.text
            if text[0] == '"':
                return text[1:-1]
            if text == "true":
                return True
            if text == "false":
                return False
            if text == "null":
                return None
            return number(text)

        def visitObj(self, ctx):
            return dict(self.visit(pair) for pair in ctx.pair())

        def visitArr(self, ctx):
            return [self.visit(item) for item in ctx.value()]

        def visitPair(self, ctx):
            return (ctx.STRING().symbol.text[1:-1], self.visit(ctx.value()))

    return antlr_parser(lexer_class, parser_class, Visitor())


def antlr_arithmetic():
    from antlr4 import TerminalNode

    lexer_class, parser_class, base = antlr_generate("AntlrArithmetic")

    class Visitor(base):
        def visitDocument(self, ctx):
            return self.visit(ctx.expr())

        def visitExpr(self, ctx):
            return fold([
                child.symbol.text if isinstance(child, TerminalNode) else self.visit(child)
                for child in ctx.children
            ])

        def visitTerm(self, ctx):
            words = [child.symbol.text for child in ctx.children]
            words[::2] = map(int, words[::2])
            return fold(words)

    return antlr_parser(lexer_class, parser_class, Visitor())


PARSERS = [
    ("ANTLR4", "antlr4-python3-runtime", antlr_json, antlr_arithmetic),
]

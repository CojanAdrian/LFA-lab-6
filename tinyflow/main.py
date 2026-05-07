from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from tinyflow.ast_printer import ASTPrinter
    from tinyflow.interpreter import Interpreter
    from tinyflow.lexer import Lexer
    from tinyflow.parser import Parser
    from tinyflow.tokens import TokenType
else:
    from .ast_printer import ASTPrinter
    from .interpreter import Interpreter
    from .lexer import Lexer
    from .parser import Parser
    from .tokens import TokenType


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the TinyFlow lexer/parser/AST demo.")
    parser.add_argument("file", nargs="?", type=Path, default=Path("examples/sample.tf"), help="Path to a .tf source file.")
    parser.add_argument("--tokens", action="store_true", help="Print scanned tokens.")
    parser.add_argument("--ast", action="store_true", help="Print the AST.")
    parser.add_argument("--run", action="store_true", help="Execute the program.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    source = args.file.read_text(encoding="utf-8")
    tokens = Lexer(source).scan_tokens()
    program = Parser(tokens).parse()

    if args.tokens:
        for token in tokens:
            if token.type != TokenType.EOF:
                print(f"{token.location():>18}  {token.type.name:<14} {token.lexeme!r}")

    if args.ast:
        print(ASTPrinter().print(program))

    if args.run or not (args.tokens or args.ast):
        for line in Interpreter().execute(program):
            print(line)


if __name__ == "__main__":
    main()

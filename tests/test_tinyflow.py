import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tinyflow.ast_printer import ASTPrinter
from tinyflow.interpreter import Interpreter
from tinyflow.lexer import Lexer
from tinyflow.parser import Parser
from tinyflow.tokens import TokenType


class TinyFlowTests(unittest.TestCase):
    def parse(self, source):
        tokens = Lexer(source).scan_tokens()
        return Parser(tokens).parse()

    def test_lexer_classifies_tokens_with_types(self):
        tokens = Lexer('let score = 10.5; print score >= 10 and true;').scan_tokens()
        token_types = [token.type for token in tokens]

        self.assertIn(TokenType.LET, token_types)
        self.assertIn(TokenType.IDENTIFIER, token_types)
        self.assertIn(TokenType.FLOAT, token_types)
        self.assertIn(TokenType.GREATER_EQUAL, token_types)
        self.assertIn(TokenType.AND, token_types)
        self.assertIn(TokenType.TRUE, token_types)

    def test_parser_builds_ast_for_control_flow(self):
        program = self.parse(
            """
            let x = 1 + 2 * 3;
            if (x > 5) {
                print x;
            } else {
                print 0;
            }
            """
        )
        ast_text = ASTPrinter().print(program)

        self.assertIn("LetStatement name=x", ast_text)
        self.assertIn("IfStatement", ast_text)
        self.assertIn("Binary operator=*", ast_text)
        self.assertIn("Binary operator=>", ast_text)

    def test_interpreter_runs_assignments_and_loop(self):
        program = self.parse(
            """
            let i = 0;
            while (i < 3) {
                print i;
                i = i + 1;
            }
            """
        )

        self.assertEqual(Interpreter().execute(program), ["0", "1", "2"])


if __name__ == "__main__":
    unittest.main()

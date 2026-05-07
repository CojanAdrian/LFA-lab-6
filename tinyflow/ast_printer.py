from __future__ import annotations

from . import ast_nodes as ast


class ASTPrinter:
    """Creates a readable indented representation of a TinyFlow AST."""

    def print(self, program: ast.Program) -> str:
        lines = ["Program"]
        for statement in program.statements:
            self._statement(statement, lines, 1)
        return "\n".join(lines)

    def _statement(self, statement: ast.Statement, lines: list[str], level: int) -> None:
        if isinstance(statement, ast.LetStatement):
            self._line(lines, level, f"LetStatement name={statement.name}")
            self._expression(statement.initializer, lines, level + 1)
        elif isinstance(statement, ast.AssignStatement):
            self._line(lines, level, f"AssignStatement name={statement.name}")
            self._expression(statement.value, lines, level + 1)
        elif isinstance(statement, ast.PrintStatement):
            self._line(lines, level, "PrintStatement")
            self._expression(statement.expression, lines, level + 1)
        elif isinstance(statement, ast.IfStatement):
            self._line(lines, level, "IfStatement")
            self._line(lines, level + 1, "Condition")
            self._expression(statement.condition, lines, level + 2)
            self._line(lines, level + 1, "Then")
            self._block(statement.then_branch, lines, level + 2)
            if statement.else_branch is not None:
                self._line(lines, level + 1, "Else")
                self._block(statement.else_branch, lines, level + 2)
        elif isinstance(statement, ast.WhileStatement):
            self._line(lines, level, "WhileStatement")
            self._line(lines, level + 1, "Condition")
            self._expression(statement.condition, lines, level + 2)
            self._line(lines, level + 1, "Body")
            self._block(statement.body, lines, level + 2)
        elif isinstance(statement, ast.ExpressionStatement):
            self._line(lines, level, "ExpressionStatement")
            self._expression(statement.expression, lines, level + 1)
        else:
            self._line(lines, level, f"UnknownStatement {type(statement).__name__}")

    def _block(self, block: ast.Block, lines: list[str], level: int) -> None:
        self._line(lines, level, "Block")
        for statement in block.statements:
            self._statement(statement, lines, level + 1)

    def _expression(self, expression: ast.Expression, lines: list[str], level: int) -> None:
        if isinstance(expression, ast.Literal):
            self._line(lines, level, f"Literal value={expression.value!r}")
        elif isinstance(expression, ast.Variable):
            self._line(lines, level, f"Variable name={expression.name}")
        elif isinstance(expression, ast.Unary):
            self._line(lines, level, f"Unary operator={expression.operator}")
            self._expression(expression.right, lines, level + 1)
        elif isinstance(expression, ast.Binary):
            self._line(lines, level, f"Binary operator={expression.operator}")
            self._expression(expression.left, lines, level + 1)
            self._expression(expression.right, lines, level + 1)
        elif isinstance(expression, ast.Grouping):
            self._line(lines, level, "Grouping")
            self._expression(expression.expression, lines, level + 1)
        else:
            self._line(lines, level, f"UnknownExpression {type(expression).__name__}")

    def _line(self, lines: list[str], level: int, text: str) -> None:
        lines.append(f"{'  ' * level}{text}")


from __future__ import annotations

import operator
from dataclasses import dataclass, field

from . import ast_nodes as ast
from .errors import RuntimeTinyFlowError


@dataclass
class Environment:
    values: dict[str, object] = field(default_factory=dict)

    def define(self, name: str, value: object) -> None:
        if name in self.values:
            raise RuntimeTinyFlowError(f"Variable '{name}' is already defined.")
        self.values[name] = value

    def assign(self, name: str, value: object) -> None:
        if name not in self.values:
            raise RuntimeTinyFlowError(f"Cannot assign undefined variable '{name}'.")
        self.values[name] = value

    def get(self, name: str) -> object:
        if name not in self.values:
            raise RuntimeTinyFlowError(f"Undefined variable '{name}'.")
        return self.values[name]


class Interpreter:
    """Executes TinyFlow AST nodes after parsing."""

    BINARY_OPERATORS = {
        "+": operator.add,
        "-": operator.sub,
        "*": operator.mul,
        "/": operator.truediv,
        "%": operator.mod,
        ">": operator.gt,
        ">=": operator.ge,
        "<": operator.lt,
        "<=": operator.le,
        "==": operator.eq,
        "!=": operator.ne,
    }

    def __init__(self) -> None:
        self.environment = Environment()
        self.output: list[str] = []

    def execute(self, program: ast.Program) -> list[str]:
        for statement in program.statements:
            self._execute_statement(statement)
        return self.output

    def _execute_statement(self, statement: ast.Statement) -> None:
        if isinstance(statement, ast.LetStatement):
            self.environment.define(statement.name, self._evaluate(statement.initializer))
        elif isinstance(statement, ast.AssignStatement):
            self.environment.assign(statement.name, self._evaluate(statement.value))
        elif isinstance(statement, ast.PrintStatement):
            self.output.append(self._stringify(self._evaluate(statement.expression)))
        elif isinstance(statement, ast.IfStatement):
            branch = statement.then_branch if self._is_truthy(self._evaluate(statement.condition)) else statement.else_branch
            if branch is not None:
                self._execute_block(branch)
        elif isinstance(statement, ast.WhileStatement):
            guard = 0
            while self._is_truthy(self._evaluate(statement.condition)):
                self._execute_block(statement.body)
                guard += 1
                if guard > 10_000:
                    raise RuntimeTinyFlowError("Loop execution limit exceeded.")
        elif isinstance(statement, ast.ExpressionStatement):
            self._evaluate(statement.expression)
        else:
            raise RuntimeTinyFlowError(f"Unsupported statement: {type(statement).__name__}")

    def _execute_block(self, block: ast.Block) -> None:
        for statement in block.statements:
            self._execute_statement(statement)

    def _evaluate(self, expression: ast.Expression) -> object:
        if isinstance(expression, ast.Literal):
            return expression.value
        if isinstance(expression, ast.Variable):
            return self.environment.get(expression.name)
        if isinstance(expression, ast.Grouping):
            return self._evaluate(expression.expression)
        if isinstance(expression, ast.Unary):
            right = self._evaluate(expression.right)
            if expression.operator == "-":
                self._require_number(right, expression.operator)
                return -right
            if expression.operator == "!":
                return not self._is_truthy(right)
        if isinstance(expression, ast.Binary):
            return self._evaluate_binary(expression)
        raise RuntimeTinyFlowError(f"Unsupported expression: {type(expression).__name__}")

    def _evaluate_binary(self, expression: ast.Binary) -> object:
        if expression.operator == "and":
            return self._is_truthy(self._evaluate(expression.left)) and self._is_truthy(self._evaluate(expression.right))
        if expression.operator == "or":
            return self._is_truthy(self._evaluate(expression.left)) or self._is_truthy(self._evaluate(expression.right))

        left = self._evaluate(expression.left)
        right = self._evaluate(expression.right)

        if expression.operator in {"+", "-", "*", "/", "%", ">", ">=", "<", "<="}:
            self._require_number(left, expression.operator)
            self._require_number(right, expression.operator)

        try:
            return self.BINARY_OPERATORS[expression.operator](left, right)
        except KeyError as exc:
            raise RuntimeTinyFlowError(f"Unsupported binary operator '{expression.operator}'.") from exc

    def _require_number(self, value: object, operator_symbol: str) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise RuntimeTinyFlowError(f"Operator '{operator_symbol}' requires numeric operands.")

    def _is_truthy(self, value: object) -> bool:
        return bool(value)

    def _stringify(self, value: object) -> str:
        if isinstance(value, bool):
            return "true" if value else "false"
        return str(value)

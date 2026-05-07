from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class Node(Protocol):
    pass


class Statement(Node, Protocol):
    pass


class Expression(Node, Protocol):
    pass


@dataclass(frozen=True)
class Program:
    statements: list[Statement]


@dataclass(frozen=True)
class Block:
    statements: list[Statement]


@dataclass(frozen=True)
class LetStatement:
    name: str
    initializer: Expression


@dataclass(frozen=True)
class AssignStatement:
    name: str
    value: Expression


@dataclass(frozen=True)
class PrintStatement:
    expression: Expression


@dataclass(frozen=True)
class IfStatement:
    condition: Expression
    then_branch: Block
    else_branch: Block | None


@dataclass(frozen=True)
class WhileStatement:
    condition: Expression
    body: Block


@dataclass(frozen=True)
class ExpressionStatement:
    expression: Expression


@dataclass(frozen=True)
class Literal:
    value: object


@dataclass(frozen=True)
class Variable:
    name: str


@dataclass(frozen=True)
class Unary:
    operator: str
    right: Expression


@dataclass(frozen=True)
class Binary:
    left: Expression
    operator: str
    right: Expression


@dataclass(frozen=True)
class Grouping:
    expression: Expression


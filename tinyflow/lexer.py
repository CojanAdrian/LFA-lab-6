from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Pattern

from .errors import LexerError
from .tokens import KEYWORDS, Token, TokenType


@dataclass(frozen=True)
class TokenRule:
    token_type: TokenType | None
    pattern: Pattern[str]


class Lexer:
    """Regex-based scanner that converts TinyFlow source into typed tokens."""

    TOKEN_RULES = [
        TokenRule(None, re.compile(r"[ \t\r]+")),
        TokenRule(None, re.compile(r"//[^\n]*")),
        TokenRule(TokenType.FLOAT, re.compile(r"\d+\.\d+")),
        TokenRule(TokenType.INTEGER, re.compile(r"\d+")),
        TokenRule(TokenType.STRING, re.compile(r'"(?:\\.|[^"\\])*"')),
        TokenRule(TokenType.IDENTIFIER, re.compile(r"[A-Za-z_][A-Za-z0-9_]*")),
        TokenRule(TokenType.EQUAL_EQUAL, re.compile(r"==")),
        TokenRule(TokenType.BANG_EQUAL, re.compile(r"!=")),
        TokenRule(TokenType.LESS_EQUAL, re.compile(r"<=")),
        TokenRule(TokenType.GREATER_EQUAL, re.compile(r">=")),
        TokenRule(TokenType.PLUS, re.compile(r"\+")),
        TokenRule(TokenType.MINUS, re.compile(r"-")),
        TokenRule(TokenType.STAR, re.compile(r"\*")),
        TokenRule(TokenType.SLASH, re.compile(r"/")),
        TokenRule(TokenType.PERCENT, re.compile(r"%")),
        TokenRule(TokenType.EQUAL, re.compile(r"=")),
        TokenRule(TokenType.BANG, re.compile(r"!")),
        TokenRule(TokenType.LESS, re.compile(r"<")),
        TokenRule(TokenType.GREATER, re.compile(r">")),
        TokenRule(TokenType.LPAREN, re.compile(r"\(")),
        TokenRule(TokenType.RPAREN, re.compile(r"\)")),
        TokenRule(TokenType.LBRACE, re.compile(r"\{")),
        TokenRule(TokenType.RBRACE, re.compile(r"\}")),
        TokenRule(TokenType.SEMICOLON, re.compile(r";")),
        TokenRule(TokenType.COMMA, re.compile(r",")),
    ]

    def __init__(self, source: str) -> None:
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1

    def scan_tokens(self) -> list[Token]:
        tokens: list[Token] = []

        while not self._is_at_end():
            if self._peek() == "\n":
                self._advance_newline()
                continue

            token = self._scan_next_token()
            if token is not None:
                tokens.append(token)

        tokens.append(Token(TokenType.EOF, "", None, self.line, self.column))
        return tokens

    def _scan_next_token(self) -> Token | None:
        text = self.source[self.position :]

        for rule in self.TOKEN_RULES:
            match = rule.pattern.match(text)
            if match is None:
                continue

            lexeme = match.group(0)
            line = self.line
            column = self.column
            self._advance_by(lexeme)

            if rule.token_type is None:
                return None

            token_type = KEYWORDS.get(lexeme, rule.token_type)
            literal = self._literal_value(token_type, lexeme)
            return Token(token_type, lexeme, literal, line, column)

        char = self._peek()
        raise LexerError(f"Unexpected character {char!r} at line {self.line}, column {self.column}.")

    def _literal_value(self, token_type: TokenType, lexeme: str) -> object:
        if token_type == TokenType.INTEGER:
            return int(lexeme)
        if token_type == TokenType.FLOAT:
            return float(lexeme)
        if token_type == TokenType.STRING:
            return bytes(lexeme[1:-1], "utf-8").decode("unicode_escape")
        if token_type == TokenType.TRUE:
            return True
        if token_type == TokenType.FALSE:
            return False
        return None

    def _advance_by(self, lexeme: str) -> None:
        self.position += len(lexeme)
        self.column += len(lexeme)

    def _advance_newline(self) -> None:
        self.position += 1
        self.line += 1
        self.column = 1

    def _peek(self) -> str:
        return self.source[self.position]

    def _is_at_end(self) -> bool:
        return self.position >= len(self.source)


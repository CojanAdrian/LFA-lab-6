from __future__ import annotations

from . import ast_nodes as ast
from .errors import ParserError
from .tokens import Token, TokenType


class Parser:
    """Recursive-descent parser that builds a TinyFlow abstract syntax tree."""

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.current = 0

    def parse(self) -> ast.Program:
        statements: list[ast.Statement] = []
        while not self._is_at_end():
            statements.append(self._statement())
        return ast.Program(statements)

    def _statement(self) -> ast.Statement:
        if self._match(TokenType.LET):
            return self._let_statement()
        if self._match(TokenType.PRINT):
            return self._print_statement()
        if self._match(TokenType.IF):
            return self._if_statement()
        if self._match(TokenType.WHILE):
            return self._while_statement()
        if self._check(TokenType.IDENTIFIER) and self._check_next(TokenType.EQUAL):
            return self._assignment_statement()
        return self._expression_statement()

    def _let_statement(self) -> ast.LetStatement:
        name = self._consume(TokenType.IDENTIFIER, "Expected variable name after 'let'.")
        self._consume(TokenType.EQUAL, "Expected '=' after variable name.")
        initializer = self._expression()
        self._consume(TokenType.SEMICOLON, "Expected ';' after variable declaration.")
        return ast.LetStatement(name.lexeme, initializer)

    def _assignment_statement(self) -> ast.AssignStatement:
        name = self._consume(TokenType.IDENTIFIER, "Expected assignment target.")
        self._consume(TokenType.EQUAL, "Expected '=' after assignment target.")
        value = self._expression()
        self._consume(TokenType.SEMICOLON, "Expected ';' after assignment.")
        return ast.AssignStatement(name.lexeme, value)

    def _print_statement(self) -> ast.PrintStatement:
        expression = self._expression()
        self._consume(TokenType.SEMICOLON, "Expected ';' after print expression.")
        return ast.PrintStatement(expression)

    def _if_statement(self) -> ast.IfStatement:
        self._consume(TokenType.LPAREN, "Expected '(' after 'if'.")
        condition = self._expression()
        self._consume(TokenType.RPAREN, "Expected ')' after if condition.")
        then_branch = self._block()
        else_branch = self._block() if self._match(TokenType.ELSE) else None
        return ast.IfStatement(condition, then_branch, else_branch)

    def _while_statement(self) -> ast.WhileStatement:
        self._consume(TokenType.LPAREN, "Expected '(' after 'while'.")
        condition = self._expression()
        self._consume(TokenType.RPAREN, "Expected ')' after while condition.")
        return ast.WhileStatement(condition, self._block())

    def _block(self) -> ast.Block:
        self._consume(TokenType.LBRACE, "Expected '{' before block.")
        statements: list[ast.Statement] = []
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            statements.append(self._statement())
        self._consume(TokenType.RBRACE, "Expected '}' after block.")
        return ast.Block(statements)

    def _expression_statement(self) -> ast.ExpressionStatement:
        expression = self._expression()
        self._consume(TokenType.SEMICOLON, "Expected ';' after expression.")
        return ast.ExpressionStatement(expression)

    def _expression(self) -> ast.Expression:
        return self._or()

    def _or(self) -> ast.Expression:
        expression = self._and()
        while self._match(TokenType.OR):
            operator = self._previous().lexeme
            right = self._and()
            expression = ast.Binary(expression, operator, right)
        return expression

    def _and(self) -> ast.Expression:
        expression = self._equality()
        while self._match(TokenType.AND):
            operator = self._previous().lexeme
            right = self._equality()
            expression = ast.Binary(expression, operator, right)
        return expression

    def _equality(self) -> ast.Expression:
        expression = self._comparison()
        while self._match(TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL):
            operator = self._previous().lexeme
            right = self._comparison()
            expression = ast.Binary(expression, operator, right)
        return expression

    def _comparison(self) -> ast.Expression:
        expression = self._term()
        while self._match(TokenType.GREATER, TokenType.GREATER_EQUAL, TokenType.LESS, TokenType.LESS_EQUAL):
            operator = self._previous().lexeme
            right = self._term()
            expression = ast.Binary(expression, operator, right)
        return expression

    def _term(self) -> ast.Expression:
        expression = self._factor()
        while self._match(TokenType.MINUS, TokenType.PLUS):
            operator = self._previous().lexeme
            right = self._factor()
            expression = ast.Binary(expression, operator, right)
        return expression

    def _factor(self) -> ast.Expression:
        expression = self._unary()
        while self._match(TokenType.SLASH, TokenType.STAR, TokenType.PERCENT):
            operator = self._previous().lexeme
            right = self._unary()
            expression = ast.Binary(expression, operator, right)
        return expression

    def _unary(self) -> ast.Expression:
        if self._match(TokenType.BANG, TokenType.MINUS):
            operator = self._previous().lexeme
            right = self._unary()
            return ast.Unary(operator, right)
        return self._primary()

    def _primary(self) -> ast.Expression:
        if self._match(TokenType.FALSE, TokenType.TRUE, TokenType.INTEGER, TokenType.FLOAT, TokenType.STRING):
            return ast.Literal(self._previous().literal)
        if self._match(TokenType.IDENTIFIER):
            return ast.Variable(self._previous().lexeme)
        if self._match(TokenType.LPAREN):
            expression = self._expression()
            self._consume(TokenType.RPAREN, "Expected ')' after expression.")
            return ast.Grouping(expression)
        raise self._error(self._peek(), "Expected expression.")

    def _match(self, *types: TokenType) -> bool:
        for token_type in types:
            if self._check(token_type):
                self._advance()
                return True
        return False

    def _consume(self, token_type: TokenType, message: str) -> Token:
        if self._check(token_type):
            return self._advance()
        raise self._error(self._peek(), message)

    def _check(self, token_type: TokenType) -> bool:
        if self._is_at_end():
            return token_type == TokenType.EOF
        return self._peek().type == token_type

    def _check_next(self, token_type: TokenType) -> bool:
        if self.current + 1 >= len(self.tokens):
            return False
        return self.tokens[self.current + 1].type == token_type

    def _advance(self) -> Token:
        if not self._is_at_end():
            self.current += 1
        return self._previous()

    def _is_at_end(self) -> bool:
        return self._peek().type == TokenType.EOF

    def _peek(self) -> Token:
        return self.tokens[self.current]

    def _previous(self) -> Token:
        return self.tokens[self.current - 1]

    def _error(self, token: Token, message: str) -> ParserError:
        found = "end of file" if token.type == TokenType.EOF else repr(token.lexeme)
        return ParserError(f"{message} Found {found} at {token.location()}.")


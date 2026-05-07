from __future__ import annotations


class TinyFlowError(Exception):
    """Base class for TinyFlow errors."""


class LexerError(TinyFlowError):
    """Raised when source text cannot be tokenized."""


class ParserError(TinyFlowError):
    """Raised when tokens do not match the grammar."""


class RuntimeTinyFlowError(TinyFlowError):
    """Raised when a parsed program cannot be executed."""


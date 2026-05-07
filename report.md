# Parser and Abstract Syntax Tree for TinyFlow

### Course: Formal Languages & Finite Automata
### Author: Student

----

## Theory

Parsing is the stage where a program checks whether a sequence of tokens respects the syntactic rules of a language. The lexer works at the character level and recognizes small meaningful units such as identifiers, numbers, keywords, operators, and delimiters. The parser works one level above it: it receives the token stream and groups tokens into language constructs such as declarations, assignments, expressions, conditional statements, and loops.

An Abstract Syntax Tree, usually shortened to AST, is a hierarchical representation of the program after parsing. It is called abstract because it does not keep every small syntactic detail from the source text. For example, parentheses and semicolons are important for parsing, but they usually do not need to become separate AST nodes. Instead, the AST keeps the actual meaning of the program: a binary expression has a left operand, an operator, and a right operand; an `if` statement has a condition and one or two branches; a `while` statement has a condition and a body.

For this laboratory work I implemented a small domain-specific language named TinyFlow. It is not a calculator-only example. It contains variables, numeric and string literals, assignment, expression precedence, boolean operations, conditional execution, loops, and printing. This makes the parser and AST more representative of the kind of structure used in a real language front end.

The complete processing pipeline is:

1. Source text is passed to the lexer.
2. The lexer uses regular expressions to classify lexemes into `TokenType` values.
3. The parser consumes the token list and validates TinyFlow grammar.
4. The parser builds AST node objects.
5. The AST can be printed for inspection or executed by the interpreter.

## Objectives

The objectives from the laboratory task were the following:

* Get familiar with parsing and how it can be implemented.
* Get familiar with the concept of an Abstract Syntax Tree.
* Continue from the lexer/scanner laboratory work by using a token type abstraction.
* Use regular expressions to identify token types during lexical analysis.
* Implement the data structures needed for an AST.
* Implement a simple parser that extracts syntactic information from the input text.
* Document the implementation in a Markdown report using the requested structure.

## Project Structure

The implementation is organized as a small Python package:

```text
tinyflow/
  __init__.py
  ast_nodes.py
  ast_printer.py
  errors.py
  interpreter.py
  lexer.py
  main.py
  parser.py
  tokens.py

examples/
  sample.tf

tests/
  test_tinyflow.py

report.md
```

The files have separate responsibilities. `tokens.py` defines token categories. `lexer.py` performs lexical analysis. `ast_nodes.py` defines the AST data structures. `parser.py` implements the grammar using recursive descent. `ast_printer.py` prints the AST in an indented human-readable form. `interpreter.py` executes the AST so that the syntactic structure can also be validated through behavior. `main.py` provides a command-line interface.

## Language Description

TinyFlow supports the following constructs:

* Variable declaration with `let`.
* Variable assignment.
* Printing with `print`.
* `if` and `else` blocks.
* `while` loops.
* Integer, float, string, and boolean literals.
* Arithmetic operators: `+`, `-`, `*`, `/`, `%`.
* Comparison operators: `>`, `>=`, `<`, `<=`.
* Equality operators: `==`, `!=`.
* Logical operators: `and`, `or`, `!`.
* Parenthesized expressions.

Example program:

```text
let radius = 4.5;
let area = 3.14159 * radius * radius;
let limit = 50;

print "Circle area:";
print area;

if (area > limit) {
    print "large";
} else {
    print "small";
}

let counter = 0;
while (counter < 3) {
    print counter;
    counter = counter + 1;
}
```

## Grammar

The parser follows this simplified grammar:

```text
program        -> statement* EOF ;

statement      -> let_statement
                | assignment_statement
                | print_statement
                | if_statement
                | while_statement
                | expression_statement ;

let_statement  -> "let" IDENTIFIER "=" expression ";" ;
assignment     -> IDENTIFIER "=" expression ";" ;
print_statement-> "print" expression ";" ;
if_statement   -> "if" "(" expression ")" block ( "else" block )? ;
while_statement-> "while" "(" expression ")" block ;
block          -> "{" statement* "}" ;

expression     -> or ;
or             -> and ( "or" and )* ;
and            -> equality ( "and" equality )* ;
equality       -> comparison ( ( "!=" | "==" ) comparison )* ;
comparison     -> term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term           -> factor ( ( "-" | "+" ) factor )* ;
factor         -> unary ( ( "/" | "*" | "%" ) unary )* ;
unary          -> ( "!" | "-" ) unary | primary ;
primary        -> INTEGER | FLOAT | STRING | "true" | "false"
                | IDENTIFIER
                | "(" expression ")" ;
```

This grammar is implemented through one method per precedence level. Lower-precedence methods call higher-precedence ones, which ensures that `2 + 3 * 4` is parsed as `2 + (3 * 4)` and not as `(2 + 3) * 4`.

## Implementation Description

### Token Types

The lexer does not return plain strings. Each recognized lexeme is categorized with a `TokenType` enum. This satisfies the requirement of having a type that denotes the possible categories of tokens.

Code excerpt from `tinyflow/tokens.py`:

```python
class TokenType(Enum):
    LET = auto()
    PRINT = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    TRUE = auto()
    FALSE = auto()

    IDENTIFIER = auto()
    INTEGER = auto()
    FLOAT = auto()
    STRING = auto()

    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    EQUAL = auto()
    EQUAL_EQUAL = auto()
```

A token stores the token type, original lexeme, optional literal value, and source location:

```python
@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    literal: Any
    line: int
    column: int
```

The line and column fields make lexical and syntax errors easier to understand.

### Regex-Based Lexer

The scanner uses regular expressions for token recognition. The rules are ordered so that longer operators such as `==`, `!=`, `<=`, and `>=` are recognized before their shorter one-character alternatives.

Code excerpt from `tinyflow/lexer.py`:

```python
TOKEN_RULES = [
    TokenRule(None, re.compile(r"[ \t\r]+")),
    TokenRule(None, re.compile(r"//[^\n]*")),
    TokenRule(TokenType.FLOAT, re.compile(r"\d+\.\d+")),
    TokenRule(TokenType.INTEGER, re.compile(r"\d+")),
    TokenRule(TokenType.STRING, re.compile(r'"(?:\\.|[^"\\])*"')),
    TokenRule(TokenType.IDENTIFIER, re.compile(r"[A-Za-z_][A-Za-z0-9_]*")),
    TokenRule(TokenType.EQUAL_EQUAL, re.compile(r"==")),
    TokenRule(TokenType.BANG_EQUAL, re.compile(r"!=")),
]
```

Whitespace and comments are recognized but ignored, because they are not meaningful AST elements. Identifiers are checked against a keyword table, so the lexeme `let` becomes `TokenType.LET`, while `radius` remains `TokenType.IDENTIFIER`.

Literal conversion is also performed by the lexer. For example, `10` becomes an integer literal, `4.5` becomes a float literal, string quotes are removed, and `true` or `false` become Python boolean values.

### AST Data Structures

The AST is implemented with Python dataclasses. Each language construct receives its own node class. This makes the tree explicit and easy to inspect.

Code excerpt from `tinyflow/ast_nodes.py`:

```python
@dataclass(frozen=True)
class Program:
    statements: list[Statement]

@dataclass(frozen=True)
class LetStatement:
    name: str
    initializer: Expression

@dataclass(frozen=True)
class IfStatement:
    condition: Expression
    then_branch: Block
    else_branch: Block | None

@dataclass(frozen=True)
class Binary:
    left: Expression
    operator: str
    right: Expression
```

The AST separates statements from expressions. Statements perform actions, while expressions produce values. For example, `print area;` is a statement, but `3.14159 * radius * radius` is an expression.

### Parser

The parser is a recursive-descent parser. It keeps a pointer to the current token and advances through the token list while matching grammar rules.

The top-level parse method repeatedly reads statements until the end of the file:

```python
def parse(self) -> ast.Program:
    statements: list[ast.Statement] = []
    while not self._is_at_end():
        statements.append(self._statement())
    return ast.Program(statements)
```

Statement parsing chooses the correct syntactic form based on the current token:

```python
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
```

This method is the syntactic dispatcher of the parser. It recognizes whether the next construct is a declaration, print instruction, conditional, loop, assignment, or expression statement.

Expression parsing is split into levels of precedence. The multiplication level is parsed before addition, and comparison is parsed after arithmetic:

```python
def _term(self) -> ast.Expression:
    expression = self._factor()
    while self._match(TokenType.MINUS, TokenType.PLUS):
        operator = self._previous().lexeme
        right = self._factor()
        expression = ast.Binary(expression, operator, right)
    return expression
```

The parser also raises `ParserError` when the token stream does not match the expected grammar. For example, missing semicolons, missing closing braces, or incomplete expressions produce clear messages with token locations.

### AST Printer

The AST printer is used to visualize the generated tree. It walks the AST recursively and prints every node with indentation based on depth.

Code excerpt from `tinyflow/ast_printer.py`:

```python
class ASTPrinter:
    def print(self, program: ast.Program) -> str:
        lines = ["Program"]
        for statement in program.statements:
            self._statement(statement, lines, 1)
        return "\n".join(lines)
```

For this source code:

```text
let x = 1 + 2 * 3;
```

The AST representation contains:

```text
Program
  LetStatement name=x
    Binary operator=+
      Literal value=1
      Binary operator=*
        Literal value=2
        Literal value=3
```

This shows that the parser correctly preserved operator precedence in the tree.

### Interpreter

Although the laboratory task only requires lexing, parsing, and AST building, I also added a small interpreter. It is useful because execution verifies that the AST contains enough syntactic and semantic information to run the program.

The interpreter evaluates statements and expressions recursively:

```python
def execute(self, program: ast.Program) -> list[str]:
    for statement in program.statements:
        self._execute_statement(statement)
    return self.output
```

Variables are stored in an environment:

```python
@dataclass
class Environment:
    values: dict[str, object] = field(default_factory=dict)

    def define(self, name: str, value: object) -> None:
        if name in self.values:
            raise RuntimeTinyFlowError(f"Variable '{name}' is already defined.")
        self.values[name] = value
```

The interpreter supports arithmetic, comparisons, logical operations, variable lookup, assignments, `if` execution, and bounded `while` loops.

## Running the Project

The project uses only the Python standard library. It does not need external packages.

To print tokens:

```bash
python -m tinyflow.main examples/sample.tf --tokens
```

To print the AST:

```bash
python -m tinyflow.main examples/sample.tf --ast
```

To execute the program:

```bash
python -m tinyflow.main examples/sample.tf --run
```

To run all automated tests:

```bash
python -m unittest discover -s tests
```

If the Windows Python launcher is used instead of the `python` command, the commands can be run with `py -m ...`.

## Results

Expected output for running `examples/sample.tf`:

```text
Circle area:
63.6171975
large
0
1
2
```

Expected partial token output:

```text
    line 2, column 1  LET            'let'
    line 2, column 5  IDENTIFIER     'radius'
   line 2, column 12  EQUAL          '='
   line 2, column 14  FLOAT          '4.5'
   line 2, column 17  SEMICOLON      ';'
```

Expected partial AST output:

```text
Program
  LetStatement name=radius
    Literal value=4.5
  LetStatement name=area
    Binary operator=*
      Binary operator=*
        Literal value=3.14159
        Variable name=radius
      Variable name=radius
  IfStatement
    Condition
      Binary operator=>
        Variable name=area
        Variable name=limit
```

The tests cover three important requirements:

* The lexer classifies lexemes into `TokenType` values.
* The parser builds AST nodes for declarations, expressions, and control flow.
* The interpreter executes assignments and loops from the generated AST.

## Conclusions

This laboratory work demonstrates the connection between lexical analysis, parsing, and AST construction. The lexer transforms raw source text into a structured stream of tokens. The parser validates the grammar and converts the token stream into an AST. The AST then becomes a useful representation that can be printed, analyzed, or executed.

The most important part of the implementation is the separation of concerns. The lexer does not try to understand statements. The parser does not scan raw characters. AST nodes do not contain parsing logic. The interpreter does not need to know about semicolons or braces. Each component has a precise role, which makes the language easier to extend.

The recursive-descent parser is appropriate for this laboratory because it is readable and maps directly to the grammar rules. Expression precedence is handled with separate parsing methods, which avoids ambiguous parsing for arithmetic and boolean expressions.

The result is a complete Python implementation that satisfies the lab requirements: it has a `TokenType` enum, regex-based lexical analysis, AST data structures, a parser that extracts syntactic information, examples, tests, and documentation.

## References

* Laboratory task: Parser & Building an Abstract Syntax Tree, `DSL_laboratory_works/6_ParserASTBuild/task.md`.
* Laboratory report template: `DSL_laboratory_works/REPORT_TEMPLATE.md`.
* Parsing overview: https://en.wikipedia.org/wiki/Parsing
* Abstract syntax tree overview: https://en.wikipedia.org/wiki/Abstract_syntax_tree
* Lexical analysis overview: https://en.wikipedia.org/wiki/Lexical_analysis

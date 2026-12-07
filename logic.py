import itertools
import re

MAX_VARS = 6        # 2**6 = 64 rows at most
MAX_LENGTH = 100    # longest expression we accept

TOKEN_RE = re.compile(r"\s*(?:([A-Za-z]+)|([01])|(&&|\|\||[()!~&|^]))")
WORD_OPS = {"AND", "OR", "NOT", "XOR"}
SYMBOL_OPS = {"&&": "AND", "&": "AND", "||": "OR", "|": "OR",
              "!": "NOT", "~": "NOT", "^": "XOR"}


class ExpressionError(ValueError):
    """Raised when the expression can't be understood."""


def tokenize(text):
    """Split the text into tokens like ('VAR', 'A') or ('OP', 'AND')."""
    tokens = []
    text = text.strip()
    pos = 0
    while pos < len(text):
        match = TOKEN_RE.match(text, pos)
        if not match or match.end() == pos:
            raise ExpressionError(f"Unexpected character near '{text[pos:pos + 5]}'")
        word, digit, symbol = match.groups()
        if word:
            upper = word.upper()
            if upper in WORD_OPS:
                tokens.append(("OP", upper))
            elif len(upper) == 1:
                tokens.append(("VAR", upper))
            else:
                raise ExpressionError(
                    f"'{word}' is not allowed. Use single-letter variables and AND, OR, NOT, XOR.")
        elif digit:
            tokens.append(("CONST", digit == "1"))
        elif symbol in ("(", ")"):
            tokens.append((symbol, symbol))
        else:
            tokens.append(("OP", SYMBOL_OPS[symbol]))
        pos = match.end()
    return tokens


class Parser:
    """Builds a tree from tokens. Precedence: NOT, then AND, then XOR, then OR."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else (None, None)

    def take(self):
        token = self.peek()
        self.i += 1
        return token

    def parse(self):
        node = self.parse_or()
        if self.i != len(self.tokens):
            raise ExpressionError("Unexpected extra input after the expression")
        return node

    def parse_or(self):
        node = self.parse_xor()
        while self.peek() == ("OP", "OR"):
            self.take()
            node = ("OR", node, self.parse_xor())
        return node

    def parse_xor(self):
        node = self.parse_and()
        while self.peek() == ("OP", "XOR"):
            self.take()
            node = ("XOR", node, self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_not()
        while self.peek() == ("OP", "AND"):
            self.take()
            node = ("AND", node, self.parse_not())
        return node

    def parse_not(self):
        if self.peek() == ("OP", "NOT"):
            self.take()
            return ("NOT", self.parse_not())
        return self.parse_atom()

    def parse_atom(self):
        kind, value = self.take()
        if kind == "VAR":
            return ("VAR", value)
        if kind == "CONST":
            return ("CONST", value)
        if kind == "(":
            node = self.parse_or()
            if self.take()[0] != ")":
                raise ExpressionError("Missing closing parenthesis")
            return node
        raise ExpressionError("Expected a variable or '(' but the expression ended or had an operator here")


def evaluate(node, values):
    """Compute True/False for a tree, given values like {'A': True, 'B': False}."""
    kind = node[0]
    if kind == "VAR":
        return values[node[1]]
    if kind == "CONST":
        return node[1]
    if kind == "NOT":
        return not evaluate(node[1], values)
    left = evaluate(node[1], values)
    right = evaluate(node[2], values)
    if kind == "AND":
        return left and right
    if kind == "OR":
        return left or right
    return left != right    # XOR
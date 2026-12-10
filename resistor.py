import re

MAX_LENGTH = 100
MAX_RESISTORS = 20

MULTIPLIERS = {"": 1, "k": 1e3, "K": 1e3, "M": 1e6}
TOKEN_RE = re.compile(r"\s*(?:(\d+(?:\.\d+)?)([kKM]?)|(\|\||\||\+|\(|\)))")


class ResistorError(ValueError):
    """Raised when the network can't be understood."""


def tokenize(text):
    """Split text into ('NUM', ohms), ('OP', '+' or '||'), '(' and ')' tokens."""
    tokens = []
    text = text.strip()
    pos = 0
    while pos < len(text):
        match = TOKEN_RE.match(text, pos)
        if not match:
            raise ResistorError(
                f"Unexpected character near '{text[pos:pos + 5]}'. "
                "Use numbers (with optional k or M), +, || and parentheses.")
        number, suffix, symbol = match.groups()
        if number is not None:
            tokens.append(("NUM", float(number) * MULTIPLIERS[suffix]))
        elif symbol in ("(", ")"):
            tokens.append((symbol, symbol))
        elif symbol == "+":
            tokens.append(("OP", "+"))
        else:
            tokens.append(("OP", "||"))
        pos = match.end()
    return tokens


class Parser:
    """Builds a tree. Parallel (||) binds tighter than series (+)."""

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
        node = self.parse_series()
        if self.i != len(self.tokens):
            raise ResistorError("Unexpected extra input. Did you forget a + or || between values?")
        return node

    def parse_series(self):
        parts = [self.parse_parallel()]
        while self.peek() == ("OP", "+"):
            self.take()
            parts.append(self.parse_parallel())
        return parts[0] if len(parts) == 1 else ("SERIES", parts)

    def parse_parallel(self):
        parts = [self.parse_atom()]
        while self.peek() == ("OP", "||"):
            self.take()
            parts.append(self.parse_atom())
        return parts[0] if len(parts) == 1 else ("PARALLEL", parts)

    def parse_atom(self):
        kind, value = self.take()
        if kind == "NUM":
            return ("R", value)
        if kind == "(":
            node = self.parse_series()
            if self.take()[0] != ")":
                raise ResistorError("Missing closing parenthesis")
            return node
        raise ResistorError("Expected a resistor value or '(' but found an operator or the end of the input")


def format_ohms(value):
    """Turn 4700.0 into '4.7 kΩ'."""
    if value >= 1e6:
        return f"{value / 1e6:.6g} MΩ"
    if value >= 1e3:
        return f"{value / 1e3:.6g} kΩ"
    return f"{value:.6g} Ω"


def solve(node, steps):
    """Return the equivalent resistance, adding a readable line to steps for each combination."""
    kind = node[0]
    if kind == "R":
        return node[1]

    values = [solve(child, steps) for child in node[1]]

    if kind == "SERIES":
        total = sum(values)
        steps.append(" + ".join(format_ohms(v) for v in values)
                     + f" = {format_ohms(total)} (series)")
    else:
        if any(v == 0 for v in values):
            total = 0.0
            steps.append("A 0 Ω branch shorts out the parallel group = 0 Ω (parallel)")
        else:
            total = 1 / sum(1 / v for v in values)
            steps.append("1 / (" + " + ".join(f"1/{format_ohms(v)}" for v in values)
                         + f") = {format_ohms(total)} (parallel)")
    return total


def solve_network(expression):
    """Main entry point: returns the total, a display string and the list of steps."""
    if not expression or not expression.strip():
        raise ResistorError("Please enter a network.")
    if len(expression) > MAX_LENGTH:
        raise ResistorError(f"Expression is too long (max {MAX_LENGTH} characters).")

    tokens = tokenize(expression)
    if sum(1 for kind, _ in tokens if kind == "NUM") > MAX_RESISTORS:
        raise ResistorError(f"Too many resistors (max {MAX_RESISTORS}).")

    tree = Parser(tokens).parse()
    steps = []
    total = solve(tree, steps)
    return {"total": total, "total_text": format_ohms(total), "steps": steps}


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")   # so Ω prints correctly on Windows

    good = ["100 + 200 + 300", "(100 + 200) || 300", "100 + 200 || 300",
            "100 || 100 || 100", "(100 || 100) + (200 || 200)",
            "1k + 2.2k + 4.7k", "10k || 10k", "0 || 100", "470"]
    for expr in good:
        result = solve_network(expr)
        print(expr, "->", result["total_text"])
        for step in result["steps"]:
            print("   ", step)

    print()
    bad = ["", "100 +", "100 || || 200", "(100 + 200", "100 - 50", "10 20", "import os"]
    for expr in bad:
        try:
            solve_network(expr)
            print("NOT REJECTED:", repr(expr))
        except ResistorError as error:
            print(f"Rejected {expr!r}: {error}")
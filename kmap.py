import itertools

MIN_VARS = 2
MAX_VARS = 4
LETTERS = "ABCD"


class KMapError(ValueError):
    """Raised when the input can't be used."""


def parse_numbers(text, n):
    """Turn '0, 1, 5' into [0, 1, 5], checking each is a valid cell number."""
    limit = 2 ** n
    numbers = []
    for part in text.replace(";", ",").split(","):
        part = part.strip()
        if not part:
            continue
        if not part.isdigit():
            raise KMapError(f"'{part}' is not a whole number. Separate numbers with commas.")
        value = int(part)
        if value >= limit:
            raise KMapError(f"{value} is out of range: with {n} variables, use 0 to {limit - 1}.")
        numbers.append(value)
    if len(set(numbers)) != len(numbers):
        raise KMapError("The same number appears more than once in a list.")
    return sorted(numbers)


def to_bits(number, n):
    """3 with n=4 becomes '0011' (A is the leftmost bit)."""
    return format(number, f"0{n}b")


def combine(a, b):
    """Merge two patterns that differ in exactly one bit, otherwise return None."""
    diff = [i for i in range(len(a)) if a[i] != b[i]]
    if len(diff) == 1 and a[diff[0]] != "-" and b[diff[0]] != "-":
        i = diff[0]
        return a[:i] + "-" + a[i + 1:]
    return None


def covers(pattern, number, n):
    """True if the cell with this number matches the pattern ('-' matches anything)."""
    bits = to_bits(number, n)
    return all(p == "-" or p == b for p, b in zip(pattern, bits))


def prime_implicants(terms, n):
    """Repeatedly merge neighbouring patterns. Whatever can't merge any further is prime."""
    current = {to_bits(t, n) for t in terms}
    primes = set()
    while current:
        merged = set()
        used = set()
        for a, b in itertools.combinations(sorted(current), 2):
            c = combine(a, b)
            if c:
                merged.add(c)
                used.add(a)
                used.add(b)
        primes |= current - used
        current = merged
    return sorted(primes)


def term_text(pattern):
    """'1-0-' becomes "AC'" and '----' becomes '1'."""
    parts = []
    for letter, ch in zip(LETTERS, pattern):
        if ch == "1":
            parts.append(letter)
        elif ch == "0":
            parts.append(letter + "'")
    return "".join(parts) or "1"


def literal_count(pattern):
    return sum(1 for ch in pattern if ch != "-")

def _result(n, minterms, dontcares, primes, selected, cover_map, essential, expression):
    return {
        "n": n,
        "variables": list(LETTERS[:n]),
        "minterms": minterms,
        "dontcares": dontcares,
        "primes": [{"pattern": p, "term": term_text(p), "covers": cover_map[p],
                    "essential": p in essential} for p in primes],
        "selected": [{"pattern": p, "term": term_text(p), "covers": cover_map[p]}
                     for p in selected],
        "expression": expression,
    }


def simplify(n, minterms, dontcares=()):
    """Return the minimal sum-of-products for the given minterms and don't-cares."""
    if not MIN_VARS <= n <= MAX_VARS:
        raise KMapError(f"Number of variables must be between {MIN_VARS} and {MAX_VARS}.")
    minterms = sorted(minterms)
    dontcares = sorted(dontcares)
    overlap = set(minterms) & set(dontcares)
    if overlap:
        raise KMapError(f"{sorted(overlap)} appear in both lists. A cell is either a 1 or a don't-care.")

    # Special cases: constant 0 and constant 1
    if not minterms:
        return _result(n, minterms, dontcares, [], [], {}, [], "0")
    if len(minterms) + len(dontcares) == 2 ** n:
        everything = "-" * n
        cover_map = {everything: minterms}
        return _result(n, minterms, dontcares, [everything], [everything],
                       cover_map, [everything], "1")

    # Phase 1: all prime implicants (that cover at least one real minterm)
    primes = prime_implicants(minterms + dontcares, n)
    cover_map = {p: [m for m in minterms if covers(p, m, n)] for p in primes}
    primes = [p for p in primes if cover_map[p]]

    # Phase 2: essential prime implicants (the only cover for some minterm)
    essential = []
    for m in minterms:
        owners = [p for p in primes if m in cover_map[p]]
        if len(owners) == 1 and owners[0] not in essential:
            essential.append(owners[0])

    chosen = list(essential)
    covered = {m for p in essential for m in cover_map[p]}
    remaining = [m for m in minterms if m not in covered]

    # Phase 3: cover what's left with the fewest terms, then the fewest literals
    if remaining:
        others = [p for p in primes if p not in essential]
        best = None
        for size in range(1, len(others) + 1):
            for combo in itertools.combinations(others, size):
                if all(any(m in cover_map[p] for p in combo) for m in remaining):
                    cost = sum(literal_count(p) for p in combo)
                    if best is None or cost < best[0]:
                        best = (cost, combo)
            if best:
                break
        chosen += list(best[1])

    chosen = sorted(chosen)
    expression = " + ".join(term_text(p) for p in chosen)
    return _result(n, minterms, dontcares, primes, chosen, cover_map, essential, expression)


def solve_kmap(n, minterm_text, dontcare_text=""):
    """Entry point for the web page: takes the raw text from the form."""
    try:
        n = int(n)
    except (TypeError, ValueError):
        raise KMapError("Number of variables must be a whole number.")
    if not MIN_VARS <= n <= MAX_VARS:
        raise KMapError(f"Number of variables must be between {MIN_VARS} and {MAX_VARS}.")
    minterms = parse_numbers(minterm_text or "", n)
    dontcares = parse_numbers(dontcare_text or "", n)
    return simplify(n, minterms, dontcares)


def check(result):
    """Self-test: the answer must be 1 on every minterm and 0 on every cell that is neither a 1 nor a don't-care."""
    n = result["n"]
    ones = set(result["minterms"])
    free = set(result["dontcares"])
    patterns = [t["pattern"] for t in result["selected"]]
    for cell in range(2 ** n):
        value = any(covers(p, cell, n) for p in patterns)
        if cell in ones and not value:
            return False
        if cell not in ones and cell not in free and value:
            return False
    return True

GRAY = {1: ["0", "1"], 2: ["00", "01", "11", "10"]}


def build_grid(result):
    """Arrange the cells in Gray-code order and record which groups cover each one."""
    n = result["n"]
    row_bits = n // 2
    col_bits = n - row_bits
    ones = set(result["minterms"])
    free = set(result["dontcares"])
    patterns = [t["pattern"] for t in result["selected"]]

    rows = []
    for r in GRAY[row_bits]:
        cells = []
        for c in GRAY[col_bits]:
            number = int(r + c, 2)
            cells.append({
                "number": number,
                "value": "1" if number in ones else ("X" if number in free else "0"),
                "groups": [i for i, p in enumerate(patterns) if covers(p, number, n)],
            })
        rows.append({"label": r, "cells": cells})

    return {
        "row_vars": LETTERS[:row_bits],
        "col_vars": LETTERS[row_bits:n],
        "col_labels": GRAY[col_bits],
        "rows": rows,
    }

if __name__ == "__main__":
    # (variables, minterms, don't-cares, expected expression or None, expected number of terms)
    cases = [
        (2, "0,1,2,3", "", "1", 1),
        (3, "1,3", "", "A'C", 1),
        (3, "0,1,2,3", "", "A'", 1),
        (4, "0,2,8,10", "", "B'D'", 1),
        (4, "1,3,5,7,9,11,13,15", "", "D", 1),
        (3, "3,5,6,7", "", "BC + AC + AB", 3),
        (3, "0,1,2,5,6,7", "", None, 3),          # two equally minimal answers exist
        (4, "4,8,10,11,12,15", "9,14", None, 3),  # uses don't-cares
        (3, "", "", "0", 0),
        (4, "0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15", "", "1", 1),
    ]
    failed = 0
    for n, on, dc, expected, terms in cases:
        r = solve_kmap(n, on, dc)
        ok = check(r) and len(r["selected"]) == (terms if r["expression"] != "0" else 0)
        if expected is not None and r["expression"] != expected:
            ok = False
        failed += not ok
        print(("PASS" if ok else "FAIL"), f"n={n} m=[{on}] d=[{dc}] ->", r["expression"])

    print()
    bad = [(5, "1"), (3, "8"), (3, "a"), (3, "1,1"), (3, "1,2"), (1, "0")]
    for n, on in bad:
        try:
            solve_kmap(n, on, "2" if on == "1,2" else "")
            print("NOT REJECTED:", n, on)
            failed += 1
        except KMapError as error:
            print(f"Rejected n={n}, '{on}': {error}")

    print("\nAll tests passed." if not failed else f"\n{failed} test(s) failed.")
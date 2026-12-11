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
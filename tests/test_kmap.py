import random

import pytest

from kmap import KMapError, build_grid, check, simplify, solve_kmap


@pytest.mark.parametrize("n, minterms, dontcares, expected", [
    (2, "0,1,2,3", "", "1"),
    (3, "1,3", "", "A'C"),
    (3, "0,1,2,3", "", "A'"),
    (4, "0,2,8,10", "", "B'D'"),
    (4, "1,3,5,7,9,11,13,15", "", "D"),
    (3, "3,5,6,7", "", "BC + AC + AB"),
    (3, "", "", "0"),
])
def test_known_answers(n, minterms, dontcares, expected):
    assert solve_kmap(n, minterms, dontcares)["expression"] == expected


def all_functions(n):
    cells = range(2 ** n)
    for mask in range(2 ** (2 ** n)):
        yield [c for c in cells if (mask >> c) & 1]


@pytest.mark.parametrize("n", [2, 3])
def test_every_function_is_simplified_correctly(n):
    for minterms in all_functions(n):
        result = simplify(n, minterms)
        assert check(result), (n, minterms, result["expression"])


def test_random_four_variable_functions_with_dont_cares():
    rng = random.Random(42)
    for _ in range(300):
        cells = [rng.choice("01X") for _ in range(16)]
        minterms = [i for i, c in enumerate(cells) if c == "1"]
        dontcares = [i for i, c in enumerate(cells) if c == "X"]
        result = simplify(4, minterms, dontcares)
        assert check(result), (minterms, dontcares, result["expression"])


def test_grid_is_in_gray_code_order():
    grid = build_grid(solve_kmap(4, "4,8,10,11,12,15", "9,14"))
    assert grid["row_vars"] == "AB" and grid["col_vars"] == "CD"
    assert grid["col_labels"] == ["00", "01", "11", "10"]
    values = [[cell["value"] for cell in row["cells"]] for row in grid["rows"]]
    assert values == [
        ["0", "0", "0", "0"],
        ["1", "0", "0", "0"],
        ["1", "0", "1", "X"],
        ["1", "X", "1", "1"],
    ]


@pytest.mark.parametrize("n, minterms, dontcares", [
    (5, "1", ""), (1, "0", ""), (3, "8", ""), (3, "a", ""),
    (3, "-1", ""), (3, "1,1", ""), (3, "1,2", "2"),
])
def test_bad_input_is_rejected(n, minterms, dontcares):
    with pytest.raises(KMapError):
        solve_kmap(n, minterms, dontcares)
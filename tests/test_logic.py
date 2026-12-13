import pytest

from logic import ExpressionError, truth_table


def outputs(expression):
    return [row["output"] for row in truth_table(expression)["rows"]]


def test_and():
    assert outputs("A AND B") == [0, 0, 0, 1]


def test_mixed_operators():
    assert outputs("A and (B or not C)") == [0, 0, 0, 0, 1, 0, 1, 1]


def test_xor():
    assert outputs("A ^ B") == [0, 1, 1, 0]


def test_symbol_operators():
    assert outputs("(A | B) & !C") == [0, 0, 1, 0, 1, 0, 1, 0]


def test_and_binds_tighter_than_or():
    assert outputs("A or B and C") == [0, 0, 0, 1, 1, 1, 1, 1]


def test_not_binds_tightest():
    assert outputs("not A and B") == [0, 1, 0, 0]


def test_lowercase_variables_are_accepted():
    assert truth_table("a and b")["variables"] == ["A", "B"]


def test_constants_only():
    table = truth_table("1 AND 0")
    assert table["variables"] == []
    assert [row["output"] for row in table["rows"]] == [0]


def test_deep_nesting_within_the_length_limit():
    assert outputs("(" * 49 + "A" + ")" * 49) == [0, 1]


@pytest.mark.parametrize("bad", [
    "", "   ", "A AND", "A + B", "(A OR B", "A B",
    "import os", "__import__('os')", "A" * 101,
    "A and B and C and D and E and F and G",
])
def test_bad_input_is_rejected(bad):
    with pytest.raises(ExpressionError):
        truth_table(bad)
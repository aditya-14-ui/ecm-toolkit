import pytest

from resistor import ResistorError, solve_network


@pytest.mark.parametrize("expression, expected", [
    ("470", 470),
    ("100 + 200 + 300", 600),
    ("(100 + 200) || 300", 150),
    ("100 + 200 || 300", 220),
    ("100 || 100 || 100", 100 / 3),
    ("(100 || 100) + (200 || 200)", 150),
    ("1k + 2.2k + 4.7k", 7900),
    ("10k || 10k", 5000),
    ("0 || 100", 0),
    ("1M", 1_000_000),
])
def test_equivalent_resistance(expression, expected):
    assert solve_network(expression)["total"] == pytest.approx(expected)


def test_working_steps_are_recorded():
    assert len(solve_network("(100 + 200) || 300")["steps"]) == 2


def test_single_resistor_has_no_steps():
    assert solve_network("470")["steps"] == []


@pytest.mark.parametrize("bad", [
    "", "100 +", "100 || || 200", "(100 + 200", "100 - 50", "10 20",
    "import os", "+".join(["1"] * 21),
])
def test_bad_input_is_rejected(bad):
    with pytest.raises(ResistorError):
        solve_network(bad)
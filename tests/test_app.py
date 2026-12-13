import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


@pytest.mark.parametrize("path", ["/", "/truth-table", "/resistor", "/kmap"])
def test_pages_load(client, path):
    assert client.get(path).status_code == 200


def test_filter_valid_input(client):
    response = client.post("/", data={"r": "1000", "c": "1", "ftype": "highpass"})
    assert response.status_code == 200
    assert b"159.15" in response.data


@pytest.mark.parametrize("bad", [
    {"r": "-5", "c": "1"},
    {"r": "0", "c": "1"},
    {"r": "abc", "c": "1"},
    {"r": "nan", "c": "1"},
    {"r": "inf", "c": "1"},
    {"r": "1e999", "c": "1"},
    {"r": "1e-300", "c": "1e-300"},
    {"r": "1000", "c": ""},
])
def test_filter_bad_input_shows_an_alert(client, bad):
    response = client.post("/", data={**bad, "ftype": "lowpass"})
    assert response.status_code == 200
    assert b"alert-danger" in response.data


def test_truth_table_valid_and_invalid(client):
    good = client.post("/truth-table", data={"expression": "A and (B or not C)"})
    assert good.status_code == 200 and b"table-success" in good.data
    bad = client.post("/truth-table", data={"expression": "import os"})
    assert bad.status_code == 200 and b"alert-danger" in bad.data


def test_resistor_valid_and_invalid(client):
    good = client.post("/resistor", data={"expression": "(100 + 200) || 300"})
    assert good.status_code == 200 and b"Equivalent resistance" in good.data
    bad = client.post("/resistor", data={"expression": "100 +"})
    assert bad.status_code == 200 and b"alert-danger" in bad.data


def test_kmap_valid_and_invalid(client):
    good = client.post("/kmap", data={"n": "4", "minterms": "4,8,10,11,12,15", "dontcares": "9,14"})
    assert good.status_code == 200
    assert b"Minimal expression" in good.data and b"alert-danger" not in good.data
    bad = client.post("/kmap", data={"n": "3", "minterms": "8", "dontcares": ""})
    assert bad.status_code == 200 and b"alert-danger" in bad.data


def test_unknown_page_shows_our_404_page(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert b"Page not found" in response.data


def test_oversized_request_is_rejected(client):
    response = client.post("/truth-table", data={"expression": "A" * 100_000})
    assert response.status_code == 413
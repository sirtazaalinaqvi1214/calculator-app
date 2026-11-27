import pytest

from app import create_app
from calculator import CalculatorError, calculate


@pytest.mark.parametrize(
    "expression, expected",
    [
        ("1+2", "3"),
        ("2*3+4", "10"),
        ("2*(3+4)", "14"),
        ("10/4", "2.5"),
        ("2^10", "1024"),
        ("-5+2", "-3"),
        ("7%3", "1"),
        ("sqrt(16)", "4"),
        ("0.1+0.2", "0.3"),
        ("pi", "3.14159265359"),
        ("abs(-3)", "3"),
    ],
)
def test_valid_expressions(expression, expected):
    assert calculate(expression) == expected


@pytest.mark.parametrize(
    "expression",
    [
        "",
        "   ",
        "1/0",
        "1+",
        "sqrt(-1)",
        "2^100000",
        "__import__('os').system('ls')",
        "open('x')",
        "'a'*5",
        "1" * 300,
        "(" * 150 + "1" + ")" * 150,
    ],
)
def test_invalid_expressions_raise(expression):
    with pytest.raises(CalculatorError):
        calculate(expression)


@pytest.fixture
def client():
    return create_app().test_client()


def test_index_page(client):
    assert client.get("/").status_code == 200


def test_api_success(client):
    res = client.post("/api/calculate", json={"expression": "6*7"})
    assert res.status_code == 200
    assert res.get_json() == {"result": "42"}


def test_api_error(client):
    res = client.post("/api/calculate", json={"expression": "1/0"})
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_api_bad_body(client):
    assert client.post("/api/calculate", data="nope").status_code == 400
    assert client.post("/api/calculate", json=[1, 2]).status_code == 400

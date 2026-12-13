import pytest

from app.services.calculation import calculate
from app.schemas.calculation import OperationType


def test_addition():
    assert calculate(OperationType.ADD, [5, 10, 15]) == 30


def test_subtraction():
    assert calculate(OperationType.SUBTRACT, [20, 5, 3]) == 12


def test_multiplication():
    assert calculate(OperationType.MULTIPLY, [2, 3, 4]) == 24


def test_division():
    assert calculate(OperationType.DIVIDE, [100, 5, 2]) == 10


def test_division_by_zero():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        calculate(OperationType.DIVIDE, [10, 0])


def test_insufficient_inputs():
    with pytest.raises(ValueError):
        calculate(OperationType.ADD, [5])


def test_negative_numbers():
    assert calculate(OperationType.ADD, [-5, 10, -2]) == 3


def test_decimal_numbers():
    assert calculate(
        OperationType.ADD, [1.5, 2.3]
    ) == pytest.approx(3.8)


def test_non_finite_inputs():
    with pytest.raises(ValueError):
        calculate(OperationType.ADD, [float("inf"), 5])


def test_non_finite_result():
    with pytest.raises(ValueError):
        calculate(OperationType.MULTIPLY, [1e308, 1e308])
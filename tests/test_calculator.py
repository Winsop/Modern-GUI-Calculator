"""Unit tests for the CalculatorEngine core calculation engine."""

import pytest
import sys
import os

# Add parent directory to sys.path so we can import calculator modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from calculator import CalculatorEngine

@pytest.fixture
def engine() -> CalculatorEngine:
    """Fixture returning a fresh instance of CalculatorEngine."""
    return CalculatorEngine()

def test_initial_state(engine) -> None:
    assert engine.expression == ""

def test_basic_arithmetic(engine) -> None:
    engine.input("5")
    engine.input("+")
    engine.input("3")
    assert engine.expression == "5+3"
    assert engine.calculate() == "8"
    assert engine.expression == "8"

def test_subtraction(engine) -> None:
    engine.input("1")
    engine.input("0")
    engine.input("−") # Unicode minus
    engine.input("7")
    assert engine.calculate() == "3"

def test_multiplication(engine) -> None:
    engine.input("6")
    engine.input("×") # Unicode times
    engine.input("7")
    assert engine.calculate() == "42"

def test_division(engine) -> None:
    engine.input("1")
    engine.input("5")
    engine.input("÷") # Unicode divide
    engine.input("3")
    assert engine.calculate() == "5"

def test_float_division(engine) -> None:
    engine.input("5")
    engine.input("÷")
    engine.input("2")
    assert engine.calculate() == "2.5"

def test_decimal_input(engine) -> None:
    engine.input("2")
    engine.input(".")
    engine.input("5")
    engine.input("+")
    engine.input("1")
    engine.input(".")
    engine.input("2")
    assert engine.calculate() == "3.7"

def test_multiple_decimals_guard(engine) -> None:
    engine.input("2")
    engine.input(".")
    engine.input("5")
    engine.input(".") # Should be ignored
    engine.input("5")
    assert engine.expression == "2.55"

def test_division_by_zero(engine) -> None:
    engine.input("5")
    engine.input("÷")
    engine.input("0")
    assert engine.calculate() == "Error"

def test_empty_calculation(engine) -> None:
    assert engine.calculate() == "Error"

def test_invalid_syntax(engine) -> None:
    engine.expression = "5+*3" # force bad expression directly (bypass UI input guard)
    assert engine.calculate() == "Error"

def test_unbalanced_parentheses(engine) -> None:
    engine.input("(")
    engine.input("5")
    engine.input("+")
    engine.input("3")
    # Auto-close parenthesis should evaluate 5+3 inside () -> 8
    assert engine.calculate() == "8"

def test_negative_numbers(engine) -> None:
    # Starting with negative sign
    engine.input("−")
    engine.input("5")
    engine.input("+")
    engine.input("3")
    assert engine.calculate() == "-2"

def test_consecutive_operators_guard(engine) -> None:
    engine.input("5")
    engine.input("+")
    engine.input("−") # standard replacement rule: replaces + with −
    assert engine.expression == "5−"
    engine.input("3")
    assert engine.calculate() == "2"

def test_unary_minus_after_operator(engine) -> None:
    engine.input("5")
    engine.input("×")
    engine.input("−") # should be appended as unary minus
    assert engine.expression == "5×−"
    engine.input("2")
    assert engine.calculate() == "-10"

def test_large_numbers_and_exponents(engine) -> None:
    engine.input("2")
    engine.input("^") # display power
    engine.input("1")
    engine.input("0")
    assert engine.calculate() == "1024"

def test_large_exponent_guard(engine) -> None:
    # Base/exponent limit check to avoid hangs
    engine.expression = "2^1001"
    assert engine.calculate() == "Error"
    
    engine.expression = "99999999999999^10"
    assert engine.calculate() == "Error"

def test_backspace(engine) -> None:
    engine.input("5")
    engine.input("+")
    engine.input("3")
    assert engine.backspace() == "5+"
    assert engine.backspace() == "5"
    assert engine.backspace() == ""
    assert engine.backspace() == ""

def test_clear(engine) -> None:
    engine.input("5")
    engine.input("+")
    engine.clear()
    assert engine.expression == ""

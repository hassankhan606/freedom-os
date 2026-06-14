import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from skills.calculator import skill as calc


def test_match_calculate():
    assert calc.match("calculate 5 * 3")
    assert calc.match("what is 5 + 2")
    assert not calc.match("what is your name")


def test_basic_arithmetic():
    assert "17" in calc.handle("calculate 5 * 3 + 2", kernel=None)


def test_power_and_functions():
    result = calc.handle("calculate sqrt(16)", kernel=None)
    assert "4" in result


def test_unsafe_expression_blocked():
    result = calc.handle("calculate __import__('os')", kernel=None)
    assert "not allowed" in result or "Couldn't evaluate" in result

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from skills.unit_converter import skill as conv


def test_temperature_conversion():
    result = conv.handle("25 celsius to fahrenheit", kernel=None)
    assert "77.00" in result


def test_length_conversion():
    result = conv.handle("convert 100 km to miles", kernel=None)
    assert "62.13" in result


def test_weight_conversion():
    result = conv.handle("convert 10 kg to lbs", kernel=None)
    assert "22.0462" in result

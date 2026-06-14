import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from skills.text_tools import skill as tt


def test_word_count():
    result = tt.handle("word count: the quick brown fox", kernel=None)
    assert "Words: 4" in result


def test_uppercase():
    result = tt.handle("uppercase: hello world", kernel=None)
    assert result == "HELLO WORLD"


def test_reverse():
    result = tt.handle("reverse this: abc", kernel=None)
    assert result == "cba"

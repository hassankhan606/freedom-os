import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.kernel import Kernel


def test_kernel_loads_skills():
    k = Kernel()
    skills = k.plugins.list_skills()
    names = [s["name"] for s in skills]
    assert "calculator" in names
    assert "system_monitor" in names
    assert "notes" in names
    k.shutdown()


def test_kernel_process_calculator():
    k = Kernel()
    response = k.process("calculate 10 / 2")
    assert "5" in response
    k.shutdown()


def test_kernel_process_notes():
    k = Kernel()
    response = k.process("note that test note from pytest")
    assert "Note saved" in response
    listing = k.process("list notes")
    assert "test note from pytest" in listing
    k.shutdown()

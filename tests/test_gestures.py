import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "vision"))
from gestures import Debouncer, command_for  # noqa: E402


def hand(index_up: bool, ring_up: bool):
    pts = [(0.5, 0.5)] * 21
    pts = list(pts)
    pts[6], pts[14] = (0.5, 0.5), (0.6, 0.5)
    pts[8] = (0.5, 0.3 if index_up else 0.6)
    pts[16] = (0.6, 0.3 if ring_up else 0.6)
    return pts


def test_commands():
    assert command_for(hand(True, False)) == "G"
    assert command_for(hand(False, True)) == "Y"
    assert command_for(hand(True, True)) == "A"
    assert command_for(hand(False, False)) == "O"
    assert command_for(None) == "O"


def test_debouncer_ignores_flicker():
    d = Debouncer(frames=3)
    assert [d.update(c) for c in "GOGGG"] == ["O", "O", "O", "O", "G"]

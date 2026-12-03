"""Unit tests for the generated railway crossing controller (Phase 3: includes double-track regression tests)."""

from python.generated_crossing import RailwayCrossing


def test_initial_state_is_safe() -> None:
    crossing = RailwayCrossing()
    assert crossing.trains_approaching == 0
    assert crossing.alarm_on is False
    assert crossing.gate_closed is False
    assert crossing.check_invariants() is True


def test_single_train_approach_and_leave() -> None:
    crossing = RailwayCrossing()
    crossing.train_approach()
    assert crossing.trains_approaching == 1
    assert crossing.alarm_on is True
    assert crossing.gate_closed is True
    assert crossing.check_invariants() is True

    crossing.train_leave()
    assert crossing.trains_approaching == 0
    assert crossing.alarm_on is False
    assert crossing.gate_closed is False
    assert crossing.check_invariants() is True


def test_train_leave_when_no_train_is_noop() -> None:
    crossing = RailwayCrossing()
    crossing.train_leave()
    assert crossing.trains_approaching == 0
    assert crossing.gate_closed is False
    assert crossing.check_invariants() is True


def test_manual_reset_when_clear() -> None:
    crossing = RailwayCrossing()
    crossing.manual_reset()
    assert crossing.trains_approaching == 0
    assert crossing.alarm_on is False
    assert crossing.gate_closed is False
    assert crossing.check_invariants() is True


def test_manual_reset_ignored_while_train_present() -> None:
    crossing = RailwayCrossing()
    crossing.train_approach()
    crossing.manual_reset()
    assert crossing.trains_approaching == 1
    assert crossing.gate_closed is True
    assert crossing.check_invariants() is True


def test_double_track_keeps_gate_closed_until_last_train_leaves() -> None:
    """Edge case discovered by Lean 4: second train still approaching when first train leaves."""
    crossing = RailwayCrossing()
    crossing.train_approach()  # Train 1 approaches
    crossing.train_approach()  # Train 2 approaches on second track
    assert crossing.trains_approaching == 2
    assert crossing.gate_closed is True
    assert crossing.alarm_on is True
    assert crossing.check_invariants() is True

    crossing.train_leave()  # Train 1 leaves; Train 2 is still present!
    assert crossing.trains_approaching == 1
    assert crossing.gate_closed is True
    assert crossing.alarm_on is True
    assert crossing.check_invariants() is True

    crossing.train_leave()  # Train 2 leaves; now safe to open
    assert crossing.trains_approaching == 0
    assert crossing.gate_closed is False
    assert crossing.alarm_on is False
    assert crossing.check_invariants() is True

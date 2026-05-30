from datetime import date

from bus_tracker.alerts import due_thresholds, mark_thresholds_sent
from bus_tracker.state import AlertState


def test_due_thresholds_returns_unsent_thresholds_at_or_below_eta(tmp_path):
    state = AlertState(tmp_path / "state.json")
    today = date(2026, 5, 29)

    assert due_thresholds(eta_minutes=9.7, thresholds=[10, 5], state=state, day=today) == [
        10
    ]


def test_threshold_is_sent_once_per_day(tmp_path):
    state = AlertState(tmp_path / "state.json")
    today = date(2026, 5, 29)

    mark_thresholds_sent(state, today, [10])

    assert due_thresholds(eta_minutes=9.0, thresholds=[10, 5], state=state, day=today) == []
    assert AlertState(tmp_path / "state.json").sent_thresholds(today) == {10}


def test_lower_threshold_can_fire_after_higher_threshold(tmp_path):
    state = AlertState(tmp_path / "state.json")
    today = date(2026, 5, 29)

    mark_thresholds_sent(state, today, [10])

    assert due_thresholds(eta_minutes=4.9, thresholds=[10, 5], state=state, day=today) == [
        5
    ]


def test_thresholds_reset_on_next_day(tmp_path):
    state = AlertState(tmp_path / "state.json")
    first_day = date(2026, 5, 29)
    next_day = date(2026, 5, 30)

    mark_thresholds_sent(state, first_day, [10, 5])

    assert due_thresholds(eta_minutes=9.0, thresholds=[10, 5], state=state, day=next_day) == [
        10
    ]

from datetime import date

from bus_tracker.state import AlertState


def due_thresholds(
    eta_minutes: float,
    thresholds: list[int],
    state: AlertState,
    day: date,
) -> list[int]:
    sent = state.sent_thresholds(day)
    return [
        threshold
        for threshold in sorted(thresholds, reverse=True)
        if eta_minutes <= threshold and threshold not in sent
    ]


def mark_thresholds_sent(state: AlertState, day: date, thresholds: list[int]) -> None:
    for threshold in thresholds:
        state.mark_sent(day, threshold)

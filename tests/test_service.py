from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from bus_tracker.config import Settings
from bus_tracker.cordontrack import BusLocation
from bus_tracker.eta import EtaEstimate
from bus_tracker.service import build_alert_message, run_once, within_watch_window
from bus_tracker.state import AlertState


class RecordingNotifier:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)


def make_settings(tmp_path):
    return Settings(
        rto="EXAMPLE-BUS-001",
        destination_latitude=0.0,
        destination_longitude=0.01,
        timezone=ZoneInfo("Asia/Kolkata"),
        watch_start="07:00",
        watch_end="07:50",
        poll_interval_seconds=60,
        stale_after_seconds=300,
        thresholds_minutes=[10, 5],
        fallback_average_speed_kmph=18,
        state_path=tmp_path / "state.json",
        notifier="stdout",
        telegram_bot_token=None,
        telegram_chat_id=None,
    )


def make_location(reported_at):
    return BusLocation(
        rto="EXAMPLE-BUS-001",
        latitude=0.0,
        longitude=0.0,
        reported_at=reported_at,
        speed_kmph=0,
        gps_status="1",
        direction=270,
        description="Example waypoint",
    )


def test_within_watch_window_inclusive_start_exclusive_end():
    tz = ZoneInfo("Asia/Kolkata")

    assert within_watch_window(datetime(2026, 5, 29, 7, 0, tzinfo=tz), "07:00", "07:50")
    assert not within_watch_window(
        datetime(2026, 5, 29, 7, 50, tzinfo=tz), "07:00", "07:50"
    )


def test_run_once_skips_stale_location(tmp_path):
    settings = make_settings(tmp_path)
    now = datetime(2026, 5, 29, 7, 30, tzinfo=settings.timezone)
    notifier = RecordingNotifier()

    sent = run_once(
        settings,
        AlertState(settings.state_path),
        notifier,
        now=now,
        fetch_payload=lambda rto: {"status": True},
        parse_payload=lambda payload, timezone: make_location(
            datetime(2026, 5, 29, 7, 20, tzinfo=settings.timezone)
        ),
        estimate_eta=lambda location: EtaEstimate(540, 5000, "osrm"),
    )

    assert sent == []
    assert notifier.messages == []


def test_run_once_sends_due_alert_and_marks_state(tmp_path):
    settings = make_settings(tmp_path)
    now = datetime(2026, 5, 29, 7, 30, tzinfo=settings.timezone)
    notifier = RecordingNotifier()

    sent = run_once(
        settings,
        AlertState(settings.state_path),
        notifier,
        now=now,
        fetch_payload=lambda rto: {"status": True},
        parse_payload=lambda payload, timezone: make_location(
            datetime(2026, 5, 29, 7, 29, tzinfo=settings.timezone)
        ),
        estimate_eta=lambda location: EtaEstimate(540, 5000, "osrm"),
    )

    assert sent == [10]
    assert "10 minutes" in notifier.messages[0]
    assert AlertState(settings.state_path).sent_thresholds(date(2026, 5, 29)) == {10}


def test_build_alert_message_includes_eta_distance_timestamp_and_location():
    location = make_location(datetime(2026, 5, 29, 7, 29, tzinfo=ZoneInfo("Asia/Kolkata")))
    estimate = EtaEstimate(330, 4900, "osrm")

    message = build_alert_message(5, location, estimate)

    assert "5 minutes" in message
    assert "ETA 5.5 min" in message
    assert "4.9 km" in message
    assert "07:29:00" in message
    assert "Example waypoint" in message

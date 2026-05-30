import argparse
import time
from collections.abc import Callable
from datetime import datetime

from bus_tracker.alerts import due_thresholds, mark_thresholds_sent
from bus_tracker.config import Settings, load_settings
from bus_tracker.cordontrack import (
    BusLocation,
    fetch_location_payload,
    is_stale,
    parse_cordontrack_response,
)
from bus_tracker.eta import EtaEstimate, route_eta
from bus_tracker.notifiers import Notifier, build_notifier
from bus_tracker.state import AlertState


def within_watch_window(now: datetime, watch_start: str, watch_end: str) -> bool:
    current = now.time()
    start = datetime.strptime(watch_start, "%H:%M").time()
    end = datetime.strptime(watch_end, "%H:%M").time()
    return start <= current < end


def run_once(
    settings: Settings,
    state: AlertState,
    notifier: Notifier,
    now: datetime | None = None,
    fetch_payload: Callable[[str], dict] = fetch_location_payload,
    parse_payload: Callable[[dict, object], BusLocation] = parse_cordontrack_response,
    estimate_eta: Callable[[BusLocation], EtaEstimate] | None = None,
) -> list[int]:
    current_time = now or datetime.now(settings.timezone)
    payload = fetch_payload(settings.rto)
    location = parse_payload(payload, settings.timezone)

    if is_stale(location.reported_at, current_time, settings.stale_after_seconds):
        return []

    estimator = estimate_eta or (
        lambda current_location: route_eta(
            current_location.latitude,
            current_location.longitude,
            settings.destination_latitude,
            settings.destination_longitude,
            settings.fallback_average_speed_kmph,
        )
    )
    estimate = estimator(location)
    due = due_thresholds(
        estimate.duration_minutes,
        settings.thresholds_minutes,
        state,
        current_time.date(),
    )

    for threshold in due:
        notifier.send(build_alert_message(threshold, location, estimate))

    mark_thresholds_sent(state, current_time.date(), due)
    return due


def build_alert_message(
    threshold_minutes: int,
    location: BusLocation,
    estimate: EtaEstimate,
) -> str:
    return (
        f"Bus is within {threshold_minutes} minutes. "
        f"ETA {estimate.duration_minutes:.1f} min, "
        f"distance {estimate.distance_meters / 1000:.1f} km ({estimate.source}). "
        f"Tracker time {location.reported_at.strftime('%H:%M:%S')}. "
        f"Location: {location.description}"
    )


def sleep_until_next_poll(seconds: int) -> None:
    time.sleep(seconds)


def run_service(settings: Settings) -> None:
    state = AlertState(settings.state_path)
    notifier = build_notifier(settings)
    while True:
        now = datetime.now(settings.timezone)
        if within_watch_window(now, settings.watch_start, settings.watch_end):
            run_once(settings, state, notifier, now=now)
        sleep_until_next_poll(settings.poll_interval_seconds)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true", help="Run one poll cycle and exit")
    args = parser.parse_args(argv)
    settings = load_settings()

    if args.once:
        run_once(settings, AlertState(settings.state_path), build_notifier(settings))
        return 0

    run_service(settings)
    return 0

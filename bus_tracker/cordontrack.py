from dataclasses import dataclass
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

import requests


class CordonTrackError(RuntimeError):
    pass


@dataclass(frozen=True)
class BusLocation:
    rto: str
    latitude: float
    longitude: float
    reported_at: datetime
    speed_kmph: float | None
    gps_status: str | None
    direction: int | None
    description: str


def fetch_location_payload(rto: str, timeout_seconds: float = 10.0) -> dict[str, Any]:
    url = "https://cordontrack.com/api/v1/vehicle/live_vehicles_urltrack"
    response = requests.get(url, params={"rto": rto}, timeout=timeout_seconds)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise CordonTrackError("Unexpected CordonTrack response")
    return payload


def parse_cordontrack_response(payload: dict[str, Any], timezone: ZoneInfo) -> BusLocation:
    data = payload.get("data")
    if not isinstance(data, list) or not data:
        raise CordonTrackError("No vehicle data")

    vehicle = data[0]
    if not isinstance(vehicle, dict):
        raise CordonTrackError("Invalid vehicle data")

    try:
        latitude = float(vehicle["latitude"])
        longitude = float(vehicle["longitude"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CordonTrackError("Invalid coordinates") from exc

    try:
        reported_at = datetime.strptime(
            str(vehicle["datetime"]), "%d-%m-%Y %H:%M:%S"
        ).replace(tzinfo=timezone)
    except (KeyError, TypeError, ValueError) as exc:
        raise CordonTrackError("Invalid timestamp") from exc

    return BusLocation(
        rto=str(vehicle.get("rto") or ""),
        latitude=latitude,
        longitude=longitude,
        reported_at=reported_at,
        speed_kmph=_optional_float(vehicle.get("speed")),
        gps_status=_optional_str(vehicle.get("gps_status")),
        direction=_optional_int(vehicle.get("direction")),
        description=str(vehicle.get("location") or ""),
    )


def is_stale(reported_at: datetime, now: datetime, max_age_seconds: int) -> bool:
    return (now - reported_at).total_seconds() > max_age_seconds


def _optional_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _optional_int(value: Any) -> int | None:
    if value in (None, ""):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _optional_str(value: Any) -> str | None:
    if value in (None, ""):
        return None
    return str(value)

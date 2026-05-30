from collections.abc import Callable
from dataclasses import dataclass
from math import atan2, cos, radians, sin, sqrt
from typing import Any

import requests


@dataclass(frozen=True)
class EtaEstimate:
    duration_seconds: float
    distance_meters: float
    source: str

    @property
    def duration_minutes(self) -> float:
        return self.duration_seconds / 60


def haversine_meters(
    start_latitude: float,
    start_longitude: float,
    end_latitude: float,
    end_longitude: float,
) -> float:
    radius_meters = 6_371_000
    start_lat = radians(start_latitude)
    end_lat = radians(end_latitude)
    delta_lat = radians(end_latitude - start_latitude)
    delta_lon = radians(end_longitude - start_longitude)

    a = (
        sin(delta_lat / 2) ** 2
        + cos(start_lat) * cos(end_lat) * sin(delta_lon / 2) ** 2
    )
    return 2 * radius_meters * atan2(sqrt(a), sqrt(1 - a))


def parse_osrm_route(payload: dict[str, Any]) -> EtaEstimate:
    routes = payload.get("routes")
    if not isinstance(routes, list) or not routes:
        raise ValueError("No OSRM route")

    route = routes[0]
    try:
        return EtaEstimate(
            duration_seconds=float(route["duration"]),
            distance_meters=float(route["distance"]),
            source="osrm",
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("Invalid OSRM route") from exc


def fallback_eta(
    start_latitude: float,
    start_longitude: float,
    end_latitude: float,
    end_longitude: float,
    average_speed_kmph: float,
) -> EtaEstimate:
    distance = haversine_meters(
        start_latitude, start_longitude, end_latitude, end_longitude
    )
    meters_per_second = average_speed_kmph * 1000 / 3600
    return EtaEstimate(
        duration_seconds=distance / meters_per_second,
        distance_meters=distance,
        source="fallback",
    )


def route_eta(
    start_latitude: float,
    start_longitude: float,
    end_latitude: float,
    end_longitude: float,
    average_speed_kmph: float,
    http_get: Callable[..., Any] = requests.get,
    timeout_seconds: float = 10.0,
) -> EtaEstimate:
    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{start_longitude},{start_latitude};{end_longitude},{end_latitude}"
    )
    params = {"overview": "false", "alternatives": "false", "steps": "false"}

    try:
        response = http_get(url, params=params, timeout=timeout_seconds)
        response.raise_for_status()
        return parse_osrm_route(response.json())
    except Exception:
        return fallback_eta(
            start_latitude,
            start_longitude,
            end_latitude,
            end_longitude,
            average_speed_kmph,
        )

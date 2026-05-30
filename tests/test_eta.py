import pytest

from bus_tracker.eta import (
    EtaEstimate,
    fallback_eta,
    haversine_meters,
    parse_osrm_route,
    route_eta,
)


def test_haversine_meters_returns_distance_between_coordinates():
    distance = haversine_meters(
        0.0,
        0.0,
        0.0,
        0.01,
    )

    assert distance == pytest.approx(1112, abs=5)


def test_parse_osrm_route_returns_route_distance_and_duration():
    payload = {
        "code": "Ok",
        "routes": [
            {
                "duration": 348.9,
                "distance": 5571.1,
            }
        ],
    }

    estimate = parse_osrm_route(payload)

    assert estimate.duration_seconds == pytest.approx(348.9)
    assert estimate.distance_meters == pytest.approx(5571.1)
    assert estimate.source == "osrm"


def test_parse_osrm_route_rejects_missing_routes():
    with pytest.raises(ValueError, match="No OSRM route"):
        parse_osrm_route({"code": "Ok", "routes": []})


def test_fallback_eta_uses_straight_line_distance_and_average_speed():
    estimate = fallback_eta(
        0.0,
        0.0,
        0.0,
        0.01,
        average_speed_kmph=18,
    )

    assert estimate.duration_seconds == pytest.approx(222, abs=5)
    assert estimate.distance_meters == pytest.approx(1112, abs=5)
    assert estimate.source == "fallback"


def test_route_eta_falls_back_when_osrm_client_fails():
    def failing_client(url, params, timeout):
        raise RuntimeError("network down")

    estimate = route_eta(
        0.0,
        0.0,
        0.0,
        0.01,
        average_speed_kmph=18,
        http_get=failing_client,
    )

    assert isinstance(estimate, EtaEstimate)
    assert estimate.source == "fallback"

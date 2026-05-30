from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from bus_tracker.cordontrack import CordonTrackError, is_stale, parse_cordontrack_response


def test_parse_cordontrack_response_normalizes_valid_vehicle():
    payload = {
        "status": True,
        "data": [
            {
                "rto": "EXAMPLE-BUS-001",
                "latitude": "0.000000",
                "longitude": "0.000000",
                "datetime": "29-05-2026 07:25:06",
                "speed": "0",
                "gps_status": "1",
                "direction": "270",
                "location": "Example waypoint",
            }
        ],
    }

    location = parse_cordontrack_response(payload, ZoneInfo("Asia/Kolkata"))

    assert location.rto == "EXAMPLE-BUS-001"
    assert location.latitude == 0.0
    assert location.longitude == 0.0
    assert location.speed_kmph == 0.0
    assert location.gps_status == "1"
    assert location.direction == 270
    assert location.reported_at == datetime(
        2026, 5, 29, 7, 25, 6, tzinfo=ZoneInfo("Asia/Kolkata")
    )
    assert location.description == "Example waypoint"


def test_parse_cordontrack_response_rejects_missing_vehicle_data():
    with pytest.raises(CordonTrackError, match="No vehicle data"):
        parse_cordontrack_response({"status": True, "data": []}, ZoneInfo("Asia/Kolkata"))


def test_parse_cordontrack_response_rejects_invalid_coordinates():
    payload = {
        "status": True,
        "data": [
            {
                "rto": "EXAMPLE-BUS-001",
                "latitude": "",
                "longitude": "0.000000",
                "datetime": "29-05-2026 07:25:06",
            }
        ],
    }

    with pytest.raises(CordonTrackError, match="Invalid coordinates"):
        parse_cordontrack_response(payload, ZoneInfo("Asia/Kolkata"))


def test_is_stale_compares_reported_time_with_limit():
    now = datetime(2026, 5, 29, 7, 35, tzinfo=ZoneInfo("Asia/Kolkata"))
    fresh = now - timedelta(minutes=2)
    stale = now - timedelta(minutes=8)

    assert is_stale(fresh, now, max_age_seconds=300) is False
    assert is_stale(stale, now, max_age_seconds=300) is True

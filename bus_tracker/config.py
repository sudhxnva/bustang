import os
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    rto: str
    destination_latitude: float
    destination_longitude: float
    timezone: ZoneInfo
    watch_start: str
    watch_end: str
    poll_interval_seconds: int
    stale_after_seconds: int
    thresholds_minutes: list[int]
    fallback_average_speed_kmph: float
    state_path: Path
    notifier: str
    telegram_bot_token: str | None
    telegram_chat_id: str | None


def load_settings(environ: dict[str, str] | None = None) -> Settings:
    env = environ or os.environ
    rto = _required(env, "RTO")
    destination_latitude = _required_float(env, "DEST_LAT")
    destination_longitude = _required_float(env, "DEST_LON")
    timezone = ZoneInfo(env.get("TIMEZONE", "Asia/Kolkata"))
    notifier = env.get("NOTIFIER", "stdout").lower()
    telegram_bot_token = env.get("TELEGRAM_BOT_TOKEN")
    telegram_chat_id = env.get("TELEGRAM_CHAT_ID")

    if notifier == "telegram":
        if not telegram_bot_token:
            raise ConfigError("TELEGRAM_BOT_TOKEN is required for Telegram")
        if not telegram_chat_id:
            raise ConfigError("TELEGRAM_CHAT_ID is required for Telegram")
    elif notifier != "stdout":
        raise ConfigError(f"Unsupported notifier: {notifier}")

    return Settings(
        rto=rto,
        destination_latitude=destination_latitude,
        destination_longitude=destination_longitude,
        timezone=timezone,
        watch_start=env.get("WATCH_START", "07:00"),
        watch_end=env.get("WATCH_END", "07:50"),
        poll_interval_seconds=int(env.get("POLL_INTERVAL_SECONDS", "60")),
        stale_after_seconds=int(env.get("STALE_AFTER_SECONDS", "300")),
        thresholds_minutes=_parse_thresholds(env.get("ALERT_THRESHOLDS", "10,5")),
        fallback_average_speed_kmph=float(env.get("FALLBACK_AVERAGE_SPEED_KMPH", "18")),
        state_path=Path(env.get("STATE_PATH", "/data/bus-tracker-state.json")),
        notifier=notifier,
        telegram_bot_token=telegram_bot_token,
        telegram_chat_id=telegram_chat_id,
    )


def _required(env: dict[str, str], name: str) -> str:
    value = env.get(name)
    if not value:
        raise ConfigError(f"{name} is required")
    return value


def _required_float(env: dict[str, str], name: str) -> float:
    value = _required(env, name)
    try:
        return float(value)
    except ValueError as exc:
        raise ConfigError(f"{name} must be a number") from exc


def _parse_thresholds(value: str) -> list[int]:
    try:
        thresholds = [int(part.strip()) for part in value.split(",") if part.strip()]
    except ValueError as exc:
        raise ConfigError("ALERT_THRESHOLDS must be comma-separated minutes") from exc
    if not thresholds:
        raise ConfigError("ALERT_THRESHOLDS must not be empty")
    return sorted(thresholds, reverse=True)

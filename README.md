# Bustang

Dockerized school bus ETA alerts for CordonTrack.

The service polls CordonTrack for the configured bus identifier, estimates ETA to the configured stop, and sends alerts once per day when the ETA crosses the configured thresholds.

## Quick Start

```bash
cp .env.example .env
docker build -t bustang .
docker run --rm --env-file .env -v bustang-data:/data bustang
```

For a single test poll:

```bash
docker run --rm --env-file .env -v bustang-data:/data bustang python -m bus_tracker --once
```

With the default `.env.example`, notifications print to stdout.

## Configuration

Required:

- `RTO`: bus identifier.
- `DEST_LAT`: stop latitude.
- `DEST_LON`: stop longitude.

Common optional values:

- `TIMEZONE`: defaults to `Asia/Kolkata`.
- `WATCH_START`: defaults to `07:00`.
- `WATCH_END`: defaults to `07:50`.
- `POLL_INTERVAL_SECONDS`: defaults to `60`.
- `STALE_AFTER_SECONDS`: defaults to `300`.
- `ALERT_THRESHOLDS`: defaults to `10,5`.
- `FALLBACK_AVERAGE_SPEED_KMPH`: defaults to `18`.
- `STATE_PATH`: defaults to `/data/bus-tracker-state.json`.
- `NOTIFIER`: `stdout` or `telegram`.

## Telegram

Set:

```env
NOTIFIER=telegram
TELEGRAM_BOT_TOKEN=123456:replace-me
TELEGRAM_CHAT_ID=123456789
```

The service sends Telegram `sendMessage` calls directly. It does not store the token except wherever you provide environment variables on the server.

## ETA Behavior

ETA uses OSRM driving route duration first. If OSRM is unavailable, it falls back to straight-line distance divided by `FALLBACK_AVERAGE_SPEED_KMPH`.

The service ignores tracker samples older than `STALE_AFTER_SECONDS`. This prevents stale GPS data from triggering false alerts.

## Local Development

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/python -m pytest -v
```

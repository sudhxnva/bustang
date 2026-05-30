# Bus Tracker Design

## Goal

Build a Dockerized service that monitors the CordonTrack public tracking endpoint for a configured bus and announces when the bus is about 10 minutes and 5 minutes from a configured destination.

## Runtime

The service runs as a long-lived Docker container on a Linux server. It polls only during a configurable morning watch window in the configured timezone. It stores daily alert state in a mounted JSON file so restarts do not repeat the same 10-minute or 5-minute alert.

## Data Source

The tracker fetches:

`https://cordontrack.com/api/v1/vehicle/live_vehicles_urltrack?rto=<RTO>`

Only these fields are used: `rto`, `latitude`, `longitude`, `datetime`, `speed`, `gps_status`, `direction`, and `location`. Device identifiers in the response are ignored.

## ETA

Primary ETA uses OSRM public routing from the current bus coordinate to the destination coordinate. If routing fails, the service falls back to straight-line distance divided by a configurable fallback average speed.

The service rejects stale samples older than a configurable limit and rejects samples with invalid or missing coordinates.

## Alerts

Thresholds default to `10,5` minutes. Each threshold is sent at most once per local date. The message includes the threshold, estimated ETA, route distance when available, CordonTrack timestamp, and current readable location.

## Notification Channels

The first implementation supports:

- `stdout`, always available for testing and logs.
- `telegram`, enabled by `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.

Alexa can be added later as another notifier without changing tracker logic.

## Testing

Unit tests cover location parsing, stale sample rejection, ETA fallback, threshold firing behavior, daily reset behavior, and notifier selection. Integration with the live CordonTrack endpoint remains manual because it depends on the bus being active.

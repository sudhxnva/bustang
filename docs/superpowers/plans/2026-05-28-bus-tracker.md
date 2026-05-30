# Bus Tracker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Dockerized Python service that monitors a school bus tracking endpoint and sends once-per-day ETA threshold alerts.

**Architecture:** A small Python package separates data fetching, ETA calculation, alert decisioning, notification delivery, configuration, persistent state, and the polling loop. The service uses environment variables for deployment config and a mounted JSON state file for daily alert deduplication.

**Tech Stack:** Python 3.12, `requests`, `pytest`, Docker, OSRM HTTP route API.

---

## File Structure

- `pyproject.toml`: package metadata, runtime dependencies, pytest configuration.
- `README.md`: local, Docker, and Telegram setup instructions.
- `Dockerfile`: container image for the long-running service.
- `.dockerignore`: excludes local caches and Git metadata from image context.
- `.env.example`: documented environment variables.
- `bus_tracker/config.py`: environment parsing and typed settings.
- `bus_tracker/cordontrack.py`: CordonTrack fetch and response normalization.
- `bus_tracker/eta.py`: route ETA and fallback ETA calculation.
- `bus_tracker/state.py`: JSON-backed daily alert state.
- `bus_tracker/alerts.py`: threshold decision logic.
- `bus_tracker/notifiers.py`: stdout and Telegram notifiers.
- `bus_tracker/service.py`: polling loop and one-cycle orchestration.
- `bus_tracker/__main__.py`: `python -m bus_tracker` entrypoint.
- `tests/`: unit tests for each behavior-heavy module.

## Tasks

### Task 1: Project Skeleton

**Files:**
- Create: `pyproject.toml`
- Create: `bus_tracker/__init__.py`
- Create: `tests/test_import.py`

- [ ] Write a failing import smoke test for the package.
- [ ] Run `python3 -m pytest tests/test_import.py -v` and verify pytest or package import fails before dependencies/skeleton exist.
- [ ] Add `pyproject.toml` with `requests` and `pytest`, create `bus_tracker/__init__.py`.
- [ ] Run `python3 -m pytest tests/test_import.py -v` and verify it passes.

### Task 2: CordonTrack Parsing

**Files:**
- Create: `bus_tracker/cordontrack.py`
- Create: `tests/test_cordontrack.py`

- [ ] Write tests for normalizing a valid API response, rejecting missing coordinates, and detecting stale timestamps.
- [ ] Run `python3 -m pytest tests/test_cordontrack.py -v` and verify failures are for missing code.
- [ ] Implement `BusLocation`, `parse_cordontrack_response`, and `is_stale`.
- [ ] Run `python3 -m pytest tests/test_cordontrack.py -v` and verify it passes.

### Task 3: ETA Calculation

**Files:**
- Create: `bus_tracker/eta.py`
- Create: `tests/test_eta.py`

- [ ] Write tests for haversine distance, OSRM route parsing, and fallback ETA when route lookup fails.
- [ ] Run `python3 -m pytest tests/test_eta.py -v` and verify failures are for missing code.
- [ ] Implement `EtaEstimate`, `haversine_meters`, `parse_osrm_route`, and `fallback_eta`.
- [ ] Run `python3 -m pytest tests/test_eta.py -v` and verify it passes.

### Task 4: Daily Alert State and Decisions

**Files:**
- Create: `bus_tracker/state.py`
- Create: `bus_tracker/alerts.py`
- Create: `tests/test_alerts.py`

- [ ] Write tests for triggering 10 and 5 minute thresholds once per day and resetting on the next local date.
- [ ] Run `python3 -m pytest tests/test_alerts.py -v` and verify failures are for missing code.
- [ ] Implement JSON-backed `AlertState` and `due_thresholds`.
- [ ] Run `python3 -m pytest tests/test_alerts.py -v` and verify it passes.

### Task 5: Notifiers and Config

**Files:**
- Create: `bus_tracker/config.py`
- Create: `bus_tracker/notifiers.py`
- Create: `tests/test_config_notifiers.py`

- [ ] Write tests for environment defaults, Telegram config validation, stdout notifier output, and Telegram request payload construction.
- [ ] Run `python3 -m pytest tests/test_config_notifiers.py -v` and verify failures are for missing code.
- [ ] Implement `Settings`, `load_settings`, `StdoutNotifier`, `TelegramNotifier`, and `build_notifier`.
- [ ] Run `python3 -m pytest tests/test_config_notifiers.py -v` and verify it passes.

### Task 6: Service Orchestration

**Files:**
- Create: `bus_tracker/service.py`
- Create: `bus_tracker/__main__.py`
- Create: `tests/test_service.py`

- [ ] Write tests for one polling cycle skipping stale samples and sending due alerts for fresh samples.
- [ ] Run `python3 -m pytest tests/test_service.py -v` and verify failures are for missing code.
- [ ] Implement `run_once`, `within_watch_window`, `sleep_until_next_poll`, and CLI entrypoint.
- [ ] Run `python3 -m pytest tests/test_service.py -v` and verify it passes.

### Task 7: Docker and Documentation

**Files:**
- Create: `Dockerfile`
- Create: `.dockerignore`
- Create: `.env.example`
- Create: `README.md`

- [ ] Add Docker runtime files and documented environment variables.
- [ ] Run `python3 -m pytest -v` and verify all tests pass.
- [ ] Run `docker build -t bustang .` and verify the image builds.
- [ ] Run `docker run --rm --env-file .env.example bustang --once` with safe stdout config and verify it starts without import/config errors.

import json
from datetime import date
from pathlib import Path
from typing import Any


class AlertState:
    def __init__(self, path: Path | str):
        self.path = Path(path)

    def sent_thresholds(self, day: date) -> set[int]:
        data = self._read()
        values = data.get(day.isoformat(), [])
        if not isinstance(values, list):
            return set()
        return {int(value) for value in values}

    def mark_sent(self, day: date, threshold: int) -> None:
        data = self._read()
        key = day.isoformat()
        current = set()
        if isinstance(data.get(key), list):
            current = {int(value) for value in data[key]}
        current.add(int(threshold))
        data[key] = sorted(current, reverse=True)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")

    def _read(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
        if not isinstance(data, dict):
            return {}
        return data

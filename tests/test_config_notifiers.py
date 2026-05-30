import pytest

from bus_tracker.config import ConfigError, load_settings
from bus_tracker.notifiers import StdoutNotifier, TelegramNotifier, build_notifier


def test_load_settings_uses_defaults_for_core_tracker_config(monkeypatch):
    monkeypatch.setenv("RTO", "EXAMPLE-BUS-001")
    monkeypatch.setenv("DEST_LAT", "0.000000")
    monkeypatch.setenv("DEST_LON", "0.010000")
    monkeypatch.delenv("NOTIFIER", raising=False)

    settings = load_settings()

    assert settings.rto == "EXAMPLE-BUS-001"
    assert settings.destination_latitude == 0.0
    assert settings.destination_longitude == 0.01
    assert settings.thresholds_minutes == [10, 5]
    assert settings.notifier == "stdout"
    assert settings.timezone.key == "Asia/Kolkata"


def test_load_settings_requires_telegram_credentials(monkeypatch):
    monkeypatch.setenv("RTO", "EXAMPLE-BUS-001")
    monkeypatch.setenv("DEST_LAT", "0.000000")
    monkeypatch.setenv("DEST_LON", "0.010000")
    monkeypatch.setenv("NOTIFIER", "telegram")
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "123")

    with pytest.raises(ConfigError, match="TELEGRAM_BOT_TOKEN"):
        load_settings()


def test_stdout_notifier_prints_message(capsys):
    StdoutNotifier().send("Bus is 10 minutes away")

    assert "Bus is 10 minutes away" in capsys.readouterr().out


def test_telegram_notifier_posts_send_message_payload():
    calls = []

    def fake_post(url, json, timeout):
        calls.append({"url": url, "json": json, "timeout": timeout})

        class Response:
            def raise_for_status(self):
                return None

        return Response()

    notifier = TelegramNotifier("token", "chat-id", http_post=fake_post)
    notifier.send("Bus is 5 minutes away")

    assert calls == [
        {
            "url": "https://api.telegram.org/bottoken/sendMessage",
            "json": {"chat_id": "chat-id", "text": "Bus is 5 minutes away"},
            "timeout": 10,
        }
    ]


def test_build_notifier_returns_stdout_by_default(monkeypatch):
    monkeypatch.setenv("RTO", "EXAMPLE-BUS-001")
    monkeypatch.setenv("DEST_LAT", "0.000000")
    monkeypatch.setenv("DEST_LON", "0.010000")
    monkeypatch.setenv("NOTIFIER", "stdout")

    assert isinstance(build_notifier(load_settings()), StdoutNotifier)

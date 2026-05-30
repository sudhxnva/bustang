from collections.abc import Callable
from typing import Protocol

import requests

from bus_tracker.config import Settings


class Notifier(Protocol):
    def send(self, message: str) -> None:
        pass


class StdoutNotifier:
    def send(self, message: str) -> None:
        print(message, flush=True)


class TelegramNotifier:
    def __init__(
        self,
        bot_token: str,
        chat_id: str,
        http_post: Callable[..., object] = requests.post,
        timeout_seconds: float = 10,
    ):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.http_post = http_post
        self.timeout_seconds = timeout_seconds

    def send(self, message: str) -> None:
        response = self.http_post(
            f"https://api.telegram.org/bot{self.bot_token}/sendMessage",
            json={"chat_id": self.chat_id, "text": message},
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()


def build_notifier(settings: Settings) -> Notifier:
    if settings.notifier == "telegram":
        return TelegramNotifier(
            settings.telegram_bot_token or "",
            settings.telegram_chat_id or "",
        )
    return StdoutNotifier()

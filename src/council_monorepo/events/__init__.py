"""Source-neutral Events, Subscriptions, and a Router (INFRA D3).

An Event source (e.g. the Slack adapter in `council_monorepo.events.slack`) converts what it
receives into an `Event` and hands it to a `Router`, which delivers it to every handler whose
`Subscription` matches. New sources and event types need only a new Subscription.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

__all__ = ["Event", "Handler", "Router", "Subscription"]


@dataclass(frozen=True)
class Event:
    """One incoming event, in a form that does not depend on its source."""

    source: str
    type: str
    actor: str | None
    payload: dict[str, Any]
    received_at: datetime | None
    raw: Any


@dataclass(frozen=True)
class Subscription:
    """Events of one (source, type), optionally narrowed by a condition on the Event."""

    source: str
    type: str
    where: Callable[[Event], bool] | None = None

    def matches(self, event: Event) -> bool:
        if (event.source, event.type) != (self.source, self.type):
            return False
        return self.where is None or bool(self.where(event))


Handler = Callable[[Event], Any]


class Router:
    """Delivers each Event to the handler of every Subscription it matches."""

    def __init__(self) -> None:
        self._subscribers: list[tuple[Subscription, Handler]] = []

    def subscribe(self, subscription: Subscription, handler: Handler) -> None:
        self._subscribers.append((subscription, handler))

    def route(self, event: Event) -> None:
        """Deliver `event`; an Event no Subscription matches is dropped."""
        for subscription, handler in list(self._subscribers):
            if subscription.matches(event):
                handler(event)

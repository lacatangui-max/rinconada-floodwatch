"""A tiny observer pattern so views refresh when state changes."""

import logging

logger = logging.getLogger(__name__)


class Observable:
    """Holds a list of callbacks and calls them when notify() runs."""

    def __init__(self):
        self._listeners = []

    def subscribe(self, callback):
        """Register a callback. Returns a function that unsubscribes it."""
        self._listeners.append(callback)

        def unsubscribe():
            if callback in self._listeners:
                self._listeners.remove(callback)

        return unsubscribe

    def notify(self):
        """Tell every subscriber that the state changed."""
        for callback in list(self._listeners):
            callback()


class LiveBindings:
    """Remembers a view's subscriptions so they can be dropped together.

    A view calls bind() while it is built. The app calls clear() before it
    redraws, so a view that is no longer on screen stops getting updates.
    """

    def __init__(self):
        self._unsubscribers = []

    def bind(self, observable, callback):
        """Call callback whenever observable notifies; errors are logged."""

        def safe_callback():
            try:
                callback()
            except Exception:
                logger.exception("Live view update failed.")

        self._unsubscribers.append(observable.subscribe(safe_callback))

    def clear(self):
        """Drop every subscription made through this object."""
        for unsubscribe in self._unsubscribers:
            unsubscribe()
        self._unsubscribers.clear()
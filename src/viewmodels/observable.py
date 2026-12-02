"""A tiny observer pattern so views refresh when state changes."""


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
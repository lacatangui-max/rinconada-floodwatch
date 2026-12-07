from viewmodels.observable import LiveBindings, Observable


def test_subscribers_are_called():
    state = Observable()
    calls = []
    state.subscribe(lambda: calls.append("hit"))
    state.notify()
    assert calls == ["hit"]


def test_unsubscribe_stops_calls():
    state = Observable()
    calls = []
    unsubscribe = state.subscribe(lambda: calls.append("hit"))
    unsubscribe()
    state.notify()
    assert calls == []


def test_live_bindings_clear_drops_every_subscription():
    state = Observable()
    calls = []
    live = LiveBindings()
    live.bind(state, lambda: calls.append("hit"))
    state.notify()
    live.clear()
    state.notify()
    assert calls == ["hit"]


def test_live_bindings_survive_a_failing_callback(caplog):
    state = Observable()
    calls = []
    live = LiveBindings()

    def broken():
        raise RuntimeError("boom")

    live.bind(state, broken)
    live.bind(state, lambda: calls.append("ok"))
    state.notify()
    assert calls == ["ok"]
    assert "Live view update failed" in caplog.text
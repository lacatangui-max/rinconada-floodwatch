from viewmodels.observable import Observable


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
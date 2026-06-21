"""A Store és TokenState tesztjei."""

from __future__ import annotations

from wallet_alerts.storage import Store, TokenState


def test_prune_keeps_window_samples():
    s = TokenState()
    for t in range(0, 100, 10):
        s.add_sample(t, 1.0)
    s.prune(older_than_ts=50)
    assert all(sample[0] >= 50 for sample in s.samples)
    assert len(s.samples) == 5  # 50,60,70,80,90


def test_prune_keeps_at_least_one():
    s = TokenState()
    s.add_sample(10, 1.0)
    s.prune(older_than_ts=1000)  # minden régebbi, de egyet megtart
    assert len(s.samples) == 1


def test_store_roundtrip(tmp_path):
    path = tmp_path / "state.json"
    store = Store(str(path))
    state = store.get("ethereum:0xabc")
    state.symbol = "FOO"
    state.add_sample(123.0, 4.56)
    state.last_alert_ts = 999.0
    store.save()

    reloaded = Store(str(path))
    rs = reloaded.get("ethereum:0xabc")
    assert rs.symbol == "FOO"
    assert rs.samples == [[123.0, 4.56]]
    assert rs.last_alert_ts == 999.0


def test_store_missing_file_starts_empty(tmp_path):
    store = Store(str(tmp_path / "nope.json"))
    assert store.tokens == {}

"""Az áremelkedés-kiértékelő logika tesztjei."""

from __future__ import annotations

from wallet_alerts.alerts import evaluate
from wallet_alerts.storage import TokenState

MIN = 60.0
WINDOW = 60.0  # perc
THRESHOLD = 20.0  # %
COOLDOWN = 120.0  # perc


def _state(samples):
    s = TokenState()
    s.samples = [[float(t), float(p)] for t, p in samples]
    return s


def test_triggers_above_threshold():
    now = 1000 * MIN
    # 50 perccel ezelőtt 1.0, most 1.30 -> +30%
    state = _state([(now - 50 * MIN, 1.0), (now, 1.30)])
    d = evaluate(state, 1.30, now, WINDOW, THRESHOLD, COOLDOWN)
    assert d.triggered
    assert round(d.change_percent, 1) == 30.0


def test_no_trigger_below_threshold():
    now = 1000 * MIN
    state = _state([(now - 50 * MIN, 1.0), (now, 1.10)])  # +10%
    d = evaluate(state, 1.10, now, WINDOW, THRESHOLD, COOLDOWN)
    assert not d.triggered
    assert d.reason == "küszöb alatt"


def test_no_baseline_in_window():
    now = 1000 * MIN
    # az egyetlen korábbi minta az ablakon kívül van (90 perccel ezelőtt)
    state = _state([(now - 90 * MIN, 1.0), (now, 2.0)])
    d = evaluate(state, 2.0, now, WINDOW, THRESHOLD, COOLDOWN)
    assert not d.triggered


def test_single_sample_no_comparison():
    now = 1000 * MIN
    state = _state([(now, 1.0)])
    d = evaluate(state, 1.0, now, WINDOW, THRESHOLD, COOLDOWN)
    assert not d.triggered
    assert d.reason == "még nincs korábbi minta"


def test_cooldown_blocks_repeat_alert():
    now = 1000 * MIN
    state = _state([(now - 30 * MIN, 1.0), (now, 1.50)])  # +50%
    state.last_alert_ts = now - 30 * MIN  # 30 perce volt riasztás, cooldown=120p
    d = evaluate(state, 1.50, now, WINDOW, THRESHOLD, COOLDOWN)
    assert not d.triggered
    assert d.reason == "cooldown alatt"


def test_cooldown_expired_allows_alert():
    now = 1000 * MIN
    state = _state([(now - 30 * MIN, 1.0), (now, 1.50)])
    state.last_alert_ts = now - 200 * MIN  # cooldown lejárt
    d = evaluate(state, 1.50, now, WINDOW, THRESHOLD, COOLDOWN)
    assert d.triggered


def test_uses_earliest_in_window_as_baseline():
    now = 1000 * MIN
    # ablakon belül több minta; a legkorábbihoz (1.0) viszonyít, nem a 1.2-höz
    state = _state(
        [
            (now - 80 * MIN, 5.0),   # ablakon kívül, figyelmen kívül
            (now - 55 * MIN, 1.0),   # legkorábbi az ablakban -> baseline
            (now - 20 * MIN, 1.2),
            (now, 1.25),
        ]
    )
    d = evaluate(state, 1.25, now, WINDOW, THRESHOLD, COOLDOWN)
    assert d.triggered
    assert round(d.baseline_price, 2) == 1.0
    assert round(d.change_percent, 0) == 25.0


def test_zero_price_ignored():
    now = 1000 * MIN
    state = _state([(now - 30 * MIN, 1.0), (now, 0.0)])
    d = evaluate(state, 0.0, now, WINDOW, THRESHOLD, COOLDOWN)
    assert not d.triggered

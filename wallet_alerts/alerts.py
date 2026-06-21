"""Az áremelkedés kiértékelésének tiszta (mellékhatás nélküli) logikája."""

from __future__ import annotations

from dataclasses import dataclass

from .storage import TokenState


@dataclass(frozen=True)
class AlertDecision:
    triggered: bool
    change_percent: float = 0.0
    baseline_price: float = 0.0
    baseline_age_minutes: float = 0.0
    reason: str = ""


def _baseline_sample(
    samples: list[list[float]], now: float, window_seconds: float
) -> list[float] | None:
    """A legkorábbi minta az [now - window, now] ablakon belül.

    Ehhez viszonyítjuk a mostani árat: ez adja a "window perccel ezelőtti"
    állapotot. Ha nincs az ablakban régebbi minta, nincs mihez hasonlítani.
    """
    window_start = now - window_seconds
    in_window = [s for s in samples if window_start <= s[0] <= now]
    if len(in_window) < 1:
        return None
    return min(in_window, key=lambda s: s[0])


def evaluate(
    state: TokenState,
    current_price: float,
    now: float,
    window_minutes: float,
    threshold_percent: float,
    cooldown_minutes: float,
) -> AlertDecision:
    """Eldönti, hogy a mostani árhoz tartozik-e értesítés.

    Feltételezi, hogy a hívó már hozzáadta a (now, current_price) mintát a
    state-hez. A baseline a legkorábbi ablakon belüli minta.
    """
    if current_price <= 0:
        return AlertDecision(False, reason="nincs érvényes ár")

    window_seconds = window_minutes * 60
    baseline = _baseline_sample(state.samples, now, window_seconds)
    if baseline is None:
        return AlertDecision(False, reason="nincs baseline minta az ablakban")

    baseline_ts, baseline_price = baseline[0], baseline[1]
    if baseline_price <= 0:
        return AlertDecision(False, reason="érvénytelen baseline ár")

    # Ha a baseline maga a mostani (egyetlen) minta, még nincs összevetés.
    if baseline_ts >= now:
        return AlertDecision(False, reason="még nincs korábbi minta")

    change = (current_price - baseline_price) / baseline_price * 100.0
    age_minutes = (now - baseline_ts) / 60.0

    if change < threshold_percent:
        return AlertDecision(
            False,
            change_percent=change,
            baseline_price=baseline_price,
            baseline_age_minutes=age_minutes,
            reason="küszöb alatt",
        )

    if now - state.last_alert_ts < cooldown_minutes * 60:
        return AlertDecision(
            False,
            change_percent=change,
            baseline_price=baseline_price,
            baseline_age_minutes=age_minutes,
            reason="cooldown alatt",
        )

    return AlertDecision(
        True,
        change_percent=change,
        baseline_price=baseline_price,
        baseline_age_minutes=age_minutes,
        reason="küszöb átlépve",
    )

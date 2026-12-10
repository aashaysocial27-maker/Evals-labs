"""Step 9 · Monitor: user feedback loops (31), data drift (32), model drift (33).

    from evallab import monitor
    monitor.feedback_correction()      # thumbs-down over-represent unhappy users: weight by who gives feedback
    monitor.psi(monitor.NORMAL, monitor.DEC_3)   # 0.39: what customers ask about has shifted (disputes 3 % → 21 %)
    monitor.canary_weeks()             # weekly canary: Shewhart alarm on a sudden drop, CUSUM on a slow slide

Series and logs are simulated (seeded), shaped like the decks' numbers.
"""
from __future__ import annotations

import math
import random

# ------------------------------------------------------------------ 31 · User feedback loops
def feedback_volume(replies: int = 1_000_000, explicit: float = 0.03, negative: float = 0.024,
                    rephrase: float = 0.011) -> list[dict]:
    fb = replies * explicit
    return [{"signal": "explicit feedback (thumbs, comments)", "share of replies": f"{explicit:.0%}", "a day": round(fb)},
            {"signal": "thumbs-down", "share of replies": f"{explicit * negative:.2%}", "a day": round(fb * negative)},
            {"signal": "rephrased within 60 s (implicit)", "share of replies": f"{rephrase:.1%}", "a day": round(replies * rephrase)}]


def feedback_correction(neg_share_of_feedback: float = 0.024, p_fb_unhappy: float = 0.06,
                        p_fb_happy: float = 0.025) -> dict:
    """Unhappy customers give feedback more often (6 % vs 2.5 %). Weight each vote by 1 / P(giving feedback) to
    estimate the true unhappy share: inverse probability weighting."""
    w_neg = neg_share_of_feedback / p_fb_unhappy
    w_pos = (1 - neg_share_of_feedback) / p_fb_happy
    true = w_neg / (w_neg + w_pos)
    return {"thumbs-down among feedback": f"{neg_share_of_feedback:.1%}", "P(feedback | unhappy)": p_fb_unhappy,
            "P(feedback | happy)": p_fb_happy, "unhappy share, weighted": f"{true:.2%}"}


def rephrase_signal(tp: int = 620, fp: int = 380, fn: int = 672) -> dict:
    """Is 'rephrased within 60 s' a failure signal? Checked against judged failures: precision and recall."""
    return {"rephrase and a real failure": tp, "rephrase, no failure": fp, "failure, no rephrase": fn,
            "precision": round(tp / (tp + fp), 2), "recall": round(tp / (tp + fn), 2),
            "use": "a cheap pointer to which traces to judge, not a score"}


def triage(thumbs_down_a_week: int = 5_040, budget: int = 500, seed: int = 29) -> dict:
    """Each week: sample thumbs-downs for people to read; confirmed failures become new golden cases (Lab 1)."""
    rng = random.Random(seed)
    sample = budget
    confirmed = sum(rng.random() < 0.46 for _ in range(sample))
    new_cases = sum(rng.random() < 0.15 for _ in range(confirmed))
    return {"thumbs-down a week": thumbs_down_a_week, "read by people": sample, "confirmed failures": confirmed,
            "new golden cases": new_cases, "loop": "feedback → triage → error analysis (1) → golden set (3) → CI (19)"}


# ------------------------------------------------------------------ 32 · Data drift
NORMAL = {"disputes": 0.03, "card questions": 0.22, "payments": 0.20, "balance and small talk": 0.45, "loans": 0.10}
DEC_3 = {"disputes": 0.21, **{k: round(v * 0.79 / 0.97, 4) for k, v in NORMAL.items() if k != "disputes"}}


def psi(expected: dict, actual: dict) -> dict:
    """Population stability index: Σ (a − e) · ln(a / e). Under 0.1 stable, 0.1–0.25 watch, above 0.25 major."""
    rows, total = [], 0.0
    for k in expected:
        e, a = expected[k], actual[k]
        term = (a - e) * math.log(a / e)
        total += term
        rows.append({"intent": k, "expected": f"{e:.1%}", "today": f"{a:.1%}", "PSI term": round(term, 3)})
    band = "stable" if total < 0.1 else "watch" if total < 0.25 else "major shift"
    return {"rows": rows, "PSI": round(total, 2), "band": band}


def kl_js(p: dict, q: dict) -> dict:
    """KL is one-directional and blows up on zeros; Jensen–Shannon is symmetric and bounded (0 to ln 2)."""
    kl = sum(p[k] * math.log(p[k] / q[k]) for k in p)
    m = {k: (p[k] + q[k]) / 2 for k in p}
    js = 0.5 * sum(p[k] * math.log(p[k] / m[k]) for k in p) + 0.5 * sum(q[k] * math.log(q[k] / m[k]) for k in p)
    return {"KL(today ‖ normal)": round(kl, 3), "JS": round(js, 3)}


def golden_mismatch(golden_share: dict | None = None, live: dict = DEC_3) -> list[dict]:
    """Does the test set still look like today's traffic? (Lab 1's golden set: disputes are 15 %.)"""
    golden_share = golden_share or {"disputes": 0.15, "card questions": 0.21, "payments": 0.21,
                                    "balance and small talk": 0.29, "loans": 0.14}
    return [{"intent": k, "golden set": f"{golden_share[k]:.0%}", "live today": f"{live[k]:.0%}",
             "gap (points)": round((live[k] - golden_share[k]) * 100)} for k in live]


# ------------------------------------------------------------------ 33 · Model drift
def canary_series(weeks: int = 52, mean: float = 97.6, sd: float = 1.0, slide_from: int | None = None,
                  slide: float = 1.0, drop_week: int | None = 48, drop_to: float = 93.0, seed: int = 1) -> list[float]:
    """Weekly canary scores (50 fixed cases × 2 runs, same prompt, same data). A sudden drop, or a slow slide."""
    rng = random.Random(seed)
    out = []
    for w in range(1, weeks + 1):
        x = rng.gauss(mean, sd)
        if slide_from and w >= slide_from:
            x -= slide
        if drop_week and w == drop_week:
            x = drop_to
        out.append(round(x, 1))
    return out


def shewhart(series: list[float], mean: float = 97.6, sd: float = 1.0) -> dict:
    """Alarm when a week falls below mean − 3 sd: catches sudden drops, misses slow slides."""
    limit = mean - 3 * sd
    hits = [i + 1 for i, x in enumerate(series) if x < limit]
    return {"limit": round(limit, 1), "alarm weeks": hits}


def cusum(series: list[float], mean: float = 97.6, sd: float = 1.0, k: float = 0.5, h: float = 4.0) -> dict:
    """Lower CUSUM: add up how far each week falls below (mean − k·sd); alarm when the sum passes h·sd. Catches a
    slow slide of 1 point that no single week reveals."""
    s, path, alarm = 0.0, [], None
    for i, x in enumerate(series):
        s = max(0.0, s + (mean - k * sd) - x)
        path.append(round(s, 2))
        if alarm is None and s > h * sd:
            alarm = i + 1
    return {"alarm week": alarm, "path": path}


def canary_weeks() -> dict:
    """Two stories: week 48, the provider changes the model under the same name (sudden drop to 93); and a slow
    slide of 1 point from week 30 (96.6)."""
    sudden = canary_series()
    slow = canary_series(drop_week=None, slide_from=30, seed=43)
    return {"sudden drop": {"series": sudden, **shewhart(sudden), "cusum alarm week": cusum(sudden)["alarm week"]},
            "slow slide from week 30": {"series": slow, **shewhart(slow), "cusum alarm week": cusum(slow)["alarm week"]}}


def drift_table() -> list[dict]:
    r = canary_weeks()
    return [{"story": k, "Shewhart (3 sd) alarms": ", ".join(map(str, v["alarm weeks"])) or "none",
             "CUSUM alarm": v["cusum alarm week"] or "none"} for k, v in r.items()]

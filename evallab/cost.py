"""Step 7 · Cost & speed: cost per request (25), P95 latency (26).

    from evallab import cost
    cost.reply_cost()                   # Asha's reply: 1.26 + 0.50 + 1.20 + 1.00 ≈ 4¢ (8.5¢ with no cache)
    cost.cache_curve()                  # what the 16,800 shared tokens cost at each cache hit rate
    cost.per_resolved()                 # 3.2 replies × 4¢ ÷ 0.78 resolved ≈ 16¢ per resolved dispute
    cost.fan_out(6)                     # 0.95 ** 6 = 0.74: six steps each under their P95
    cost.queue_wait(0.8)                # M/M/1: wait = S · ρ / (1 − ρ)

Prices are illustrative: $3 per million new input tokens, $0.30 cached, $15 output.
"""
from __future__ import annotations

import math
import random

IN, CACHED, OUT = 3.0, 0.30, 15.0     # $ per million tokens (illustrative)


def reply_cost(new_input: int = 4_200, cached: int = 16_800, output: int = 800, tools_cents: float = 1.0,
               cache: bool = True) -> dict:
    """Cost of one reply in cents, line by line. With no cache, the cached tokens are billed as new input."""
    if not cache:
        new_input, cached = new_input + cached, 0
    rows = [{"item": f"{new_input:,} new input × ${IN}/M", "cents": round(new_input * IN / 1e4, 2)},
            {"item": f"{cached:,} cached input × ${CACHED}/M", "cents": round(cached * CACHED / 1e4, 2)},
            {"item": f"{output:,} output × ${OUT}/M", "cents": round(output * OUT / 1e4, 2)},
            {"item": "tools and search", "cents": tools_cents}]
    return {"rows": rows, "total cents": round(sum(r["cents"] for r in rows), 2)}


def cached_part(h: float, tokens: int = 16_800) -> float:
    """Cents for the shared prefix at cache hit rate h: tokens × (0.30·h + 3·(1 − h)) / M."""
    return round(tokens * (CACHED * h + IN * (1 - h)) / 1e4, 2)


def cache_curve(hs=(0.0, 0.5, 0.8, 0.9, 1.0)) -> list[dict]:
    base = reply_cost()["total cents"] - cached_part(1.0)
    return [{"cache hit rate": h, "shared prefix (¢)": cached_part(h), "reply (¢)": round(base + cached_part(h), 2)}
            for h in hs]


def per_resolved(replies: float = 3.2, cents_per_reply: float = 4.0, resolved: float = 0.78,
                 human_cents: float = 80.0) -> dict:
    """The number the business cares about: cost per resolved conversation, next to a person doing it."""
    c = replies * cents_per_reply / resolved
    return {"replies per dispute": replies, "¢ per reply": cents_per_reply, "share resolved": resolved,
            "¢ per resolved dispute": round(c, 1), "human agent (¢)": human_cents,
            "assistant vs human": f"{c / human_cents:.0%}"}


MIX = {  # intent: (share of replies on a normal day, ¢ per reply)
    "balance and small talk": (0.45, 0.2), "card questions": (0.22, 2.5), "payments": (0.20, 2.5),
    "disputes": (0.03, 4.0), "loans (long documents)": (0.10, 6.4)}


def daily_bill(replies: int = 1_000_000, dispute_share: float | None = None) -> dict:
    """Forecast spend from the traffic mix: the 3 December surge (disputes 3 % → 21 %) raises the bill with no code
    change, so it shows up as an expected rise, not an anomaly."""
    mix = dict(MIX)
    if dispute_share is not None:
        scale = (1 - dispute_share) / (1 - mix["disputes"][0])
        mix = {k: ((dispute_share if k == "disputes" else s * scale), c) for k, (s, c) in mix.items()}
    cents = sum(s * c for s, c in mix.values())
    return {"disputes share": f"{mix['disputes'][0]:.0%}", "blended ¢ per reply": round(cents, 2),
            "$ a day": round(replies * cents / 100)}


# ------------------------------------------------------------------ 26 · P95 latency
def fan_out(steps: int, each: float = 0.95) -> float:
    """Chance every one of `steps` sequential calls is under its own P95."""
    return round(each ** steps, 2)


def queue_wait(rho: float, service_s: float = 1.0) -> float:
    """M/M/1 queue: average wait before service = S · ρ / (1 − ρ). Rises sharply near full."""
    return round(service_s * rho / (1 - rho), 1) if rho < 1 else math.inf


def queue_table(rhos=(0.5, 0.7, 0.78, 0.8, 0.9, 0.95)) -> list[dict]:
    return [{"utilisation ρ": r, "wait (× service time)": queue_wait(r)} for r in rhos]


def percentile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    return s[min(len(s) - 1, int(q * len(s)))]


def latency_sample(n: int = 20_000, hedge_after: float | None = None, seed: int = 17) -> dict:
    """Simulated reply times: model (median 6 s), tools, other; 1 % of tool calls hit a slow tail. Hedging sends a
    second, identical tool request after `hedge_after` seconds and takes whichever answers first."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        model = rng.lognormvariate(math.log(6.0), 0.25)
        tools = 0.0
        for _ in range(4):
            t = rng.lognormvariate(math.log(0.45), 0.3) + (rng.random() < 0.01) * rng.uniform(4, 10)
            if hedge_after is not None and t > hedge_after:
                t2 = rng.lognormvariate(math.log(0.45), 0.3) + (rng.random() < 0.01) * rng.uniform(4, 10)
                t = min(t, hedge_after + t2)
            tools += t
        out.append(model + tools + rng.uniform(0.5, 1.1))
    return {"mean (s)": round(sum(out) / n, 1), "P50 (s)": round(percentile(out, 0.5), 1),
            "P95 (s)": round(percentile(out, 0.95), 1), "P99 (s)": round(percentile(out, 0.99), 1)}


def hedging_table() -> list[dict]:
    return [{"tool calls": "no hedging", **latency_sample()},
            {"tool calls": "hedge after 2 s", **latency_sample(hedge_after=2.0)}]


def asha_latency() -> list[dict]:
    from . import trace
    return trace.breakdown()

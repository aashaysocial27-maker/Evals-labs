"""Step 8 · Experiment: A/B testing prompts (27), A/B testing models (28), interleaving (29), multi-armed bandits (30).

    from evallab import experiment as ex
    ex.n_per_arm(0.74, 0.78)              # ≈ 1,780 conversations per arm (1,340 with CUPED)
    ex.srm(41_870, 42_130)                # sample ratio mismatch check: p 0.37, fine
    ex.peeking()                          # look 10 times and "win" ≈ 19 % of A/A tests
    ex.non_inferiority(-1.0, 0.8, -2.0)   # the cheaper model is no worse than 2 points
    ex.thompson()                         # traffic moves to the best wording while the test runs

Simulations are seeded; no real users are involved.
"""
from __future__ import annotations

import hashlib
import math
import random

import numpy as np


def _phi(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


# ------------------------------------------------------------------ 27 · A/B testing prompts
def assign(user: str, experiment: str = "refund-wording-v13", split: float = 0.5) -> dict:
    """Hash (experiment, user) to a number in [0, 1): the same user always lands in the same arm."""
    u = int(hashlib.sha256(f"{experiment}:{user}".encode()).hexdigest()[:8], 16) / 16 ** 8
    return {"user": user, "hash → [0, 1)": round(u, 2), "arm": "A" if u < split else "B"}


def n_per_arm(p1: float, p2: float, rho: float = 0.0) -> int:
    """Conversations per arm for α 0.05 (two-sided) and power 0.8: 7.84 × (p1q1 + p2q2) / δ², × (1 − ρ²) with CUPED."""
    n = 7.84 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2
    return round(n * (1 - rho ** 2), -1) if rho else round(n, -1)


def srm(a: int, b: int, expected_share: float = 0.5) -> dict:
    """Sample ratio mismatch: did the 50/50 split really come out 50/50? A χ² test with 1 degree of freedom."""
    n = a + b
    ea, eb = n * expected_share, n * (1 - expected_share)
    x = (a - ea) ** 2 / ea + (b - eb) ** 2 / eb
    p = math.erfc(math.sqrt(x / 2))
    return {"arm A": a, "arm B": b, "χ²": round(x, 2), "p": round(p, 2),
            "verdict": "split is fine" if p > 0.001 else "broken assignment: don't trust the result"}


def ab_result(conv_a: int, res_a: int, conv_b: int, res_b: int) -> dict:
    pa, pb = res_a / conv_a, res_b / conv_b
    se = math.sqrt(pa * (1 - pa) / conv_a + pb * (1 - pb) / conv_b)
    z = (pb - pa) / se
    return {"A resolved": f"{pa:.1%}", "B resolved": f"{pb:.1%}", "difference": f"{(pb - pa) * 100:+.1f} points",
            "95 % interval": f"{(pb - pa - 1.96 * se) * 100:+.1f} to {(pb - pa + 1.96 * se) * 100:+.1f}",
            "p": round(math.erfc(abs(z) / math.sqrt(2)), 4)}


def peeking(looks: int = 10, n_per_look: int = 200, tests: int = 2_000, p: float = 0.74, seed: int = 11) -> dict:
    """A/A tests (no real difference). Stop the first time p < 0.05: how often do you 'find' a winner?"""
    rng = np.random.default_rng(seed)
    a = rng.random((tests, looks * n_per_look)) < p
    b = rng.random((tests, looks * n_per_look)) < p
    hit_any, hit_end = 0, 0
    for t in range(tests):
        ca, cb = np.cumsum(a[t]), np.cumsum(b[t])
        sig = []
        for k in range(1, looks + 1):
            n = k * n_per_look
            pa, pb = ca[n - 1] / n, cb[n - 1] / n
            pool = (pa + pb) / 2
            se = math.sqrt(2 * pool * (1 - pool) / n) or 1e-9
            sig.append(abs(pb - pa) / se > 1.96)
        hit_any += any(sig)
        hit_end += sig[-1]
    return {"A/A tests": tests, "looks": looks, "false winners, one look at the end": f"{hit_end / tests:.0%}",
            f"false winners, stop at the first of {looks} looks": f"{hit_any / tests:.0%}"}


# ------------------------------------------------------------------ 28 · A/B testing models
CANDIDATES = [  # clarifying step: quality (judged), cost ¢ per call, latency s
    {"model": "large", "quality": 92, "cents": 0.5, "seconds": 1.1},
    {"model": "medium", "quality": 92, "cents": 0.25, "seconds": 0.7},
    {"model": "small", "quality": 91, "cents": 0.1, "seconds": 0.4},
    {"model": "other-a", "quality": 87, "cents": 0.3, "seconds": 0.6},
    {"model": "other-b", "quality": 85, "cents": 0.15, "seconds": 0.5},
]


def pareto(candidates=CANDIDATES) -> list[dict]:
    """A model is a candidate only if no other is at least as good on quality, cost and speed, and better on one."""
    def dominated(m):
        return any(o is not m and o["quality"] >= m["quality"] and o["cents"] <= m["cents"] and o["seconds"] <= m["seconds"]
                   and (o["quality"] > m["quality"] or o["cents"] < m["cents"] or o["seconds"] < m["seconds"])
                   for o in candidates)
    return [{**m, "on the frontier": not dominated(m)} for m in candidates]


def non_inferiority(diff: float, half_width: float, margin: float) -> dict:
    """Not 'is it better?' but 'is it no worse than the margin?': the interval's lower end must clear the margin."""
    low = diff - half_width
    return {"difference (points)": diff, "95 % interval": f"{low:+.1f} to {diff + half_width:+.1f}",
            "margin": margin, "verdict": "no worse than the margin: switch" if low > margin else "can't rule out a drop"}


def model_switch(calls_a_day: int = 100_000, old_cents: float = 0.5, new_cents: float = 0.1,
                 shadow_share: float = 1.0) -> dict:
    save = calls_a_day * (old_cents - new_cents) / 100
    return {"saved $ a day": round(save), "saved $ a month": round(save * 30, -2),
            "shadow lane $ a day": round(calls_a_day * shadow_share * new_cents / 100)}


# ------------------------------------------------------------------ 29 · Interleaving
RANKER_A = ["FAQ: autopay", "Refund FAQ", "POL-12 §3", "Biller notice"]
RANKER_B = ["POL-12 §3", "Refund FAQ", "Dispute form", "FAQ: autopay"]


def team_draft(a: list[str], b: list[str], rng: random.Random | None = None, k: int = 4) -> list[tuple[str, str]]:
    """Team-draft interleaving: a coin decides who picks first; the rankers take turns adding their best result not
    yet shown. Each shown result remembers which team added it."""
    rng = rng or random.Random(0)
    shown, team, ia, ib = [], {}, 0, 0
    while len(shown) < k and (ia < len(a) or ib < len(b)):
        order = ["A", "B"] if rng.random() < 0.5 else ["B", "A"]
        for t in order:
            lst, i = (a, ia) if t == "A" else (b, ib)
            while i < len(lst) and lst[i] in team:
                i += 1
            if i < len(lst) and len(shown) < k:
                shown.append(lst[i])
                team[lst[i]] = t
                i += 1
            if t == "A":
                ia = i
            else:
                ib = i
    return [(d, team[d]) for d in shown]


def interleave_test(queries: int = 4_000, prefer_b: float = 0.54, decisive: float = 0.4, seed: int = 30) -> dict:
    """Simulated searches: on 40 % of queries the user clicks results from one team only (a decisive query). B's
    results get picked 54 % of the time on those."""
    rng = random.Random(seed)
    b_wins = a_wins = 0
    for _ in range(queries):
        if rng.random() < decisive:
            if rng.random() < prefer_b:
                b_wins += 1
            else:
                a_wins += 1
    n = a_wins + b_wins
    share = b_wins / n
    z = (b_wins - n / 2) / math.sqrt(n / 4)
    return {"queries": queries, "decisive": n, "B wins": b_wins, "B share": f"{share:.1%}",
            "margin (95 %)": f"± {1.96 * math.sqrt(share * (1 - share) / n) * 100:.1f} points", "z": round(z, 1)}


def interleave_vs_ab(ctr: float = 0.30, lift: float = 0.013, interleave_queries: int = 4_000) -> dict:
    """Same certainty: an A/B test on click-through needs about ten times the searches."""
    n = 7.84 * 2 * ctr * (1 - ctr) / lift ** 2
    return {"interleaving searches": interleave_queries, "A/B searches (both arms)": round(2 * n, -3)}


# ------------------------------------------------------------------ 30 · Multi-armed bandits
WORDINGS = {"A": 0.70, "B": 0.71, "C": 0.78}     # true share of messages with no follow-up needed (unknown in life)


def thompson(days: int = 3, per_day: int = 3_600, batches: int = 24, seed: int = 31) -> dict:
    """Day 1: an even split. Then each hour, serve each wording in proportion to its chance of being best under the
    Beta beliefs (Thompson sampling, batched), keeping a small exploration share for every wording (10 % on day 2,
    6 % on day 3): rewards can drift and guardrails need data. Compare with a fixed 1/3 split for the same days."""
    rng = np.random.default_rng(seed)
    wins = {k: 0 for k in WORDINGS}
    served = {k: 0 for k in WORDINGS}
    log, daily = [], []
    for day in range(1, days + 1):
        day_served = {k: 0 for k in WORDINGS}
        for _ in range(batches):
            n = per_day // batches
            if day == 1:
                share = {k: 1 / 3 for k in WORDINGS}
            else:
                draws = np.array([rng.beta(1 + wins[k], 1 + served[k] - wins[k], 4_000) for k in WORDINGS])
                best = np.bincount(draws.argmax(axis=0), minlength=3) / 4_000
                floor = 0.10 * 0.6 ** (day - 2)
                share = dict(zip(WORDINGS, floor + (1 - 3 * floor) * best))
            for k, s in share.items():
                m = int(round(n * s))
                r = int((rng.random(m) < WORDINGS[k]).sum())
                wins[k] += r
                served[k] += m
                day_served[k] += m
                log.append((k, s, r, m))
        tot = sum(day_served.values())
        daily.append({"day": day, **{f"{k} share": f"{v / tot:.0%}" for k, v in day_served.items()}})
    total = sum(served.values())
    weak = total - served["C"]
    beliefs = [{"wording": k, "served": served[k], "no follow-up": wins[k],
                "belief": f"Beta({1 + wins[k]}, {1 + served[k] - wins[k]})", "rate": f"{wins[k] / served[k]:.1%}"}
               for k in WORDINGS]
    return {"daily": daily, "beliefs": beliefs, "weak-wording messages": weak,
            "weak-wording messages, fixed 1/3 split": round(total * 2 / 3),
            "spared": round(total * 2 / 3) - weak}


def p_best_day1(seed: int = 1) -> list[dict]:
    """After day 1 (1,200 messages each): chance each wording is the best, from 20,000 draws of the beliefs."""
    rng = np.random.default_rng(seed)
    obs = {"A": 840, "B": 852, "C": 936}
    draws = np.array([rng.beta(1 + w, 1 + 1_200 - w, 20_000) for w in obs.values()])
    best = np.bincount(draws.argmax(axis=0), minlength=3) / 20_000
    return [{"wording": k, "no follow-up": f"{w}/1,200", "belief": f"Beta({w + 1}, {1_201 - w})",
             "P(best)": round(float(b), 3)} for (k, w), b in zip(obs.items(), best)]


def ips(new_policy: dict | None = None, n: int = 30_000, seed: int = 32) -> dict:
    """Inverse propensity scoring: estimate how a new policy would have done, using logs from the old one.
    V = mean(reward × π_new(a) / p_logged(a))."""
    new_policy = new_policy or {"A": 0.0, "B": 0.0, "C": 1.0}
    rng = random.Random(seed)
    logged = {"A": 1 / 3, "B": 1 / 3, "C": 1 / 3}
    total = 0.0
    for _ in range(n):
        a = rng.choices(list(logged), weights=list(logged.values()))[0]
        r = rng.random() < WORDINGS[a]
        total += r * new_policy[a] / logged[a]
    true = sum(new_policy[k] * WORDINGS[k] for k in WORDINGS)
    return {"logged policy": "1/3 each", "new policy": "always C", "IPS estimate": round(total / n, 3), "true value": true}

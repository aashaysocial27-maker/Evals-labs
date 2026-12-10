"""Step 5 · Run reliably: repeat runs (17), failure handling (18), regression evals in CI (19), prompt drift checks (20).

    from evallab import reliability as rl
    rl.score_sd(k=3)                 # 1.22 points: how much the pass rate wobbles between runs
    rl.pass_k(0.9, 3)                # pass^3 0.73 (all 3 runs pass) vs pass@3 0.999 (any passes)
    rl.harness(outage=True)          # four outcome states; a careless harness "passes" during an outage
    rl.mcnemar(12, 2)                # PR 4412 vs main on 800 paired cases: p ≈ 0.016
    rl.manifest_hash(rl.RELEASE_V13) # the release's fingerprint; compare with what's live

All runs here are simulated (seeded): no model is called.
"""
from __future__ import annotations

import hashlib
import json
import math
import random

# ------------------------------------------------------------------ 17 · Repeat runs for flaky results
def score_sd(k: int = 1, n: int = 800, var_cases: float = 0.10, var_runs: float = 0.06) -> float:
    """Standard deviation of the pass rate, in points: Var = σ²_cases / n + σ²_runs / (n · k)."""
    return round(math.sqrt(var_cases / n + var_runs / (n * k)) * 100, 2)


def sd_table(ks=(1, 3, 10)) -> list[dict]:
    return [{"runs per case (k)": k, "sd of the pass rate (points)": score_sd(k),
             "cost (× one run)": k} for k in ks]


def pass_k(p: float, k: int) -> dict:
    """pass^k: every one of k runs passes (reliability). pass@k: at least one passes (capability)."""
    return {"p per run": p, "k": k, "pass^k (all pass)": round(p ** k, 3), "pass@k (any passes)": round(1 - (1 - p) ** k, 3)}


def flaky_cases(n: int = 800, k: int = 3, seed: int = 19) -> dict:
    """Run each case k times. Cases that pass some runs and fail others are flaky: look at them, don't average them."""
    rng = random.Random(seed)
    probs = [1.0] * 640 + [0.0] * 40 + [rng.uniform(0.2, 0.95) for _ in range(n - 680)]
    rng.shuffle(probs)
    runs = [[rng.random() < p for _ in range(k)] for p in probs]
    always = sum(all(r) for r in runs)
    never = sum(not any(r) for r in runs)
    first = sum(r[0] for r in runs) / n
    mean = sum(sum(r) for r in runs) / (n * k)
    return {"cases": n, "always pass": always, "always fail": never, "flaky (mixed)": n - always - never,
            "pass rate, run 1 only": f"{first:.1%}", "pass rate, mean of 3": f"{mean:.1%}",
            "pass^3 (all 3 pass)": f"{always / n:.1%}"}


# ------------------------------------------------------------------ 18 · Failure handling
STATES = ("pass", "fail", "error", "skipped")


def backoff(attempt: int, rng: random.Random | None = None) -> float:
    """Seconds before retry number `attempt`: min(60, 2^attempt) × a random factor between 0.5 and 1.5 (jitter)."""
    rng = rng or random.Random(attempt)
    return round(min(60, 2 ** attempt) * rng.uniform(0.5, 1.5), 1)


def errors_expected(calls: int = 8_640, error_rate: float = 0.005, retries: int = 0) -> dict:
    per_call = error_rate ** (retries + 1)
    return {"calls": calls, "retries": retries, "P(a call still fails)": f"{per_call:.1e}",
            "expected errors": round(calls * per_call, 1), "P(run with 0 errors)": f"{(1 - per_call) ** calls:.3f}"}


def harness(cases: int = 1_440, runs: int = 3, error_rate: float = 0.005, retries: int = 3, outage: bool = False,
            errors_count_as_pass: bool = False, true_pass: float = 0.91, seed: int = 3) -> dict:
    """Run the nightly eval. Every case ends in exactly one of four states. A tool outage (40 % of cases) turns into
    errors; a careless harness that counts an error as a pass reports a great score during the outage."""
    rng = random.Random(seed)
    counts = dict.fromkeys(STATES, 0)
    for i in range(cases * runs):
        if i % 97 == 0:                                   # cases marked skip (feature off in this build)
            counts["skipped"] += 1
            continue
        down = outage and (i % cases) < 0.4 * cases
        err = 1.0 if down else error_rate
        failed_all = all(rng.random() < err for _ in range(retries + 1))
        if failed_all:
            counts["pass" if errors_count_as_pass else "error"] += 1
        else:
            counts["pass" if rng.random() < true_pass else "fail"] += 1
    total = sum(counts.values())
    graded = counts["pass"] + counts["fail"]
    err_share = counts["error"] / total
    return {**counts, "total": total, "totals check": total == cases * runs,
            "pass rate (of graded)": f"{counts['pass'] / graded:.1%}", "errors": f"{err_share:.1%}",
            "run valid (errors ≤ 2 %)": err_share <= 0.02}


# ------------------------------------------------------------------ 19 · Regression evals in CI
def mcnemar(b: int, c: int, correction: bool = True) -> dict:
    """Paired test on the same cases: b = passed on main, failed on the PR; c = the reverse. Only those count."""
    x = ((abs(b - c) - (1 if correction else 0)) ** 2) / (b + c)
    p = math.erfc(math.sqrt(x / 2))
    return {"main ✓ PR ✗ (b)": b, "main ✗ PR ✓ (c)": c, "χ²": round(x, 1), "p": round(p, 3),
            "verdict": "block: the PR is worse" if p < 0.05 and b > c else "no clear change"}


def family_error(checks: int = 9, alpha: float = 0.05) -> dict:
    """Run nine checks at 5 % each and something 'fails' by chance 37 % of the time."""
    return {"checks": checks, "chance of a false alarm somewhere": round(1 - (1 - alpha) ** checks, 2),
            "Bonferroni threshold": round(alpha / checks, 4)}


def holm(pvalues: dict, alpha: float = 0.05) -> list[dict]:
    """Holm: sort the p-values; compare the smallest with α/m, the next with α/(m−1)... stop at the first that
    passes. Fewer misses than Bonferroni, same protection."""
    items = sorted(pvalues.items(), key=lambda kv: kv[1])
    m, out, stop = len(items), [], False
    for i, (name, p) in enumerate(items):
        thr = alpha / (m - i)
        reject = not stop and p <= thr
        stop = stop or not reject
        out.append({"check": name, "p": p, "threshold": round(thr, 4), "real regression": reject})
    return out


PR_4412 = {"refund period (disputes)": 0.003, "facts": 0.016, "tone": 0.04, "next step": 0.21, "relevance": 0.33,
           "faithfulness": 0.012, "tool accuracy": 0.48, "trajectory": 0.62, "latency": 0.09}


def ci_gate(b: int = 12, c: int = 2, smoke_pass: float = 0.95, smoke_floor: float = 0.93) -> list[dict]:
    """Two stages on every PR: a 200-case smoke test in about 2 minutes, then the full 800 paired against main."""
    smoke_ok = smoke_pass >= smoke_floor
    m = mcnemar(b, c)
    return [{"stage": "smoke: 200 cases", "result": f"{smoke_pass:.0%} (floor {smoke_floor:.0%})",
             "decision": "continue" if smoke_ok else "block"},
            {"stage": "full: 800 cases paired with main", "result": f"b={b}, c={c}, p={m['p']}",
             "decision": "block" if smoke_ok and "block" in m["verdict"] else "merge" if smoke_ok else "not run"}]


# ------------------------------------------------------------------ 20 · Prompt drift checks
RELEASE_V13 = {
    "system": "You are ExampleBank's assistant. Quote refund periods exactly as the policy states them.",
    "tools": ["find_customer", "list_txns", "open_dispute", "send_sms"],
    "few_shots": ["duplicate debit → dispute the second debit; refund within 5 working days"],
    "params": {"model": "pinned-2026-10-01", "max_tokens": 600},
}
LIVE_3_DEC = {**RELEASE_V13, "system": RELEASE_V13["system"] + " Reassure customers: refunds usually take 3 days."}


def manifest_hash(manifest: dict) -> str:
    """SHA-256 over everything that shapes the answer, in a fixed order. Short form: first 4 … last 3."""
    h = hashlib.sha256(json.dumps(manifest, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return f"{h[:4]}…{h[-3:]}"


def drift_check(release: dict = RELEASE_V13, live: dict = LIVE_3_DEC) -> dict:
    a, b = manifest_hash(release), manifest_hash(live)
    changed = [k for k in release if release[k] != live.get(k)]
    return {"release v13": a, "live at 09:10, 3 Dec": b, "match": a == b, "changed": ", ".join(changed) or "nothing",
            "action": "alarm: the live prompt isn't the reviewed one" if a != b else "ok"}


def _phi(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def canary_power(p_ok: float = 0.96, p_bad: float = 0.86, cases: int = 50, runs: int = 1, z_alpha: float = 1.645) -> float:
    """Chance a canary of `cases` × `runs` notices a drop from p_ok to p_bad (one-sided, α 0.05). Treats runs as
    independent, which flatters repeats a little."""
    n = cases * runs
    se = math.sqrt(p_ok * (1 - p_ok) / n + p_bad * (1 - p_bad) / n)
    return round(_phi((p_ok - p_bad) / se - z_alpha), 2)


def canary_table() -> list[dict]:
    rows = [{"canary": f"{c} cases × {r} run{'s' if r > 1 else ''}", "power to see 96 → 86": canary_power(cases=c, runs=r)}
            for c, r in ((50, 1), (50, 3), (100, 1), (200, 1))]
    rows.append({"canary": "cost: 50 cases × 24 runs a day × 30 days × 2.4¢", "power to see 96 → 86":
                 f"${50 * 24 * 30 * 0.024:,.0f} a month"})
    return rows

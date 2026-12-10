"""Capstone · design ExampleBank's evaluation platform: a time and cost budget for one release of prompt v13, the
monthly plan for 1 M replies a day, the decision register (one decision per concept) and the incident playbook.
Switch a lever off and see what it saves and what it stops catching; save your design.

    from evallab import capstone
    d = capstone.Design()            # the deck's design
    capstone.release(d)              # PR to 100 % of traffic: ≈ 8.5 days, ≈ $520
    capstone.monthly(d)              # ≈ $16,300 a month all-in
    capstone.blind_spots(d)          # what you stop catching with each lever off
    capstone.save(d)                 # eval_design.json
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from . import concepts, reliability, score


@dataclass
class Design:
    paired_gate: bool = True         # Evals 19: McNemar on 800 paired cases in CI
    repeat_runs: int = 3             # Evals 17: k nightly
    ab_test: bool = True             # Evals 27: 7 days, 50/50
    calibration: bool = True         # Evals 8: Rogan–Gladen, fresh labels
    judge_cache: bool = True         # Evals 6: cache by (judge, version, rubric, input)
    tail_sampling: bool = True       # Evals 21: keep ≈ 10 % of traces
    live_judged_share: float = 0.02  # Evals 12: share of replies judged live
    replies_per_day: int = 1_000_000


def release(d: Design | None = None) -> list[dict]:
    """One prompt release, from pull request to 100 % of traffic: elapsed time and eval cost, stage by stage."""
    d = d or Design()
    rows = [("Smoke 200 + full 800" + (", paired gate" if d.paired_gate else ", plain pass rate"), 9 / 1440, 21, "6, 19, 3"),
            (f"Nightly 1,440 × {d.repeat_runs} + 360 simulated conversations", 40 / 1440 * d.repeat_runs / 3,
             117 * (0.3 + 0.7 * d.repeat_runs / 3), "1, 5, 7, 19"),
            ("Memory canaries + tool suite", 30 / 1440, 35, "8, 24"),
            ("Judge bake-off vs v12 / v13b (pairwise)", 20 / 1440, 10, "20, 4")]
    if d.calibration:
        rows.append(("Calibration re-check on fresh labels (2.5 h of people)", 2.5 / 24, 0, "18, 26"))
    if d.ab_test:
        rows.append(("A/B 7 days with live judging and guardrails", 7.0, 340, "11, 10, 16, 17"))
    else:
        rows.append(("Straight to 100 % (no A/B)", 0.0, 0, ""))
    rows.append(("Waiting for reviews and shadow traffic", 1.3, 0, "12"))
    out = [{"stage": s, "days": round(t, 2), "eval $": round(c), "concepts": k} for s, t, c, k in rows]
    out.append({"stage": "Total for one release", "days": round(sum(r[1] for r in rows), 1),
                "eval $": round(sum(r[2] for r in rows)), "concepts": ""})
    return out


def monthly(d: Design | None = None) -> list[dict]:
    """The monthly plan, $ a month, scaled to replies_per_day."""
    d = d or Design()
    k = d.replies_per_day / 1_000_000
    ci_judge = 1_060 if d.judge_cache else round(1_060 / 0.15)       # 85 % of CI verdicts come from the cache
    rows = [("CI evals (19, 18)", "≈ 11,400 case runs a day", 6_040 + ci_judge),
            ("Nightly suite (3, 4, 17)", f"1,440 cases × {d.repeat_runs}", 2_850 * (0.3 + 0.7 * d.repeat_runs / 3)),
            ("Live judging (12, 9, 11)", f"{d.live_judged_share * d.replies_per_day:,.0f} replies a day",
             (1_440 + 600) * k * d.live_judged_share / 0.02),
            ("Canaries (20, 33)", "50 cases × 3, hourly", 860),
            ("Agent suites (15, 16, 13)", "360 conversations + 3,000 canaries", 1_560),
            ("Tracing (21, 22)", "14 M spans a day, " + ("tail-sampled ≈ 10 %" if d.tail_sampling else "all kept"),
             900 * k * (1 if d.tail_sampling else 8.2)),
            ("Langfuse (23)", "1.4 M observations a day, 90 days", 700 * k),
            ("Opik trial (24)", "10 % fan-out, one quarter", 300),
            ("Calibration labels (8, 2)", "100 fresh labels a month", 0)]
    out = [{"component": c, "volume": v, "$ a month": round(x)} for c, v, x in rows]
    total = sum(r["$ a month"] for r in out)
    answer = d.replies_per_day * 0.019 * 30
    out.append({"component": "Total, all-in", "volume": f"≈ {total / answer:.1%} of answering (${answer:,.0f})",
                "$ a month": total})
    return out


def blind_spots(d: Design) -> list[dict]:
    """What each lever catches, and what you lose with it off."""
    out = []
    if not d.paired_gate:
        m = reliability.mcnemar(12, 2)
        out.append({"lever off": "paired gate (19)", "what you stop catching":
                    f"a 12-case regression (1.5 points) hides in run-to-run noise of {reliability.score_sd(3)} points; "
                    f"the paired test flags it (p {m['p']})"})
    if d.repeat_runs < 3:
        out.append({"lever off": f"k = {d.repeat_runs} (19)", "what you stop catching":
                    f"flaky cases; the pass rate wobbles ± {reliability.score_sd(d.repeat_runs)} points instead of "
                    f"± {reliability.score_sd(3)}"})
    if not d.ab_test:
        out.append({"lever off": "A/B test (27)", "what you stop catching":
                    "whether v13 really resolves more disputes: the 4-point gain is a guess"})
    if not d.calibration:
        rg = score.rogan_gladen(0.14, 0.85, 0.93)
        out.append({"lever off": "calibration (8)", "what you stop catching":
                    f"the judge's own errors: it reports 14 % failing when about {rg['true fail rate']} are"})
    if not d.judge_cache:
        out.append({"lever off": "judge cache (6)", "what you stop catching": "nothing, but CI judging costs ≈ 6.7× more"})
    if not d.tail_sampling:
        out.append({"lever off": "tail sampling (21)", "what you stop catching": "nothing, but tracing stores 28 GB a "
                                                                                "day instead of 3.4"})
    if d.live_judged_share < 0.01:
        out.append({"lever off": "live judging (12)", "what you stop catching":
                    "a hallucination surge: too few judged dispute replies for the SPRT to alarm the same morning"})
    return out or [{"lever off": "none", "what you stop catching": "nothing: this is the deck's design"}]


def compare(d: Design) -> dict:
    base_r, mine_r = release(Design())[-1], release(d)[-1]
    base_m, mine_m = monthly(Design())[-1], monthly(d)[-1]
    return {"release days (deck)": base_r["days"], "release days (yours)": mine_r["days"],
            "release $ (deck)": base_r["eval $"], "release $ (yours)": mine_r["eval $"],
            "$ a month (deck)": base_m["$ a month"], "$ a month (yours)": mine_m["$ a month"],
            "blind spots": len([b for b in blind_spots(d) if b["lever off"] != "none"])}


DECISIONS = [   # one ADR per concept, journey order (the Advanced deck's decision register)
    (2, "Monthly 200 random + 100 targeted traces; codebook in git"),
    (26, "Two labellers on 20 %; adjudication; α per category"),
    (1, "Stratified golden set; weighted and per-stratum rates"),
    (5, "Other-family generator; coverage gaps; human review"),
    (21, "Gating criteria + learned weights; re-baseline on change"),
    (4, "3-judge jury for gates; cache by version tuple"),
    (20, "Pairwise both orders; Bradley–Terry per intent"),
    (18, "Rogan–Gladen correction; 100 fresh labels a month"),
    (22, "Embedding relevance, ROC-fitted threshold 0.80"),
    (23, "Graded labels; NDCG@5 + recall@20 gate the index"),
    (9, "Claim-level; NLI screen + LLM for numbers and dates"),
    (10, "Risk-stratified 2 %; SPRT per stratum"),
    (24, "Strict schemas, inline validation, one guided retry"),
    (25, "End state + rule automaton; forbidden = hard fail"),
    (7, "40 personas × 120 scenarios × 3 runs nightly"),
    (8, "3,000 canaries nightly; deletion tests in CI"),
    (19, "k = 3 nightly; flaky list; pass^3 reported"),
    (3, "Four outcome states; retries; checkpoint; totals check"),
    (6, "Smoke + full; paired McNemar; Holm; margins"),
    (27, "Signed manifest; hash on every reply; hourly canary"),
    (13, "Tail sampling with weights; span links; PII redaction"),
    (28, "GenAI semantic conventions pinned; no per-user metric labels"),
    (14, "Langfuse self-hosted as the system of record"),
    (15, "Opik trial on a fan-out; data stays portable"),
    (16, "Cost per resolved conversation; forecast by intent"),
    (17, "P95 budgets per intent; utilisation alarm at 70 %"),
    (11, "User hashing; CUPED; SRM daily; fixed 7 days"),
    (12, "Shadow → judge → A/B non-inferiority → rollout"),
    (30, "Team-draft interleaving for ranker changes"),
    (31, "Thompson sampling for low-risk wording only"),
    (29, "Explicit + implicit feedback, propensity-weighted"),
    (32, "Hourly PSI; page only with weak coverage"),
    (33, "Dated versions only; Shewhart + CUSUM canaries"),
]


def decisions(step: int | None = None) -> list[dict]:
    return [{"concept": f"Evals {concepts.name(c)}", "step": concepts.step_of(c), "decision": t}
            for c, t in DECISIONS if step is None or concepts.step_of(c) == step]


PLAYBOOK = [
    ("Pass rate jumps with no assistant change", "judge version, cache keys, rubric version", "4, 21, 18",
     "pin judges; re-run calibration"),
    ("Offline great, production worse", "coverage of live clusters; held-out slice", "1, 5, 32",
     "add real cases; contamination scan"),
    ("CI fails, re-run passes", "flaky list; within-case variance", "19, 6", "k = 3 for flaky cases; paired test"),
    ("A run \"passes\" during an outage", "error count; totals check", "3", "four-state outcomes; invalidate run"),
    ("Quality drops, no deploy", "manifest hashes live; canary", "27, 33", "restore bundle; check model alias"),
    ("Hallucination alarm", "SPRT stratum; claim types", "10, 9", "roll back; route numbers to LLM verifier"),
    ("Answers on topic but wrong", "recall@20 per index version", "23, 22", "revert chunking; add reranker"),
    ("Agent did something forbidden", "trajectory rules; tool confusion", "25, 24", "hard fail; fix tool descriptions"),
    ("Cost per reply doubled", "cache hit ratio by release", "16", "restore cacheable prompt prefix"),
    ("P95 jumped at peak", "provider utilisation; slow step", "17", "timeouts, fallbacks, shed retries"),
    ("A/B winner vanished", "peeking history; SRM", "11", "fixed horizon; re-run test"),
    ("Dashboards look clean, users complain", "sampling weights; feedback by channel", "13, 29",
     "weight rates; check what was dropped"),
]


def playbook() -> list[dict]:
    return [{"symptom": s, "check first": c, "concepts": k, "first fix": f} for s, c, k, f in PLAYBOOK]


def triage(symptom: str) -> dict:
    """Which concepts to reach for first, for one of the playbook's symptoms (or the closest by words)."""
    words = set(symptom.lower().split())
    best = max(PLAYBOOK, key=lambda p: len(words & set(p[0].lower().split())))
    return {"symptom": best[0], "check first": best[1],
            "concepts": [concepts.name(int(c)) for c in best[2].split(", ")], "first fix": best[3]}


def save(d: Design, path: str | Path = "eval_design.json", notes: str = "") -> Path:
    p = Path(path)
    p.write_text(json.dumps({"design": asdict(d), "release": release(d), "monthly": monthly(d),
                             "blind spots": blind_spots(d), "compare": compare(d), "notes": notes},
                            indent=2, ensure_ascii=False))
    return p

"""Checks for the ✏️ exercises. Each prints ✅ or ❌ with a hint and returns the function to use next: yours if it
passed, else the reference one, so "Run all" always works and later cells still teach."""
from __future__ import annotations

import math


def _ok(msg):
    print("✅", msg)


def _fail(msg, hint):
    print("❌", msg)
    print("   Hint:", hint)
    print("   Using the reference version so the rest of the notebook runs.")


def _safe(fn, *a):
    try:
        return fn(*a), None
    except NotImplementedError:
        return None, "not written yet (it raises NotImplementedError)"
    except Exception as e:  # show learners their error without stopping the notebook
        return None, f"{type(e).__name__}: {e}"


def _same(got, want, close):
    if close is None or got is None:
        return got == want
    if isinstance(want, (tuple, list)):
        return isinstance(got, (tuple, list)) and len(got) == len(want) and \
            all(abs(g - w) <= close for g, w in zip(got, want))
    return isinstance(got, (int, float)) and abs(got - want) <= close


def _run(fn, ref, cases, name, hint, close=None):
    for args in cases:
        got, err = _safe(fn, *args)
        want = ref(*args)
        if err or not _same(got, want, close):
            _fail(f"{name}{args if len(str(args)) < 120 else ''}: " + (err or f"got {got!r}, expected {want!r}"), hint)
            return ref
    _ok(f"{name} works on {len(cases)} cases.")
    return fn


# ------------------------------------------------------------------ Lab 0 · how sure is a rate?
def ref_standard_error(k: int, n: int) -> float:
    p = k / n
    return round(math.sqrt(p * (1 - p) / n) * 100, 2)


def check_standard_error(fn):
    return _run(fn, ref_standard_error, [(1, 10), (31, 200), (124, 800), (0, 50), (5, 10)], "standard_error",
                "p = k / n; standard error = √(p × (1 − p) ÷ n); × 100 for points; round to 2 places.", close=0.01)


# ------------------------------------------------------------------ Lab 1 · Wilson interval
def ref_wilson(k: int, n: int, z: float = 1.96) -> tuple:
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (round(centre - half, 3), round(centre + half, 3))


def check_wilson(fn):
    return _run(fn, ref_wilson, [(31, 200), (18, 200), (1, 10), (0, 40), (120, 800)], "wilson",
                "centre = (p + z²/2n) / (1 + z²/n); half = z·√(p(1−p)/n + z²/4n²) / (1 + z²/n); return (centre − half, "
                "centre + half), each rounded to 3 places.", close=0.001)


def ref_weighted_pass_rate(strata: list) -> float:
    return round(sum(w * p for _, w, p in strata), 3)


def check_weighted_pass_rate(fn):
    s = [("disputes", 0.04, 0.94), ("cards", 0.20, 0.90), ("payments", 0.22, 0.88), ("loans", 0.11, 0.85),
         ("other", 0.43, 0.87)]
    cases = [(s,), ([("disputes", 0.21, 0.94), ("other", 0.79, 0.87)],), ([("all", 1.0, 0.9)],)]
    return _run(fn, ref_weighted_pass_rate, cases, "weighted_pass_rate",
                "Σ traffic share × pass rate over the segments; round to 3 places.", close=0.001)


# ------------------------------------------------------------------ Lab 2 · rubric with gates
def ref_rubric_pass(scores: dict, weights: dict, gates: list, share: float = 0.7) -> bool:
    if any(scores[g] < 2 for g in gates):
        return False
    return sum(weights[c] * scores[c] for c in weights) >= share * sum(2 * w for w in weights.values())


def check_rubric_pass(fn):
    w = {"facts": 1.9, "policy": 2.4, "next step": 0.9, "tone": 0.4}
    g = ["facts", "policy"]
    cases = [({"facts": 2, "policy": 0, "next step": 2, "tone": 2}, w, g),
             ({"facts": 2, "policy": 2, "next step": 2, "tone": 2}, w, g),
             ({"facts": 2, "policy": 2, "next step": 0, "tone": 0}, w, g),
             ({"facts": 1, "policy": 2, "next step": 2, "tone": 2}, w, g),
             ({"facts": 0, "policy": 0, "next step": 2, "tone": 2}, w, [])]
    return _run(fn, ref_rubric_pass, cases, "rubric_pass",
                "fail if any gating criterion scores below 2; otherwise pass if Σ weight × score ≥ 70 % of "
                "Σ weight × 2.")


def ref_rogan_gladen(flagged: float, sens: float, spec: float) -> float:
    return round(max(0.0, (flagged + spec - 1) / (sens + spec - 1)), 3)


def check_rogan_gladen(fn):
    return _run(fn, ref_rogan_gladen, [(0.14, 0.85, 0.93), (0.07, 0.85, 0.93), (0.30, 0.9, 0.9), (0.05, 0.8, 0.9)],
                "rogan_gladen", "(flagged + spec − 1) ÷ (sens + spec − 1), not below 0, rounded to 3 places.",
                close=0.001)


# ------------------------------------------------------------------ Lab 3 · DCG and NDCG
def ref_ndcg(rels: list) -> float:
    d = sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(rels))
    ideal = sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(sorted(rels, reverse=True)))
    return round(d / ideal, 2) if ideal else 0.0


def check_ndcg(fn):
    return _run(fn, ref_ndcg, [([2, 2, 0, 1, 0],), ([0, 1, 2, 2, 0],), ([2, 1, 0],), ([0, 0, 0],), ([1],)], "ndcg",
                "DCG = Σ (2^rel − 1) ÷ log2(position + 1), positions from 1; divide by the DCG of the same grades "
                "sorted best first; 0 if that is 0; round to 2.", close=0.01)


# ------------------------------------------------------------------ Lab 4 · trajectory score
def ref_trajectory_score(end_ok: bool, rules_ok: bool, ref_steps: int, steps: int, forbidden: bool) -> float:
    if forbidden:
        return 0.0
    return round(0.6 * end_ok + 0.3 * rules_ok + 0.1 * min(1.0, ref_steps / steps), 2)


def check_trajectory_score(fn):
    cases = [(True, True, 5, 6, False), (True, True, 5, 5, False), (True, False, 5, 5, False),
             (True, True, 5, 9, False), (True, True, 5, 5, True), (False, True, 5, 4, False)]
    return _run(fn, ref_trajectory_score, cases, "trajectory_score",
                "0 if anything forbidden; else 0.6 × end state + 0.3 × rules + 0.1 × min(1, ref ÷ actual steps); "
                "round to 2.", close=0.01)


# ------------------------------------------------------------------ Lab 5 · McNemar
def ref_mcnemar(b: int, c: int) -> float:
    return round((abs(b - c) - 1) ** 2 / (b + c), 2) if b + c else 0.0


def check_mcnemar(fn):
    return _run(fn, ref_mcnemar, [(12, 2), (2, 12), (8, 7), (30, 10), (0, 0)], "mcnemar",
                "only the cases that changed count: (|b − c| − 1)² ÷ (b + c); 0 if b + c is 0; round to 2.",
                close=0.01)


# ------------------------------------------------------------------ Lab 6 · metric series
def ref_series(labels: dict) -> int:
    n = 1
    for v in labels.values():
        n *= v
    return n


def check_series(fn):
    cases = [({"model": 3, "intent": 40, "outcome": 4},), ({"model": 3, "intent": 40, "outcome": 4, "user": 1_200_000},),
             ({"model": 2},), ({},)]
    return _run(fn, ref_series, cases, "series",
                "each combination of label values is its own series: multiply the distinct counts (1 if no labels).")


# ------------------------------------------------------------------ Lab 7 · cost of a reply
def ref_reply_cents(new_input: int, cached: int, output: int, tools_cents: float = 1.0) -> float:
    return round((new_input * 3.0 + cached * 0.30 + output * 15.0) / 1e6 * 100 + tools_cents, 2)


def check_reply_cents(fn):
    cases = [(4_200, 16_800, 800, 1.0), (21_000, 0, 800, 1.0), (4_200, 16_800, 800, 0.0), (0, 0, 0, 0.5)]
    return _run(fn, ref_reply_cents, cases, "reply_cents",
                "$3/M new input, $0.30/M cached, $15/M output; × 100 for cents; add the tools; round to 2.",
                close=0.01)


# ------------------------------------------------------------------ Lab 8 · sample size
def ref_n_per_arm(p1: float, p2: float) -> int:
    return int(round(7.84 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2, -1))


def check_n_per_arm(fn):
    return _run(fn, ref_n_per_arm, [(0.74, 0.78), (0.74, 0.76), (0.70, 0.78), (0.5, 0.6)], "n_per_arm",
                "7.84 × (p1(1 − p1) + p2(1 − p2)) ÷ (p2 − p1)², rounded to the nearest 10.", close=10)


# ------------------------------------------------------------------ Lab 9 · PSI
def ref_psi(expected: dict, actual: dict) -> float:
    return round(sum((actual[k] - expected[k]) * math.log(actual[k] / expected[k]) for k in expected), 3)


def check_psi(fn):
    e = {"disputes": 0.03, "cards": 0.22, "payments": 0.20, "balance": 0.45, "loans": 0.10}
    a = {"disputes": 0.21, "cards": 0.179, "payments": 0.163, "balance": 0.366, "loans": 0.082}
    cases = [(e, a), (e, e), ({"x": 0.5, "y": 0.5}, {"x": 0.6, "y": 0.4})]
    return _run(fn, ref_psi, cases, "psi", "Σ (actual − expected) × ln(actual ÷ expected) over the buckets; round "
                                           "to 3.", close=0.001)


# ------------------------------------------------------------------ Lab 10 · capstone: release budget
def ref_release_ok(stage_days: list, stage_dollars: list, max_days: float = 10.0, max_dollars: float = 600.0) -> bool:
    return sum(stage_days) <= max_days and sum(stage_dollars) <= max_dollars


def check_release_ok(fn):
    cases = [([0.01, 0.03, 0.02, 0.01, 0.1, 7.0, 1.3], [21, 117, 35, 10, 0, 340, 0]),
             ([0.01, 0.03, 0.02, 0.01, 0.1, 14.0, 1.3], [21, 117, 35, 10, 0, 680, 0]),
             ([0.01, 0.03, 0.02, 0.01, 0.1, 0.0, 1.3], [21, 117, 35, 10, 0, 0, 0]),
             ([1.0] * 11, [50] * 11)]
    return _run(fn, ref_release_ok, cases, "release_ok",
                "add up the days and the dollars across stages; both totals must be within the budget "
                "(≤ 10 days and ≤ $600).")


# ------------------------------------------------------------------ Lab 10 · Pick the metric
def ref_unigram_f1(pred: str, ref: str) -> float:
    from collections import Counter
    p, r = pred.lower().split(), ref.lower().split()
    overlap = sum((Counter(p) & Counter(r)).values())
    if not overlap:
        return 0.0
    prec, rec = overlap / len(p), overlap / len(r)
    return round(2 * prec * rec / (prec + rec), 3)


def check_unigram_f1(fn):
    return _run(fn, ref_unigram_f1, [("the refund is due", "the refund is due"), ("refund in 3 days", "refund in 5 days"),
                                     ("hello", "goodbye"), ("a a b", "a b b c")], "unigram_f1",
                "Lower-case and split both texts into words. overlap = words shared, counting repeats only as often as "
                "both have them (Counter(p) & Counter(r)). precision = overlap / words in pred, recall = overlap / "
                "words in ref, F1 = 2PR / (P + R); 0 if no overlap; round to 3.", close=0.001)


def ref_dag_score(answers: list, fail_scores: list, top: int = 5) -> int:
    for ok, sc in zip(answers, fail_scores):
        if not ok:
            return sc
    return top


def check_dag_score(fn):
    return _run(fn, ref_dag_score, [([True, True, True, True], [0, 0, 1, 3]), ([True, False, True, True], [0, 0, 1, 3]),
                                    ([True, True, True, False], [0, 0, 1, 3]), ([False, False, False, False], [0, 0, 1, 3]),
                                    ([True, True, False, True], [0, 0, 1, 3])], "dag_score",
                "Walk the answers in order; at the first False return that node's fail score; if all are True return top.")

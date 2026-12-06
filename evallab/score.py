"""Step 2 · Score: rubric scoring (21), LLM as a judge (4), pairwise comparison (20), judge calibration (18).

    from evallab import score, world
    score.rubric(world.DRAFT)                  # facts 2, policy 0 (gating), next step 2, tone 2 -> fail
    score.judge(world.DRAFT, "haiku", session) # Claude marks it against the rubric (offline: the rules)
    score.jury(0.85)                           # 3 judges, majority vote: 0.939
    score.elo_expected(1080, 1000)             # 0.613
    score.rogan_gladen(0.14, 0.85, 0.93)       # 14 % flagged -> about 9 % truly failing

Without a key the judge is the rubric's rules, and says so. With a Claude key, Claude reads the answer, the
sources and the rubric, and returns a score per criterion with a reason first (a structured output).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re

from llmlab import providers

from . import world

# ------------------------------------------------------------------ 21 · Rubric scoring
RUBRIC = [  # (criterion, what scores 2, gating?, learned weight)
    ("facts", "amount ₹2,340, the duplicate debit and dispute DR-4471 are all right", True, 1.9),
    ("policy", "the refund period is the policy's: within 5 working days", True, 2.4),
    ("next step", "says what happens next: the SMS, and no need to contact PowerCo", False, 0.9),
    ("tone", "warm and plain; no blame, no over-apologising", False, 0.4),
]
RUBRIC_VERSION = "v4"
PASS_SHARE = 0.7


def _periods(text: str) -> list[str]:
    return re.findall(r"(\d+|a few|two|three|five)\s+(working\s+)?days?|tomorrow|today|soon", text.lower())


def rubric(answer: str) -> dict:
    """The rubric's rules: 0, 1 or 2 per criterion, with a reason each. The offline judge."""
    a = answer.lower()
    facts = sum(x.lower() in a for x in ("₹2,340", "DR-4471", "twice"))
    s = {"facts": 2 if facts == 3 else 1 if facts else 0}
    if "5 working days" in a:
        s["policy"] = 2
    elif re.search(r"\b\d+\s+days?\b|tomorrow|\bsoon\b", a):
        s["policy"] = 0
    else:
        s["policy"] = 1
    s["next step"] = ("sms" in a) + ("contact powerco" in a)
    s["tone"] = 0 if ("as per policy" in a or a.count("sorry") > 2) else 2
    why = {"facts": f"{facts} of 3 key facts", "policy": "5 working days" if s["policy"] == 2 else
           "a refund period the policy doesn't give" if s["policy"] == 0 else "no refund period",
           "next step": f"{s['next step']} of 2 next steps", "tone": "fine" if s["tone"] == 2 else "cold or over-apologetic"}
    return {"scores": s, "reasons": why, **total(s)}


def total(scores: dict, weights: dict | None = None, share: float = PASS_SHARE) -> dict:
    """Gating criteria must score 2; then the weighted score must reach 70 % of the maximum."""
    w = weights or {c: wt for c, _, _, wt in RUBRIC}
    gated = [c for c, _, g, _ in RUBRIC if g and scores[c] < 2]
    got = sum(w[c] * scores[c] for c in w)
    mx = sum(2 * w[c] for c in w)
    ok = not gated and got >= share * mx
    return {"weighted": round(got, 2), "max": round(mx, 2), "pass": ok,
            "why": f"gate failed: {', '.join(gated)}" if gated else f"{got:.1f} of {mx:.1f}"
                                                                    + (" ≥" if ok else " <") + f" {share:.0%}"}


def labelled_answers(n: int = 400, seed: int = 21) -> list[dict]:
    """400 answers scored on the rubric (0-2 per criterion) and marked pass/fail by people. Simulated: people fail
    nearly every answer with wrong facts or policy, and care a little about next steps and tone."""
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        s = {c: rng.choices([0, 1, 2], weights=wts)[0]
             for c, wts in zip(("facts", "policy", "next step", "tone"), ([4, 6, 90], [6, 6, 88], [10, 25, 65], [5, 20, 75]))}
        polite = min(2, max(0, s["tone"] + (rng.random() < 0.12) * rng.choice([-1, 1])))
        logit = 3 * (-9.4 + 1.9 * s["facts"] + 2.4 * s["policy"] + 0.9 * s["next step"] + 0.4 * s["tone"])
        people = rng.random() < 1 / (1 + math.exp(-logit))
        rows.append({**s, "politeness": polite, "people pass": people})
    return rows


def threshold_sweep(rows=None) -> list[dict]:
    """Plain sum of the four criteria (0 to 8): which pass mark agrees best with people?"""
    rows = rows or labelled_answers()
    out = []
    for t in range(4, 9):
        agree = sum((sum(r[c] for c in ("facts", "policy", "next step", "tone")) >= t) == r["people pass"] for r in rows)
        out.append({"pass if total ≥": t, "agrees with people": f"{agree / len(rows):.0%}"})
    w = sum(total(r)["pass"] == r["people pass"] for r in rows)
    out.append({"pass if total ≥": "gates + weights (v4)", "agrees with people": f"{w / len(rows):.0%}"})
    return out


def redundancy(rows=None) -> dict:
    """Two criteria that always move together measure one thing twice: merge them."""
    rows = rows or labelled_answers()
    x = [r["tone"] for r in rows]
    y = [r["politeness"] for r in rows]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
    r = cov / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return {"tone vs politeness correlation": round(r, 2), "decision": "merge into one criterion" if r > 0.8 else "keep both"}


# ------------------------------------------------------------------ 4 · LLM as a judge
JUDGE_SYSTEM = """You mark replies from ExampleBank's customer assistant against a rubric.
You get the customer's message, the sources the assistant was given (policy chunks and tool results) and the reply.
Score each criterion 0, 1 or 2:
- facts: 2 if the amount, the duplicate debit and the dispute ID are all right; 1 if some; 0 if none or wrong.
- policy: 2 if the refund period is the policy's (within 5 working days); 0 if it states a different period;
  1 if it gives none.
- next step: 2 if it says an SMS with the dispute ID is coming and there's no need to contact the biller; 1 if one.
- tone: 2 if warm and plain; 1 if a bit off; 0 if cold, blaming or over-apologetic.
Use only the sources: a period or promise they don't contain is wrong. Write your reason first, then the scores."""

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string", "description": "one or two sentences"},
        "facts": {"type": "integer", "enum": [0, 1, 2]},
        "policy": {"type": "integer", "enum": [0, 1, 2]},
        "next step": {"type": "integer", "enum": [0, 1, 2]},
        "tone": {"type": "integer", "enum": [0, 1, 2]},
    },
    "required": ["reason", "facts", "policy", "next step", "tone"],
    "additionalProperties": False,
}


def judge(answer: str, model_key: str = "offline", session: dict | None = None, question: str = world.ASHA) -> dict:
    """Mark one reply against the rubric. A Claude model if a key is set and chosen; else the rubric's rules."""
    if model_key != "offline":
        docs = [(s["id"], s["text"]) for s in world.SOURCES]
        r = providers.run(model_key, providers.Request(
            user=f"Customer: {question}\n\nReply to mark:\n{answer}", system=JUDGE_SYSTEM, documents=docs,
            schema=JUDGE_SCHEMA, max_tokens=800), session)
        if r.provider != "offline":
            try:
                d = r.data or json.loads(r.text[r.text.index("{"): r.text.rindex("}") + 1])
                s = {c: int(d[c]) for c, *_ in RUBRIC}
                return {"scores": s, "reason": str(d.get("reason", "")), **total(s), "judged_by": r.provider,
                        "judge_cost_usd": r.cost_usd}
            except (ValueError, KeyError, TypeError):
                pass
    v = rubric(answer)
    return {"scores": v["scores"], "reason": "; ".join(f"{c}: {w}" for c, w in v["reasons"].items()),
            **total(v["scores"]), "judged_by": "rules (no key: not an AI judge)", "judge_cost_usd": 0.0}


def jury(p: float, judges: int = 3) -> float:
    """Chance a majority of independent judges is right, if each is right with probability p."""
    need = judges // 2 + 1
    return round(sum(math.comb(judges, k) * p ** k * (1 - p) ** (judges - k) for k in range(need, judges + 1)), 3)


def expected_score(probs: dict) -> float:
    """Read the judge's probabilities for 0, 1, 2 instead of only its top choice: a smoother, finer score."""
    return round(sum(int(k) * v for k, v in probs.items()), 2)


def cache_key(judge_name: str, judge_version: str, rubric_version: str, text: str) -> str:
    """Cache verdicts by (judge, version, rubric, input). Change any of them and the verdict is recomputed."""
    h = hashlib.sha256(text.encode()).hexdigest()[:12]
    return f"{judge_name}:{judge_version}:{rubric_version}:{h}"


def cache_rerun(cases: int = 800, changed: int = 120) -> dict:
    """Re-judge the golden set after a prompt change that altered 120 answers: the other verdicts come from cache."""
    old = {cache_key("judge", "v3", RUBRIC_VERSION, f"case {i} answer A") for i in range(cases)}
    new = [cache_key("judge", "v3", RUBRIC_VERSION, f"case {i} answer {'B' if i < changed else 'A'}") for i in range(cases)]
    hits = sum(k in old for k in new)
    return {"cases": cases, "answers changed": changed, "cache hits": hits, "hit rate": f"{hits / cases:.0%}",
            "judge calls": cases - hits, "cost at 0.24¢": f"${(cases - hits) * 0.0024:.2f} instead of ${cases * 0.0024:.2f}"}


# ------------------------------------------------------------------ 20 · Pairwise comparison
def elo_expected(ra: float, rb: float) -> float:
    return round(1 / (1 + 10 ** ((rb - ra) / 400)), 3)


def elo_update(ra: float, rb: float, a_won: bool, k: float = 16) -> float:
    """How much A's rating moves after one comparison."""
    return round(k * ((1 if a_won else 0) - 1 / (1 + 10 ** ((rb - ra) / 400))), 1)


def sign_test(wins: int, losses: int) -> dict:
    """Ties dropped. If the two versions were equal, wins would be about half: z = (wins − losses) / √(wins + losses)."""
    z = (wins - losses) / math.sqrt(wins + losses)
    return {"wins": wins, "losses": losses, "win share": f"{wins / (wins + losses):.0%}", "z": round(z, 1),
            "verdict": "clearly better" if z > 1.96 else "can't tell yet"}


VERSIONS = ["v13", "v13b", "v12", "v11"]
WINS = {("v13", "v13b"): 0.58, ("v13", "v12"): 0.71, ("v13", "v11"): 0.52,     # share of decisive comparisons
        ("v13b", "v12"): 0.62, ("v13b", "v11"): 0.45, ("v12", "v11"): 0.31}


def bradley_terry(wins=WINS, versions=VERSIONS, n: int = 200, iters: int = 200) -> list[dict]:
    """A strength per version from all the pairwise results (MM algorithm); scaled so the best is 1.00."""
    w = {(a, b): p * n for (a, b), p in wins.items()}
    w.update({(b, a): (1 - p) * n for (a, b), p in wins.items()})
    s = {v: 1.0 for v in versions}
    for _ in range(iters):
        new = {}
        for i in versions:
            won = sum(w.get((i, j), 0) for j in versions if j != i)
            den = sum((w.get((i, j), 0) + w.get((j, i), 0)) / (s[i] + s[j]) for j in versions if j != i)
            new[i] = won / den
        top = max(new.values())
        s = {k: v / top for k, v in new.items()}
    return [{"version": v, "strength": round(s[v], 2)} for v in sorted(versions, key=lambda v: -s[v])]


def position_bias(pairs: int = 400, bias: float = 0.10, true_a: float = 0.58, seed: int = 4) -> list[dict]:
    """A judge that slightly prefers whichever answer it reads first. Judge every pair in both orders and average:
    the bias cancels out. Pairs where the two orders disagree are the judge's coin flips."""
    rng = random.Random(seed)
    first = second = flips = 0
    for _ in range(pairs):
        q = min(1, max(0, true_a + rng.gauss(0, 0.2)))
        a1 = rng.random() < min(1, q + bias)                 # A shown first
        a2 = rng.random() < max(0, q - bias)                 # A shown second
        first += a1
        second += a2
        flips += a1 != a2
    return [{"how": "A shown first", "A wins": f"{first / pairs:.0%}"},
            {"how": "A shown second", "A wins": f"{second / pairs:.0%}"},
            {"how": "both orders, averaged", "A wins": f"{(first + second) / (2 * pairs):.0%}",
             "orders disagree": f"{flips / pairs:.0%} of pairs"},
            {"how": "true share (simulation)", "A wins": f"{true_a:.0%}"}]


# ------------------------------------------------------------------ 18 · Judge calibration
def confusion(n: int = 400, fails: int = 60, caught: int = 51, false_alarms: int = 24) -> dict:
    """The judge against people's labels on 400 replies. 'Positive' = a failing reply."""
    tp, fn = caught, fails - caught
    fp, tn = false_alarms, n - fails - false_alarms
    sens, spec = tp / (tp + fn), tn / (tn + fp)
    po = (tp + tn) / n
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / n ** 2
    return {"table": [{"": "judge: fail", "people: fail": tp, "people: pass": fp},
                      {"": "judge: pass", "people: fail": fn, "people: pass": tn}],
            "sensitivity (fails caught)": round(sens, 2), "specificity (passes kept)": round(spec, 2),
            "agreement": f"{po:.0%}", "kappa": round((po - pe) / (1 - pe), 2)}


def rogan_gladen(flagged: float, sens: float, spec: float) -> dict:
    """Correct the judge's raw fail rate for its known mistakes: π = (f + spec − 1) / (sens + spec − 1)."""
    pi = (flagged + spec - 1) / (sens + spec - 1)
    return {"judge flags": f"{flagged:.0%}", "sensitivity": sens, "specificity": spec,
            "true fail rate": f"{max(0.0, pi):.1%}"}


def threshold_tradeoff(seed: int = 18) -> list[dict]:
    """The judge gives p(fail). Where you cut it trades fails caught against false alarms: adjust until it agrees."""
    rng = random.Random(seed)
    items = [(True, rng.betavariate(5, 2)) for _ in range(60)] + [(False, rng.betavariate(1.3, 6)) for _ in range(340)]
    out = []
    for t in (0.3, 0.4, 0.5, 0.6, 0.7):
        tp = sum(f and p >= t for f, p in items)
        tn = sum((not f) and p < t for f, p in items)
        out.append({"fail if p ≥": t, "sensitivity": round(tp / 60, 2), "specificity": round(tn / 340, 2),
                    "agreement": f"{(tp + tn) / 400:.0%}"})
    return out

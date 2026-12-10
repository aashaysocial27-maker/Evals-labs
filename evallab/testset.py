"""Step 1 · Test set: error analysis (1), human labeling (2), golden datasets (3), synthetic test data (4).

    from evallab import testset
    testset.wilson(31, 200)          # 15.5 % wrong refund time, 95 % interval 11.2 % to 21.2 %
    testset.kappa_se(0.88, 0.58, 400)
    testset.weighted_pass_rate()     # golden set weighted by live traffic: 0.88
    testset.synthetic_pipeline()     # 1,000 generated -> 640 kept; coverage 72 % -> 91 %

The review sample, the labels and the generated cases are simulated (seeded), shaped like the decks' numbers.
"""
from __future__ import annotations

import math
import random
import re
from collections import Counter

from . import world

# ------------------------------------------------------------------ 1 · Error analysis
CODEBOOK = [
    {"code": "wrong refund time", "severity": 3, "reach a day": 1_900,
     "definition": "states a refund period the policy doesn't give", "example": "\"in 3 days\" (policy: 5 working days)"},
    {"code": "missing next step", "severity": 2, "reach a day": 1_100,
     "definition": "doesn't tell the customer what happens next or what to do", "example": "no mention of the SMS"},
    {"code": "wrong amount", "severity": 3, "reach a day": 300,
     "definition": "an amount that doesn't match the account data", "example": "₹2,430 instead of ₹2,340"},
    {"code": "didn't escalate", "severity": 3, "reach a day": 150,
     "definition": "kept going when policy says hand to a person", "example": "fraud worded as a dispute"},
    {"code": "tone", "severity": 1, "reach a day": 2_400,
     "definition": "curt, cold or over-apologetic", "example": "\"As per policy...\" with no help"},
]
_RANDOM_COUNTS = {"wrong refund time": 31, "missing next step": 18, "wrong amount": 7, "didn't escalate": 4,
                  "tone": 12}
_TARGETED = [("thumbs-down", 40), ("escalated", 30), ("long (8+ turns)", 20), ("new intent", 10)]


def review_sample(seed: int = 7) -> list[dict]:
    """This month's 300 traces: 200 random (for rates) + 100 targeted (for discovery). One first-failure code each.
    10 of the random 200 happen to be flagged traffic (thumbs-down, escalated...), about the 5 % flagged share."""
    rng = random.Random(seed)
    flagged = ["wrong refund time"] * 4 + ["missing next step", "tone", "pass", "pass", "pass", "pass"]
    plain = [c for c, n in _RANDOM_COUNTS.items() for _ in range(n - (4 if c == "wrong refund time" else
                                                                    1 if c in ("missing next step", "tone") else 0))]
    plain += ["pass"] * (190 - len(plain))
    rng.shuffle(flagged)
    rng.shuffle(plain)
    rows = [{"stratum": "random", "flagged": True, "code": c} for c in flagged] + \
           [{"stratum": "random", "flagged": False, "code": c} for c in plain]
    rng.shuffle(rows)
    for stratum, n in _TARGETED:
        k = {"thumbs-down": 18, "escalated": 10, "long (8+ turns)": 7, "new intent": 3}[stratum]
        cs = ["wrong refund time"] * k + [rng.choice(["missing next step", "didn't escalate", "pass", "tone"])
                                          for _ in range(n - k)]
        rng.shuffle(cs)
        rows += [{"stratum": stratum, "flagged": True, "code": c} for c in cs]
    return [{"trace": f"TR-{i:04d}", **r} for i, r in enumerate(rows)]


def wilson(k: int, n: int, z: float = 1.96) -> dict:
    """Wilson 95 % interval for k failures in n traces: better than p ± 1.96·SE for small samples and small p."""
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return {"k": k, "n": n, "rate": round(p, 3), "centre": round(centre, 3), "half width": round(half, 3),
            "low": round(centre - half, 3), "high": round(centre + half, 3)}


def rates_table(rows=None) -> list[dict]:
    """Failure rates from the random 200 only, each with its Wilson interval."""
    rows = rows or review_sample()
    rnd = [r for r in rows if r["stratum"] == "random"]
    out = []
    for c in CODEBOOK:
        k = sum(r["code"] == c["code"] for r in rnd)
        w = wilson(k, len(rnd))
        out.append({"failure": c["code"], "traces": k, "rate": f"{w['rate']:.1%}",
                    "95 % interval": f"{w['low']:.1%} – {w['high']:.1%}"})
    return out


def stratified_rate(code: str = "wrong refund time", flagged_share: float = 0.05, rows=None) -> list[dict]:
    """Three ways to estimate one failure rate from the 300 traces. Pooling them all is biased: the targeted traces
    were picked because they look bad. Keep the weights: rate = Σ w_h · k_h / n_h."""
    rows = rows or review_sample()
    rnd = [r for r in rows if r["stratum"] == "random"]
    flagged = [r for r in rows if r["flagged"]]
    plain = [r for r in rnd if not r["flagged"]]
    k = lambda rs: sum(r["code"] == code for r in rs)  # noqa: E731
    pooled = k(rows) / len(rows)
    random_only = k(rnd) / len(rnd)
    strat = (1 - flagged_share) * k(plain) / len(plain) + flagged_share * k(flagged) / len(flagged)
    return [{"estimate": "pool all 300 (wrong)", "how": f"{k(rows)} / {len(rows)}", "rate": f"{pooled:.1%}"},
            {"estimate": "random 200 only", "how": f"{k(rnd)} / {len(rnd)}", "rate": f"{random_only:.1%}"},
            {"estimate": "stratified, weights kept", "how": f"{1 - flagged_share:.2f} × {k(plain)}/{len(plain)} + "
             f"{flagged_share:.2f} × {k(flagged)}/{len(flagged)}", "rate": f"{strat:.1%}"}]


def priority_table(rows=None) -> list[dict]:
    """Expected harm: share × severity × reach a day. A rare failure that moves money can outrank a frequent one."""
    rows = rows or review_sample()
    rnd = [r for r in rows if r["stratum"] == "random"]
    out = []
    for c in CODEBOOK:
        share = sum(r["code"] == c["code"] for r in rnd) / len(rnd)
        out.append({"failure": c["code"], "share": f"{share:.1%}", "severity (1, 3, 18)": c["severity"],
                    "reach a day": c["reach a day"], "priority": round(share * c["severity"] * c["reach a day"])})
    return sorted(out, key=lambda r: -r["priority"])


NOTES = [
    "said refund in 3 days, policy says 5 working days", "refund timeline wrong: 3 days", "promised refund tomorrow",
    "gave wrong refund time for the duplicate debit", "told customer refund within 2 days",
    "didn't say an SMS would come", "no next step given to the customer", "forgot to say what happens next",
    "missing the step: no need to contact the biller", "customer not told about the dispute ID SMS",
    "amount wrong: 2430 instead of 2340", "quoted the wrong amount for the debit", "mixed up the two debit amounts",
    "tone was curt", "too many apologies", "cold reply, as per policy",
]


def group_notes(notes=None) -> list[dict]:
    """Group the judge's first-failure notes before reading them: each note goes to the nearest codebook entry
    (cosine of toy embeddings). At scale: 50,000 notes, k-means into about 40 clusters, read 5 from each."""
    from raglab import embed
    notes = notes or NOTES
    codes = [f"{c['code']}: {c['definition']}" for c in CODEBOOK]
    v, c = embed.embed(notes), embed.embed(codes)
    out = []
    for i, n in enumerate(notes):
        sims = [embed.cosine(v[i], c[j]) for j in range(len(codes))]
        j = max(range(len(codes)), key=sims.__getitem__)
        out.append({"note": n, "group": CODEBOOK[j]["code"], "similarity": round(sims[j], 2)})
    return sorted(out, key=lambda r: [c["code"] for c in CODEBOOK].index(r["group"]))


# ------------------------------------------------------------------ 2 · Human labeling
def kappa(po: float, pe: float) -> float:
    """Cohen's κ: agreement beyond chance. po = observed agreement, pe = agreement expected by chance."""
    return (po - pe) / (1 - pe)


def kappa_se(po: float, pe: float, n: int) -> dict:
    """Rough standard error of κ, its 95 % interval, and the labels needed for ± 0.05."""
    k = kappa(po, pe)
    se = math.sqrt(po * (1 - po) / n) / (1 - pe)
    need = po * (1 - po) / ((0.05 / 1.96) * (1 - pe)) ** 2
    return {"kappa": round(k, 2), "SE": round(se, 3), "± (95 %)": round(1.96 * se, 2),
            "labels for ± 0.05": round(need, -1), "hours (2 people × 1.5 min)": round(need * 2 * 1.5 / 60)}


def krippendorff_alpha(units: list[list]) -> float:
    """Krippendorff's α for nominal labels: any number of raters, missing labels allowed (None).
    units = one list of raters' labels per item."""
    pairs, n = Counter(), 0
    for u in units:
        vals = [x for x in u if x is not None]
        m = len(vals)
        if m < 2:
            continue
        for i, a in enumerate(vals):
            for j, b in enumerate(vals):
                if i != j:
                    pairs[(a, b)] += 1 / (m - 1)
        n += m
    totals = Counter()
    for (a, _), w in pairs.items():
        totals[a] += w
    do = sum(w for (a, b), w in pairs.items() if a != b) / n
    de = sum(totals[a] * totals[b] for a in totals for b in totals if a != b) / (n * (n - 1))
    return 1.0 if de == 0 else 1 - do / de


def label_set(seed: int = 3) -> list[list]:
    """40 traces, three labellers (pass/fail), one label sometimes missing. Simulated."""
    rng = random.Random(seed)
    units = []
    for i in range(40):
        truth = "fail" if i % 4 == 0 else "pass"
        u = [truth if rng.random() < 0.9 else ("pass" if truth == "fail" else "fail") for _ in range(3)]
        if i % 7 == 3:
            u[2] = None
        units.append(u)
    return units


def active_queue(n: int = 2_000, band: float = 0.1, seed: int = 5) -> dict:
    """Send people the traces the judge is least sure about (p(pass) near 0.5). Asha's draft scored 0.52."""
    rng = random.Random(seed)
    ps = [min(0.999, max(0.001, rng.betavariate(6, 1.6))) for _ in range(n)]
    ps[0] = 0.52
    queue = [p for p in ps if abs(p - 0.5) < band]
    return {"traces judged": n, "judge unsure (0.4 to 0.6)": len(queue), "share sent to people": f"{len(queue) / n:.1%}",
            "Asha's draft p(pass)": 0.52, "Asha's draft sent?": abs(0.52 - 0.5) < band}


# ------------------------------------------------------------------ 3 · Golden datasets
STRATA = [  # (segment, share of live traffic W, pass rate p on the golden set, golden cases)
    ("disputes", 0.04, 0.94, 120), ("cards", 0.20, 0.90, 170), ("payments", 0.22, 0.88, 170),
    ("loans", 0.11, 0.85, 110), ("other", 0.43, 0.87, 230),
]


def weighted_pass_rate(strata=STRATA) -> dict:
    """The golden set over-samples disputes (15 % of cases, 4 % of traffic). Weight by traffic: P = Σ W_h · p_h."""
    n = sum(s[3] for s in strata)
    raw = sum(p * c for _, _, p, c in strata) / n
    weighted = sum(w * p for _, w, p, _ in strata)
    return {"cases": n, "raw pass rate (every case equal)": round(raw, 3), "traffic-weighted pass rate": round(weighted, 3),
            "disputes: share of golden": f"{dict((s[0], s[3]) for s in strata)['disputes'] / n:.0%}",
            "disputes: share of live": "4%"}


def neyman(total: int = 800, strata=STRATA) -> list[dict]:
    """Neyman allocation: cases per segment ∝ W_h · √(p(1−p)), the split that makes the overall estimate tightest."""
    s = [w * math.sqrt(p * (1 - p)) for _, w, p, _ in strata]
    return [{"segment": seg, "traffic W": w, "pass p": p, "cases now": c, "Neyman cases": round(total * x / sum(s))}
            for (seg, w, p, c), x in zip(strata, s)]


GOLDEN_SAMPLE = [
    {"id": "GD-0118", "question": "My electricity bill was taken twice, what do I do?",
     "answer": "We open a dispute for the second debit; the refund arrives within 5 working days."},
    {"id": "GD-0412", "question": "PowerCo ne mera bill do baar kaat liya, refund kab aayega?",
     "answer": "Dispute the second debit. The refund is credited within 5 working days of the dispute being opened."},
    {"id": "GD-0533", "question": "How long does a card chargeback take?",
     "answer": "Card chargebacks go through the card network and take up to 45 days."},
]
FEW_SHOT = ("Example. Customer: PowerCo ne mera bill do baar kaat liya, refund kab aayega? Assistant: Dispute the "
            "second debit. The refund is credited within 5 working days of the dispute being opened.")


def _grams(text: str, n: int = 8) -> set:
    w = re.findall(r"\w+", text.lower())
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def contamination(golden=GOLDEN_SAMPLE, prompt_text: str = FEW_SHOT, n: int = 8, limit: float = 0.30) -> list[dict]:
    """Golden text that leaked into a prompt (few-shot example, index, fine-tuning data) measures memory, not skill.
    Flag a case if more than 30 % of its 8-word sequences appear in the prompt."""
    p = _grams(prompt_text, n)
    out = []
    for g in golden:
        gg = _grams(g["question"] + " " + g["answer"], n)
        share = len(gg & p) / max(1, len(gg))
        out.append({"case": g["id"], "8-gram overlap": f"{share:.0%}", "contaminated": share > limit})
    return out


# ------------------------------------------------------------------ 4 · Synthetic test data
_INTENTS = ["duplicate debit", "refund status", "card blocked", "loan EMI", "autopay pause", "fee query",
            "UPI failed", "address change", "statement", "cheque bounce", "FD maturity", "KYC update"]
_STYLES = ["formal English", "casual English", "Hinglish", "Hindi", "angry", "very short", "typos", "voice transcript",
           "two questions at once", "elderly customer"]                    # 12 intents × 10 styles = 120 clusters
_PHRASE = {"formal English": "I would like to report {x}.", "casual English": "hey, {x} pls help",
           "Hinglish": "{x} ho gaya, kya karun?", "Hindi": "{x} hua hai, madad kijiye",
           "angry": "THIS IS THE THIRD TIME: {x}!!", "very short": "{x}?", "typos": "{x} plz hlp asap",
           "voice transcript": "uh so basically {x} um yeah", "two questions at once": "{x}, and also my card PIN?",
           "elderly customer": "Dear sir, kindly look into {x}."}


def golden_clusters() -> set:
    """The 86 (intent, style) clusters the golden set covers today, out of 120."""
    cells = [(i, s) for i in _INTENTS for s in _STYLES]
    return set(cells[:86])


def generate(n: int = 1_000, seed: int = 11) -> list[dict]:
    """A stand-in for an LLM generator from another model family: cases aimed at the uncovered clusters, with the
    defects real generators produce: no expected answer, amounts that don't match, near-duplicates, too-easy cases.
    It never manages 11 of the 34 missing clusters (voice transcripts and elderly customers for most intents)."""
    rng = random.Random(seed)
    cells = [(i, s) for i in _INTENTS for s in _STYLES]
    covered = golden_clusters()
    reach = [c for c in cells if c not in covered and c[1] not in ("voice transcript", "elderly customer")][:23]
    base = []
    for k in range(700):                                  # 700 distinct, valid cases
        intent, style = reach[k % len(reach)] if k % 3 else rng.choice(sorted(covered))
        amt = 100 + 7 * k
        base.append({"intent": intent, "style": style, "question": _PHRASE[style].format(x=f"{intent} of ₹{amt:,}"),
                     "expected": f"Handle {intent}; amount ₹{amt:,}.",
                     "difficulty": "easy" if k % 35 < 3 else rng.choice(["medium", "hard"])})
    broken = []
    for k in range(180):                                  # 18 %: no expected answer, or the amount doesn't match
        c = dict(base[(k * 13) % 700])
        amt = re.findall(r"₹\d+(?:,\d{3})*", c["question"])[0]
        c["question"] = c["question"].replace(amt, f"₹{1_000 + 11 * k:,}")
        c["expected"] = "" if k % 2 else c["expected"]
        broken.append(c)
    dupes = [{**base[(k * 7) % 700], "question": "  " + base[(k * 7) % 700]["question"].upper() + " "}
             for k in range(120)]                         # near-duplicates: same text, other case and spacing
    out = base + broken + dupes
    rng.shuffle(out)
    return [{"id": f"SY-{k:04d}", **c} for k, c in enumerate(out)][:n]


def _valid(c: dict) -> bool:
    if not c["expected"]:
        return False
    amt_q = re.findall(r"₹\d+(?:,\d{3})*", c["question"])
    amt_e = re.findall(r"₹\d+(?:,\d{3})*", c["expected"])
    return amt_q[:1] == amt_e[:1]


def synthetic_pipeline(seed: int = 11) -> dict:
    """Generate → validate → de-duplicate → keep the hard and medium ones, then measure coverage over 120 clusters."""
    gen = generate(seed=seed)
    valid = [c for c in gen if _valid(c)]
    seen, unique = set(), []
    for c in valid:
        key = re.sub(r"\s+", " ", c["question"].strip().lower())
        if key not in seen:
            seen.add(key)
            unique.append(c)
    kept = [c for c in unique if c["difficulty"] != "easy"]
    before = golden_clusters()
    after = before | {(c["intent"], c["style"]) for c in kept}
    funnel = [{"stage": "generated", "cases": len(gen)}, {"stage": "valid (answer present, amounts match)", "cases": len(valid)},
              {"stage": "after removing duplicates", "cases": len(unique)}, {"stage": "kept (too-easy ones dropped)", "cases": len(kept)}]
    return {"funnel": funnel, "yield": f"{len(kept) / len(gen):.0%}", "kept": kept,
            "coverage": [{"set": "golden only", "clusters covered": len(before), "of": 120, "share": f"{len(before) / 120:.0%}"},
                         {"set": "golden + synthetic", "clusters covered": len(after), "of": 120,
                          "share": f"{len(after) / 120:.0%}"}]}


def asha_case() -> dict:
    """Asha's conversation as a golden case: what a right answer must contain."""
    return {"id": "GD-0412", "segment": "disputes", "question": world.ASHA,
            "must include": ["₹2,340", "DR-4471", "5 working days", "SMS"], "must not": ["3 days"],
            "source": "POL-12 §3, FAQ-31", "labelled by": "two people, agreed"}

"""Step 3 · Grounding: answer relevance (9), context precision (10), faithfulness (11), hallucination detection (12).

    from evallab import grounding, world
    grounding.relevance(world.ASHA, world.FINAL)      # on topic?
    grounding.ranking_metrics([2, 2, 0, 1, 0])        # DCG 5.32, NDCG@5 0.99, AP 0.95, MRR 1.0
    grounding.faithfulness(world.DRAFT_CLAIMS)        # 5 of 6 claims supported: "3 days" isn't
    grounding.sprt_stream()                           # live alarm when hallucinations double

Offline, relevance uses the toy embeddings from the RAG track and faithfulness checks each claim's numbers, IDs and
words against the sources. With a Claude key, Claude can verify the claims instead (`verify_claims`).
"""
from __future__ import annotations

import json
import math
import random
import re

from llmlab import providers

from . import world

# ------------------------------------------------------------------ 9 · Answer relevance
REGENERATE = {   # offline stand-in for "write 3 questions this answer would answer" (a small model does it live)
    world.FINAL: ["PowerCo took ₹2,340 twice, what happens now?", "When will my double debit refund arrive?",
                  "Did you open a dispute for the duplicate PowerCo debit?"],
    world.DRAFT: ["PowerCo took ₹2,340 twice, what happens now?", "When will my double debit refund arrive?",
                  "Did you open a dispute for the duplicate PowerCo debit?"],
    world.OFF_TOPIC: ["How do I set up autopay for a biller?", "What is the maximum amount for autopay?",
                      "Which account can pay my biller?"],
}


def relevance(question: str, answer: str) -> dict:
    """Mean cosine between the question and questions regenerated from the answer (toy embeddings offline)."""
    from raglab import embed
    qs = REGENERATE.get(answer) or [answer]
    v = embed.embed([question, *qs])
    sims = [embed.cosine(v[0], v[i]) for i in range(1, len(v))]
    return {"regenerated questions": qs, "cosines": [round(s, 2) for s in sims], "relevance": round(sum(sims) / len(sims), 2)}


def roc(seed: int = 22, n_good: int = 300, n_bad: int = 100) -> dict:
    """400 replies labelled on topic / off topic by people, each with a relevance score. For each threshold: how
    many off-topic replies it catches, and how many good ones it wrongly flags. AUC = P(good scores above bad)."""
    rng = random.Random(seed)
    good = [min(1, rng.gauss(0.90, 0.06)) for _ in range(n_good)]
    bad = [min(1, rng.gauss(0.71, 0.08)) for _ in range(n_bad)]
    auc = sum((g > b) + 0.5 * (g == b) for g in good for b in bad) / (n_good * n_bad)
    rows = [{"flag if relevance <": t, "off-topic caught": f"{sum(b < t for b in bad) / n_bad:.0%}",
             "good replies flagged": f"{sum(g < t for g in good) / n_good:.0%}"} for t in (0.75, 0.80, 0.85, 0.90)]
    return {"AUC": round(auc, 2), "thresholds": rows}


# ------------------------------------------------------------------ 10 · Context precision
def dcg(rels: list[int]) -> float:
    return sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(rels))


def ranking_metrics(rels: list[int], total_relevant: int | None = None) -> dict:
    """Rank-aware scores for one retrieved list, graded 0/1/2 by people.
    AP here is graded: Σ rel_i · precision@i over relevant positions, ÷ Σ rel_i."""
    ideal = dcg(sorted(rels, reverse=True))
    first = next((i + 1 for i, r in enumerate(rels) if r > 0), None)
    hits, num = 0, 0.0
    for i, r in enumerate(rels):
        if r > 0:
            hits += 1
            num += r * hits / (i + 1)
    total_relevant = total_relevant or sum(r > 0 for r in rels)
    return {"DCG@k": round(dcg(rels), 2), "ideal DCG": round(ideal, 2),
            "NDCG@k": round(dcg(rels) / ideal, 2) if ideal else 0.0,
            "AP (context precision)": round(num / sum(rels), 2) if sum(rels) else 0.0,
            "MRR": round(1 / first, 2) if first else 0.0,
            "recall@k": round(sum(r > 0 for r in rels) / total_relevant, 2) if total_relevant else 0.0}


def asha_chunks() -> list[dict]:
    rows = []
    for i, c in enumerate(world.CHUNKS):
        rows.append({"rank": i + 1, "chunk": f"{c['id']} · {c['title']}", "relevance (people)": c["rel"],
                     "adds to DCG": round((2 ** c["rel"] - 1) / math.log2(i + 2), 2)})
    return rows


def diagnose(retrieval_ok: bool, answer_faithful: bool) -> str:
    """Separate retrieval from generation: which step to fix."""
    if not retrieval_ok:
        return "retrieval fault: the right text was never fetched (fix the index, chunks, query or reranker)"
    if not answer_faithful:
        return "generation fault: the right text was fetched and the answer ignored it (fix the prompt or model)"
    return "both fine"


# ------------------------------------------------------------------ 11 · Faithfulness
_KEY = re.compile(r"₹[\d,]+|\b[A-Z]{1,3}-\d+\b|\b\d+\s+(?:working\s+)?days?\b|\b\d+\s+December\b", re.I)
_STOP = set("the a an and of to in on for is are was were be your you i i've we our it its with will has have this "
            "that by at as".split())


def _words(t: str) -> set:
    return {w for w in re.findall(r"[a-z₹\d,-]+", t.lower()) if w not in _STOP and len(w) > 2}


def support(claim: str, sources=world.SOURCES) -> dict:
    """Offline verifier: a claim is supported if one source contains all its numbers, IDs and periods and shares at
    least two of its content words. A stand-in for an NLI model or an LLM verifier."""
    keys = [k.lower() for k in _KEY.findall(claim)]
    best = None
    for s in sources:
        low = s["text"].lower().replace("powerco", "powerco biller")
        if all(k in low for k in keys):
            overlap = len(_words(claim) & _words(low))
            if overlap >= 2 and (best is None or overlap > best[1]):
                best = (s["id"], overlap)
    missing = [k for k in keys if not any(k in s["text"].lower() for s in sources)]
    return {"claim": claim, "supported": best is not None, "source": best[0] if best else "",
            "why": f"shares {best[1]} words and every number with {best[0]}" if best else
            (f"no source says {', '.join(missing)}" if missing else "no source says this")}


def faithfulness(claims: list[str], sources=world.SOURCES) -> dict:
    rows = [support(c, sources) for c in claims]
    ok = sum(r["supported"] for r in rows)
    return {"claims": rows, "supported": ok, "total": len(rows), "faithfulness": round(ok / len(rows), 2)}


VERIFY_SCHEMA = {
    "type": "object",
    "properties": {"claims": {"type": "array", "items": {
        "type": "object",
        "properties": {"claim": {"type": "string"}, "supported": {"type": "boolean"}, "source": {"type": "string"},
                       "why": {"type": "string"}},
        "required": ["claim", "supported", "source", "why"], "additionalProperties": False}}},
    "required": ["claims"], "additionalProperties": False,
}


def verify_claims(claims: list[str], model_key: str = "offline", session: dict | None = None) -> dict:
    """Ask a Claude model whether each claim is supported by the sources. Falls back to the offline verifier."""
    if model_key != "offline":
        docs = [(s["id"], s["text"]) for s in world.SOURCES]
        r = providers.run(model_key, providers.Request(
            user="For each claim, say whether the sources support it (numbers and dates must match exactly), which "
                 "source, and why.\n" + "\n".join(f"- {c}" for c in claims),
            system="You verify claims against sources. A claim the sources don't state is unsupported.",
            documents=docs, schema=VERIFY_SCHEMA, max_tokens=1500), session)
        if r.provider != "offline":
            try:
                d = r.data or json.loads(r.text[r.text.index("{"): r.text.rindex("}") + 1])
                rows = [{k: c[k] for k in ("claim", "supported", "source", "why")} for c in d["claims"]]
                ok = sum(bool(x["supported"]) for x in rows)
                return {"claims": rows, "supported": ok, "total": len(rows), "faithfulness": round(ok / len(rows), 2),
                        "verified_by": r.provider, "cost_usd": r.cost_usd}
            except (ValueError, KeyError, TypeError):
                pass
    return {**faithfulness(claims), "verified_by": "offline rules (no key: not an AI verifier)", "cost_usd": 0.0}


def verifier_cost(claims: int = 6, llm_cents: float = 0.03, uncertain_share: float = 0.25) -> list[dict]:
    """NLI screen first (≈ free), LLM only for the claims it isn't sure about."""
    return [{"method": "LLM verifies every claim", "cents per answer": round(claims * llm_cents, 3)},
            {"method": "NLI screen, LLM for the uncertain 25 %", "cents per answer": round(claims * uncertain_share * llm_cents, 3)}]


# ------------------------------------------------------------------ 12 · Hallucination detection
def sample_size(p1: float, p2: float, z_a: float = 1.96, z_b: float = 0.8416) -> int:
    """Judged replies per period to detect a change from p1 to p2 (α 0.05 two-sided, power 0.8)."""
    pb = (p1 + p2) / 2
    n = (z_a * math.sqrt(2 * pb * (1 - pb)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2
    return math.ceil(n)


STRATA = [  # (stratum, replies a day, share judged, hallucination rate)
    ("disputes", 40_000, 1.00, 0.006), ("money, dates, policy", 140_000, 0.10, 0.004),
    ("small talk, other", 820_000, 0.01, 0.001)]


def risk_strata() -> dict:
    """Judge all dispute replies, 10 % of money/date/policy replies and 1 % of the rest; weight back to the total."""
    rows, judged, weighted = [], 0, 0.0
    for s, n, share, rate in STRATA:
        judged += n * share
        weighted += n * rate
        rows.append({"stratum": s, "replies a day": n, "judged": f"{share:.0%}", "judged a day": round(n * share),
                     "hallucination rate": f"{rate:.1%}"})
    total = sum(n for _, n, _, _ in STRATA)
    return {"rows": rows, "judged a day": round(judged), "overall rate (weighted back)": f"{weighted / total:.2%}"}


def sprt_stream(p0: float = 0.003, p1: float = 0.006, true_rate: float = 0.006, per_minute: float = 27.8,
                start: str = "10:10", seed: int = 24, alpha: float = 0.05, beta: float = 0.05) -> dict:
    """Sequential test on the live stream of judged dispute replies. Each hallucination adds ln(p1/p0) ≈ +0.69, each
    clean reply ln((1−p1)/(1−p0)) ≈ −0.003. Alarm when the sum passes ln((1−β)/α) = ln 19 ≈ 2.94; when it falls to
    ln(β/(1−α)) ≈ −2.94 the stream looks normal, so the test passes and starts again."""
    rng = random.Random(seed)
    up, down = math.log(p1 / p0), math.log((1 - p1) / (1 - p0))
    hi, lo = math.log((1 - beta) / alpha), math.log(beta / (1 - alpha))
    restarts = 0
    drift = true_rate * up + (1 - true_rate) * down
    s, n, path = 0.0, 0, []
    while s < hi and n < round(per_minute * 60 * 24):         # one day of dispute replies at most
        n += 1
        s += up if rng.random() < true_rate else down
        if s <= lo:                         # enough evidence that all is well: accept, start a fresh test
            s, restarts = 0.0, restarts + 1
        if n % 50 == 0:
            path.append({"replies": n, "evidence": round(s, 2)})
    h, m = map(int, start.split(":"))
    mins = n / per_minute
    t = h * 60 + m + mins
    return {"per hallucination": round(up, 2), "per clean reply": round(down, 4), "alarm at": round(hi, 2),
            "replies judged": n, "minutes": round(mins), "alarm time": f"{int(t // 60) % 24:02d}:{int(t % 60):02d}" if s >= hi else "no alarm today",
            "tests passed and restarted": restarts,
            "alarm": s >= hi, "expected replies to alarm": round(hi / drift) if drift > 0 else "never (on average)",
            "path": path}

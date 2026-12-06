"""Lab 0 · From Agents to evals: you built the assistant; now prove it works, and keep proving it.

    from evallab import bridge
    bridge.eyeball()          # ten conversations read by hand vs 200 counted: how sure can you be?
    bridge.journey()          # Asha's "3 days" draft, caught at every step of this track
    bridge.eval_share()       # what evaluating costs next to answering
"""
from __future__ import annotations

from . import testset

WHAT_CHANGES = [
    {"in the earlier tracks you": "picked a model on a small test set (LLM Lab 1)",
     "now you": "build the test set itself from real failures, and weight it by traffic", "lab": 1},
    {"in the earlier tracks you": "checked an answer against the article with an AI grader (LLM Lab 6)",
     "now you": "write the rubric, calibrate the judge against people and correct its numbers", "lab": 2},
    {"in the earlier tracks you": "measured recall@k and nDCG on a fixed question set (RAG Lab 7)",
     "now you": "score every judged reply live: relevance, ranking and claim-level faithfulness", "lab": 3},
    {"in the earlier tracks you": "ran the agent's eval ladder on 200 tasks (Agents Lab 9)",
     "now you": "grade tool calls, whole trajectories, conversations and sessions days apart", "lab": 4},
    {"in the earlier tracks you": "compared two numbers and picked the bigger one",
     "now you": "ask whether the difference is real, or noise, an outage or an unreviewed edit", "lab": 5},
    {"in the earlier tracks you": "logged the agent's thoughts (Agents Lab 4)",
     "now you": "record every request as a trace any tool can read, and look at it in a platform", "lab": 6},
    {"in the earlier tracks you": "sized cost and latency on paper (System Design)",
     "now you": "measure them per request, per intent and per resolved conversation", "lab": 7},
    {"in the earlier tracks you": "decided offline",
     "now you": "prove it with real customers: A/B tests, interleaving, bandits", "lab": 8},
    {"in the earlier tracks you": "shipped and moved on",
     "now you": "watch for feedback, changing questions and a model that changes under you", "lab": 9},
]


def eyeball(read: int = 10, failures_seen: int = 1, counted: int = 200, failures_counted: int = 31) -> list[dict]:
    """'I read ten conversations and they looked fine' vs counting 200: the same rate, very different certainty."""
    a = testset.wilson(failures_seen, read)
    b = testset.wilson(failures_counted, counted)
    return [{"": f"read {read} by hand", "wrong refund time": f"{failures_seen} of {read}",
             "rate": f"{a['rate']:.0%}", "95 % interval": f"{a['low']:.0%} – {a['high']:.0%}"},
            {"": f"count {counted} (Lab 1)", "wrong refund time": f"{failures_counted} of {counted}",
             "rate": f"{b['rate']:.1%}", "95 % interval": f"{b['low']:.1%} – {b['high']:.1%}"}]


def journey() -> list[dict]:
    """Asha's "3 days" draft travels the whole loop: each lab catches it a different way."""
    return [
        {"lab": 1, "step": "Test set", "what catches it": "a cluster of refund-timing notes (2) → labelled fails (26) → "
                                                          "GD-0412 in golden v7 (1)"},
        {"lab": 2, "step": "Score", "what catches it": "the gating policy criterion (21) and a 3-judge jury (4) fail it"},
        {"lab": 3, "step": "Grounding", "what catches it": "faithfulness 5 of 6 claims: no source says \"3 days\" (9)"},
        {"lab": 4, "step": "Agents", "what catches it": "turn 4 of the conversation drops the amount and the period (7)"},
        {"lab": 5, "step": "Run reliably", "what catches it": "CI blocks PR 4412 (6); on 3 Dec a console edit is caught "
                                                              "by the manifest hash (27)"},
        {"lab": 6, "step": "Trace", "what catches it": "the trace shows which prompt version and manifest answered (13)"},
        {"lab": 7, "step": "Cost & speed", "what catches it": "the fix must still cost ≈ 4¢ and answer within P95"},
        {"lab": 8, "step": "Experiment", "what catches it": "the A/B test shows v13 resolves more disputes (11)"},
        {"lab": 9, "step": "Monitor", "what catches it": "the dispute SPRT alarms (10); 40 autopay cases join the set (32)"},
    ]


def eval_share(replies_a_day: int = 1_000_000, cents_per_reply: float = 1.9, eval_month: float = 16_300) -> dict:
    """Evaluation is a small share of what answering costs: about 3 %."""
    answer_month = replies_a_day * cents_per_reply / 100 * 30
    return {"answering, $ a month": round(answer_month, -3), "evaluating, $ a month": eval_month,
            "evaluating as a share": f"{eval_month / answer_month:.1%}",
            "Asha's conversation": "≈ 13¢ to answer, ≈ 0.3¢ to evaluate"}

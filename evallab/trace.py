"""Step 6 · Trace: tracing (21), OpenTelemetry for LLMs (22), Langfuse (23), Opik (24).

    from evallab import trace
    spans = trace.asha_trace()          # Asha's reply as connected spans, with OpenTelemetry gen_ai attributes
    trace.waterfall_html(spans)         # where the 9.1 seconds went
    trace.tail_sampling()               # keep errors, slow and low-scoring traces, plus 2 % random
    trace.cardinality()                 # 480 metric series, or 576 million with a user label

The spans are built in-process in OpenTelemetry's shape (names, parent IDs, gen_ai.* attributes); nothing is sent
anywhere. The Langfuse, Opik and OpenTelemetry snippets show the real libraries' public APIs; check the docs of the
version you install.
"""
from __future__ import annotations

import hashlib
import html
import random

from . import world

MODEL = "assistant-model-2026-10-01"     # a pinned, dated model version (illustrative name)


def _id(*parts) -> str:
    return hashlib.md5("/".join(map(str, parts)).encode()).hexdigest()[:16]


def asha_trace(version: str = "v13") -> list[dict]:
    """Asha's reply as one trace: a root span and its children, start/end in ms from the message arriving."""
    tid = _id("trace", version) + _id("trace2", version)        # 32 hex characters, as in OpenTelemetry
    plan = [  # name, kind, parent, start, duration, attributes
        ("chat turn", "SERVER", None, 0, 9_100, {"customer.segment": "retail", "prompt.version": version,
                                                 "prompt.manifest": "f630…365", "intent": "duplicate debit"}),
        ("classify intent", "INTERNAL", "chat turn", 20, 180, {"intent": "duplicate debit", "confidence": 0.94}),
        ("retrieve policy", "CLIENT", "chat turn", 210, 260, {"retrieval.top_k": 5, "retrieval.ndcg@5": 0.99}),
        ("rerank", "INTERNAL", "retrieve policy", 330, 140, {"reranker": "cross-encoder"}),
        ("chat " + MODEL, "CLIENT", "chat turn", 480, 2_600, {
            "gen_ai.operation.name": "chat", "gen_ai.system": "anthropic", "gen_ai.request.model": MODEL,
            "gen_ai.usage.input_tokens": 9_000, "gen_ai.usage.output_tokens": 300,
            "gen_ai.usage.cache_read_input_tokens": 7_200, "step": "plan the tool calls"}),
        ("tool find_customer", "CLIENT", "chat turn", 3_090, 210, {"tool.name": "find_customer", "status": "ok"}),
        ("tool list_txns", "CLIENT", "chat turn", 3_310, 380, {"tool.name": "list_txns", "status": "error",
                                                              "error.type": "date format: 02/12/2026"}),
        ("tool list_txns (retry)", "CLIENT", "chat turn", 3_700, 420, {"tool.name": "list_txns", "status": "ok",
                                                                      "retry": 1}),
        ("tool open_dispute", "CLIENT", "chat turn", 4_130, 690, {"tool.name": "open_dispute", "status": "ok",
                                                                 "dispute.id": world.DISPUTE_ID}),
        ("tool send_sms", "CLIENT", "chat turn", 4_830, 400, {"tool.name": "send_sms", "status": "ok"}),
        ("chat " + MODEL + " (reply)", "CLIENT", "chat turn", 5_240, 3_600, {
            "gen_ai.operation.name": "chat", "gen_ai.system": "anthropic", "gen_ai.request.model": MODEL,
            "gen_ai.usage.input_tokens": 12_000, "gen_ai.usage.output_tokens": 500,
            "gen_ai.usage.cache_read_input_tokens": 9_600, "step": "write the reply"}),
        ("eval: faithfulness", "INTERNAL", "chat turn", 8_860, 220, {"eval.score": 1.0, "eval.judge": "judge v3",
                                                                    "eval.sampled": "dispute stratum (100 %)"}),
    ]
    ids = {name: _id(tid, name) for name, *_ in plan}
    return [{"trace_id": tid, "span_id": ids[n], "parent_id": ids[p] if p else None, "name": n, "kind": k,
             "start_ms": s, "end_ms": s + d, "duration_ms": d, "attributes": a} for n, k, p, s, d, a in plan]


def breakdown(spans=None) -> list[dict]:
    """Where the time went: the model, the tools, and everything else."""
    spans = spans or asha_trace()
    root = next(s for s in spans if s["parent_id"] is None)
    model = sum(s["duration_ms"] for s in spans if s["attributes"].get("gen_ai.operation.name"))
    tools = sum(s["duration_ms"] for s in spans if s["name"].startswith("tool"))
    other = root["duration_ms"] - model - tools
    return [{"part": "model calls", "seconds": round(model / 1000, 1)}, {"part": "tool calls", "seconds": round(tools / 1000, 1)},
            {"part": "everything else (intent, search, eval, gaps)", "seconds": round(other / 1000, 1)},
            {"part": "total", "seconds": round(root["duration_ms"] / 1000, 1)}]


def waterfall_html(spans=None, width: int = 620) -> str:
    """A trace viewer in miniature: one bar per span, offset by start time."""
    spans = spans or asha_trace()
    total = max(s["end_ms"] for s in spans)
    rows = []
    for s in spans:
        depth = 0 if s["parent_id"] is None else 1 + (s["name"] == "rerank")
        err = s["attributes"].get("status") == "error"
        col = "#dc2626" if err else "#7c3aed" if s["attributes"].get("gen_ai.operation.name") else \
            "#2563eb" if s["name"].startswith("tool") else "#6b7280"
        left, w = s["start_ms"] / total * width, max(2, s["duration_ms"] / total * width)
        rows.append(f'<div style="display:flex;align-items:center;font:12px system-ui;margin:2px 0">'
                    f'<div style="width:230px;padding-left:{depth * 12}px;white-space:nowrap;overflow:hidden">'
                    f'{html.escape(s["name"])}</div><div style="position:relative;width:{width}px;height:14px;'
                    f'background:#f3f4f6"><div style="position:absolute;left:{left:.0f}px;width:{w:.0f}px;height:14px;'
                    f'background:{col}"></div></div><div style="width:70px;text-align:right">{s["duration_ms"]:,} ms'
                    f'</div></div>')
    return "<div>" + "".join(rows) + "</div>"


# ------------------------------------------------------------------ 21 · Tracing at scale
def span_volume(spans_a_day: int = 14_000_000, peak_factor: float = 3.33, kb_per_span: float = 2.0,
                keep: float = 0.12) -> dict:
    avg = spans_a_day / 86_400
    return {"spans a day": f"{spans_a_day:,}", "per second (average)": round(avg), "per second (peak)": round(avg * peak_factor, -1),
            "GB a day if all kept": round(spans_a_day * kb_per_span / 1e6, 1),
            f"GB a day keeping {keep:.0%}": round(spans_a_day * kb_per_span * keep / 1e6, 1)}


def tail_sampling(traces: int = 20_000, random_share: float = 0.02, seed: int = 13) -> dict:
    """Decide after the trace ends: keep every error, every slow trace (over 8 s), every low judge score, and 2 %
    of the rest at random. The random ones get weight 50, so averages over kept traces can still be corrected."""
    rng = random.Random(seed)
    kept, weights, lat_all, lat_kept_naive = [], [], [], []
    for _ in range(traces):
        lat = rng.lognormvariate(1.25, 0.45)
        err = rng.random() < 0.015
        low = rng.random() < 0.04
        lat_all.append(lat)
        reason = "error" if err else "slow" if lat > 8 else "low score" if low else \
            "random" if rng.random() < random_share else None
        if reason:
            kept.append(reason)
            w = 1 / random_share if reason == "random" else 1
            weights.append((lat, w))
            lat_kept_naive.append(lat)
    by = {r: kept.count(r) for r in ("error", "slow", "low score", "random")}
    # correcting: the interesting traces are all kept (weight 1); the plain ones stand for 50 each
    corrected = sum(l * w for l, w in weights) / sum(w for _, w in weights)
    return {"traces": traces, "kept": len(kept), "kept share": f"{len(kept) / traces:.0%}", "kept because": by,
            "mean latency, all traces (s)": round(sum(lat_all) / traces, 2),
            "mean latency, kept traces as they are (s)": round(sum(lat_kept_naive) / len(kept), 2),
            "mean latency, kept traces weighted (s)": round(corrected, 2)}


# ------------------------------------------------------------------ 22 · OpenTelemetry for LLMs
def otel_json(spans=None) -> list[dict]:
    """The spans as an OpenTelemetry exporter would see them (trimmed): any OTel-aware tool can read this."""
    spans = spans or asha_trace()
    return [{"traceId": s["trace_id"], "spanId": s["span_id"], "parentSpanId": s["parent_id"] or "", "name": s["name"],
             "kind": f"SPAN_KIND_{s['kind']}", "startTimeUnixNano": s["start_ms"] * 1_000_000,
             "endTimeUnixNano": s["end_ms"] * 1_000_000,
             "attributes": [{"key": k, "value": v} for k, v in s["attributes"].items()]} for s in spans]


def gen_ai_attributes(spans=None) -> list[dict]:
    """The model-call spans' gen_ai.* attributes, plus the total for the reply (what Lab 7 prices)."""
    spans = spans or asha_trace()
    rows = [{"span": s["name"], **{k: v for k, v in s["attributes"].items() if k.startswith("gen_ai.usage")}}
            for s in spans if s["attributes"].get("gen_ai.operation.name")]
    rows.append({"span": "total for the reply", **{k: sum(r[k] for r in rows) for k in rows[0] if k != "span"}})
    return rows


def cardinality(labels: dict | None = None) -> dict:
    """Metric series = product of each label's distinct values. Fine for a few labels; a user ID label explodes it."""
    labels = labels or {"model": 3, "intent": 40, "outcome": 4}
    n = 1
    for v in labels.values():
        n *= v
    return {"labels": ", ".join(f"{k} ({v:,})" for k, v in labels.items()), "series": f"{n:,}",
            "ok": n <= 10_000}


# ------------------------------------------------------------------ 23 · Langfuse · 24 · Opik
def langfuse_storage(traces_a_day: int = 100_000, observations_per_trace: int = 14, kb: float = 3.0,
                     compression: float = 6.0, days: int = 90) -> dict:
    obs = traces_a_day * observations_per_trace
    raw = obs * kb / 1e6
    return {"observations a day": f"{obs:,}", "GB raw a day": round(raw, 1), "GB stored a day": round(raw / compression, 1),
            f"GB after {days} days": round(raw / compression * days)}


def opik_online(replies: int = 1_000_000, share: float = 0.02, cents: float = 0.24, experiment_cases: int = 500) -> dict:
    judged = replies * share
    return {"online rule": f"judge {share:.0%} of replies", "judged a day": f"{judged:,.0f}",
            "$ a day": round(judged * cents / 100), f"one experiment ({experiment_cases} cases)":
            f"${experiment_cases * cents / 100:.2f}"}


PLATFORMS = [
    {"": "what it is", "Langfuse": "open-source LLM engineering platform", "Opik": "open-source eval and tracing platform"},
    {"": "traces", "Langfuse": "yes, OpenTelemetry-based", "Opik": "yes, OpenTelemetry ingestion too"},
    {"": "scores on traces", "Langfuse": "yes (API, UI, LLM-as-judge evaluators)", "Opik": "yes, built-in judge metrics"},
    {"": "prompts and datasets", "Langfuse": "prompt management, datasets, experiments", "Opik": "datasets, experiments, prompt library"},
    {"": "self-host", "Langfuse": "yes", "Opik": "yes"},
    {"": "ExampleBank's choice", "Langfuse": "self-hosted: the team's daily trace viewer",
     "Opik": "trial on a 10 % fan-out of traces"},
]

OTEL_CODE = '''from opentelemetry import trace

tracer = trace.get_tracer("examplebank.assistant")

with tracer.start_as_current_span("chat turn") as turn:
    turn.set_attribute("prompt.version", "v13")
    with tracer.start_as_current_span("chat assistant-model") as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", "assistant-model-2026-10-01")
        reply = call_model(messages)                       # your model call
        span.set_attribute("gen_ai.usage.input_tokens", reply.usage.input_tokens)
        span.set_attribute("gen_ai.usage.output_tokens", reply.usage.output_tokens)'''

LANGFUSE_CODE = '''from langfuse import get_client, observe

@observe()                                   # every call becomes a trace; nested calls become child spans
def answer(message: str) -> str:
    ...

langfuse = get_client()
langfuse.create_score(trace_id=trace_id, name="faithfulness", value=1.0)   # attach the judge's score'''

OPIK_CODE = '''from opik import track
from opik.evaluation import evaluate
from opik.evaluation.metrics import Hallucination

@track                                       # trace every call
def answer(message: str) -> str:
    ...

evaluate(dataset=golden_v7, task=lambda item: {"output": answer(item["input"])},
         scoring_metrics=[Hallucination()])     # a built-in LLM-judge metric'''

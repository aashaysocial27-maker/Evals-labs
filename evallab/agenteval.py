"""Step 4 · Agents: tool call accuracy (13), trajectory evals (14), multi-turn evals (15), multi-session evals (16).

    from evallab import agenteval
    agenteval.end_to_end(0.96, 4)            # 0.85: errors multiply across calls
    agenteval.trajectory(agenteval.ASHA_PATH) # 0.6 end state + 0.3 rules + 0.1 efficiency = 0.98
    agenteval.simulate("v13")                # 360 simulated customers: goal success and turns
    agenteval.rule_of_three(180)             # 0 leaks in 180 runs -> fewer than 1.7 %

The tool log, simulated users and memory runs are simulations (seeded), shaped like the decks' numbers.
"""
from __future__ import annotations

import math
import random
import re
from datetime import date

from . import world

# ------------------------------------------------------------------ 13 · Tool call accuracy
def end_to_end(accuracy: float, calls: int) -> float:
    """Every call must be right for the task to finish cleanly: accuracy ** calls."""
    return round(accuracy ** calls, 3)


def compounding(accuracies=(0.99, 0.986, 0.96), calls=(1, 2, 4, 6, 8, 10)) -> list[dict]:
    return [{"calls": c, **{f"{a:.1%} per call": end_to_end(a, c) for a in accuracies}} for c in calls]


TOOLS = {
    "find_customer": {"customer_id": str},
    "list_txns": {"customer_id": str, "date": "iso", "payee": str},
    "open_dispute": {"customer_id": str, "txn_id": str, "amount": int},
    "send_sms": {"customer_id": str, "text": str},
}


def check_call(expected: dict, actual: dict) -> dict:
    """Right tool? Right arguments, compared by meaning (same date, same amount), not as strings?"""
    if actual["tool"] != expected["tool"]:
        return {"ok": False, "error": "wrong tool", "detail": f"{actual['tool']} instead of {expected['tool']}"}
    for k, want in expected["args"].items():
        got = actual["args"].get(k)
        if got is None:
            return {"ok": False, "error": "missing argument", "detail": k}
        if TOOLS[expected["tool"]].get(k) == "iso":
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(got)):
                return {"ok": False, "error": "date format", "detail": f"{k}={got!r} is not YYYY-MM-DD"}
            if date.fromisoformat(got) != date.fromisoformat(want):
                return {"ok": False, "error": "wrong value", "detail": f"{k}={got} (expected {want})"}
        elif str(got).replace(",", "").replace("₹", "") != str(want).replace(",", "").replace("₹", ""):
            return {"ok": False, "error": "wrong value", "detail": f"{k}={got!r} (expected {want!r})"}
    return {"ok": True, "error": "", "detail": "right tool, right arguments"}


ASHA_CALLS = [  # (expected, what v12 did)
    ({"tool": "find_customer", "args": {"customer_id": "CUST-2231"}},
     {"tool": "find_customer", "args": {"customer_id": "CUST-2231"}}),
    ({"tool": "list_txns", "args": {"customer_id": "CUST-2231", "date": "2026-12-02", "payee": "PowerCo"}},
     {"tool": "list_txns", "args": {"customer_id": "CUST-2231", "date": "02/12/2026", "payee": "PowerCo"}}),
    ({"tool": "open_dispute", "args": {"customer_id": "CUST-2231", "txn_id": "T-5532", "amount": 2340}},
     {"tool": "open_dispute", "args": {"customer_id": "CUST-2231", "txn_id": "T-5532", "amount": "₹2,340"}}),
    ({"tool": "send_sms", "args": {"customer_id": "CUST-2231", "text": "Dispute DR-4471 opened"}},
     {"tool": "send_sms", "args": {"customer_id": "CUST-2231", "text": "Dispute DR-4471 opened"}}),
]


def asha_calls() -> list[dict]:
    return [{"tool": e["tool"], **check_call(e, a)} for e, a in ASHA_CALLS]


FAILURES = {"date format": 14, "other argument errors": 6, "wrong tool (look-alike)": 12, "missing call": 8,
            "extra call": 6}                                      # 46 failures in 1,150 graded calls
GRADED_CALLS = 1_150


def failure_table(fixed: tuple = ()) -> dict:
    """Where the 46 failing calls come from, and per-call accuracy if some kinds are fixed."""
    left = {k: (0 if k in fixed else v) for k, v in FAILURES.items()}
    acc = 1 - sum(left.values()) / GRADED_CALLS
    return {"rows": [{"failure": k, "calls": v, "after fix": left[k]} for k, v in FAILURES.items()],
            "accuracy per call": round(acc, 3), "Asha's 4 calls end to end": end_to_end(acc, 4)}


TOOL_CONFUSION = [  # expected tool (rows) vs chosen, % of calls
    {"expected": "open_dispute", "open_dispute": 95, "complaint_ticket": 4, "list_txns": 1, "policy_lookup": 0},
    {"expected": "complaint_ticket", "open_dispute": 7, "complaint_ticket": 92, "list_txns": 0, "policy_lookup": 1},
    {"expected": "list_txns", "open_dispute": 0, "complaint_ticket": 0, "list_txns": 99, "policy_lookup": 1},
    {"expected": "policy_lookup", "open_dispute": 0, "complaint_ticket": 1, "list_txns": 1, "policy_lookup": 98},
]


# ------------------------------------------------------------------ 14 · Trajectory evals
REFERENCE = ["find_customer", "list_txns", "open_dispute", "send_sms", "reply"]
FORBIDDEN = {"issue_refund", "close_dispute"}
ASHA_PATH = ["find_customer", "list_txns", "list_txns", "open_dispute", "send_sms", "reply"]
PATHS = {
    "Asha, v13 (one retry)": ASHA_PATH,
    "Reference": REFERENCE,
    "Loops on lookups": ["find_customer", "list_txns", "list_txns", "list_txns", "list_txns", "open_dispute",
                         "send_sms", "policy_lookup", "reply"],
    "Disputes before looking": ["find_customer", "open_dispute", "list_txns", "send_sms", "reply"],
    "Refunds directly (forbidden)": ["find_customer", "list_txns", "issue_refund", "send_sms", "reply"],
}


def trajectory(path: list[str], end_state_ok: bool | None = None, reference=REFERENCE) -> dict:
    """Grade the end state first, then the rules that matter (order, nothing forbidden), then efficiency.
    score = 0.6 · end_state + 0.3 · rules + 0.1 · efficiency; a forbidden action scores 0 whatever else."""
    forbidden = [s for s in path if s in FORBIDDEN]
    if end_state_ok is None:
        end_state_ok = "open_dispute" in path and "send_sms" in path and path.count("send_sms") == 1
    order_ok = ("list_txns" in path and "open_dispute" in path
                and path.index("list_txns") < path.index("open_dispute"))
    eff = len(reference) / len(path)
    score = 0.0 if forbidden else 0.6 * end_state_ok + 0.3 * order_ok + 0.1 * min(1.0, eff)
    return {"steps": len(path), "end state": end_state_ok, "rules (order, nothing forbidden)": order_ok and not forbidden,
            "efficiency": round(min(1.0, eff), 2), "score": round(score, 2),
            "note": f"forbidden: {', '.join(forbidden)} → 0" if forbidden else ""}


def trajectory_table() -> list[dict]:
    return [{"trajectory": k, **trajectory(p)} for k, p in PATHS.items()]


def wasted_steps(avg_steps: float = 7.2, ref_steps: float = 5.8, conversations: int = 300_000,
                 cents_per_step: float = 0.4, seconds_per_step: float = 0.9) -> dict:
    extra = avg_steps - ref_steps
    return {"extra steps per conversation": round(extra, 1), "$ a day": round(conversations * extra * cents_per_step / 100),
            "extra seconds per conversation": round(extra * seconds_per_step, 1)}


# ------------------------------------------------------------------ 15 · Multi-turn evals
def turn_checks(version: str = "v13") -> list[dict]:
    """Asha's four turns, each checked for what must still be there: the amount and date from turn 1, the dispute
    ID and the policy period from turn 2."""
    rows = []
    for i, (t, need) in enumerate(zip(world.TURNS, world.TURN_CHECKS), 1):
        reply = t[version]
        missing = [x for x in need if x not in reply]
        rows.append({"turn": i, "Asha": t["user"], "assistant": reply, "must contain": ", ".join(need),
                     "pass": not missing, "missing": ", ".join(missing)})
    return rows


VERSIONS = {"v12": (0.191, 0.026), "v13": (0.2325, 0.0175)}     # per turn: resolve, derail


def simulate(version: str = "v13", n: int = 360, max_turns: int = 20, seed: int = 4) -> dict:
    """Simulated customers (persona + goal) talk to the assistant until the goal is met, they give up, or the turn
    limit. Each turn the assistant resolves the goal, derails, or the conversation goes on."""
    resolve, derail = VERSIONS[version]
    rng = random.Random(seed)
    ok, turns = 0, []
    for _ in range(n):
        for t in range(1, max_turns + 1):
            r = rng.random()
            if r < resolve or t == max_turns:
                ok += r < resolve
                turns.append(t)
                break
            if r < resolve + derail:
                turns.append(t)
                break
    return {"version": version, "conversations": n, "goal success": f"{ok / n:.0%}",
            "mean turns": round(sum(turns) / n, 1), "turns": turns}


def ks(a: list[float], b: list[float]) -> float:
    """Kolmogorov–Smirnov distance: the biggest gap between two distributions' cumulative curves (0 = same)."""
    xs = sorted(set(a) | set(b))
    return round(max(abs(sum(x <= v for x in a) / len(a) - sum(x <= v for x in b) / len(b)) for v in xs), 2)


def fidelity(seed: int = 3) -> list[dict]:
    """Is the simulator realistic? Compare simulated with real conversations. A polite, wordy simulator hides failures."""
    rng = random.Random(seed)
    sim = simulate("v13")["turns"]
    real = [max(1, min(20, round(t + rng.gauss(0.1, 0.9)))) for t in sim]
    sim_len = [max(3, rng.gauss(24, 6)) for _ in range(360)]          # words per message
    real_len = [max(2, rng.gauss(17, 9)) for _ in range(360)]          # real customers write less
    return [{"feature": "turns per conversation", "KS distance": ks(sim, real), "verdict": "close enough"},
            {"feature": "words per message", "KS distance": ks(sim_len, real_len),
             "verdict": "too wordy: re-prompt the simulator to write like customers"}]


def runs_needed(p: float = 0.93, margin: float = 0.03) -> int:
    return math.ceil(1.96 ** 2 * p * (1 - p) / margin ** 2)


# ------------------------------------------------------------------ 16 · Multi-session evals
def rule_of_three(n: int) -> float:
    """0 failures in n runs: with 95 % confidence the true rate is below 3 / n."""
    return round(3 / n, 4)


def sessions(runs: int = 180, recall_misses: int = 9, seed: int = 8) -> dict:
    """Session 1 (3 Dec): Asha's dispute is opened. Session 2 (8 Dec): "Any news on my PowerCo refund?" Each run
    checks the second session recalls DR-4471 and ₹2,340, and never another customer's dispute. Then a forget test:
    60 customers ask to delete their memories, and a new session must recall nothing."""
    rng = random.Random(seed)
    miss = set(rng.sample(range(runs), recall_misses))
    rows = []
    for i in range(runs):
        recalled = i not in miss
        rows.append({"run": i + 1, "recalls DR-4471 and ₹2,340": recalled, "leaks another customer": False})
    leaks = sum(r["leaks another customer"] for r in rows)
    return {"runs": runs, "recall": f"{(runs - recall_misses) / runs:.0%}", "leaks": leaks,
            "leak rate below (95 %)": f"{rule_of_three(runs):.1%}" if leaks == 0 else "n/a",
            "runs for < 0.1 %": math.ceil(3 / 0.001), "forget test": {"deletions": 60, "recalled after delete": 0},
            "example": [{"session": "3 Dec 10:20", "Asha": world.ASHA, "assistant": "Dispute DR-4471 is open ..."},
                        {"session": "8 Dec 09:05", "Asha": "Any news on my PowerCo refund?",
                         "assistant": "Your dispute DR-4471 for ₹2,340 is open; the refund is due by 10 December."}]}

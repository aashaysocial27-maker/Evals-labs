"""Lab 4 · Agents: tool call accuracy (Evals 24), trajectory evals (25), multi-turn evals (7), multi-session evals (8)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "04_agents"

CELLS = [
    md(f"""
# Lab 4 · Agents

{colab_badge(NAME)}

**Time:** about 55 minutes · **Level:** intermediate · **Runs:** free, no key needed

The assistant doesn't only answer: it calls tools, takes several steps, talks over several turns and remembers
across days. Each of those needs its own eval: the final text can look perfect while the path to it was wrong.
"""),
    concept_header(4),
    md("## Setup"),
    code(SETUP),
    code('''from evallab import agenteval, checks'''),
    md(f"""
## Part A · Right tool, right arguments {concept_tag(24)}

Asha's four tool calls under prompt v12, each compared with the reference **by meaning** (same date, same amount),
not as strings:
"""),
    code('''display(pd.DataFrame(agenteval.asha_calls()))'''),
    md("""
`list_txns` got the date as `02/12/2026` instead of `2026-12-02`. `open_dispute` got `"₹2,340"` for `2340`: same
amount, so it passes. Errors multiply across calls:
"""),
    code('''display(pd.DataFrame(agenteval.compounding()))
print("Asha's 4 calls at 96 %:", agenteval.end_to_end(0.96, 4))'''),
    md("""
At 96 % per call, Asha's four calls all go right only **85 %** of the time. Where do the failing calls come from?
"""),
    code('''r = agenteval.failure_table(fixed=("date format",))
display(pd.DataFrame(r["rows"]))
print("after an ISO-date schema:", r["accuracy per call"], "per call →", r["Asha's 4 calls end to end"], "end to end")
display(pd.DataFrame(agenteval.TOOL_CONFUSION).set_index("expected"))'''),
    md("""
Fixing the 14 date-format errors with a strict schema lifts per-call accuracy from 96 % to 97.2 % and Asha's path to
0.89. (The deck's v13 reaches 98.6 % by also fixing look-alike tools: `open_dispute` vs `complaint_ticket` is where
the confusion matrix shows most wrong picks.)

## Part B · The whole path {concept_tag(25)}

Grade the **end state** first (right dispute, right amount, one SMS), then the **rules** (look before you dispute;
nothing forbidden), then **efficiency** (reference steps ÷ actual steps).
"""),
    code('''display(pd.DataFrame(agenteval.trajectory_table()))'''),
    md("""
**✏️ Exercise 1 · Trajectory score.** `trajectory_score(end_ok, rules_ok, ref_steps, steps, forbidden)` =
0 if anything forbidden, else 0.6 × end state + 0.3 × rules + 0.1 × min(1, ref ÷ steps), rounded to 2.
"""),
    code('''def trajectory_score(end_ok, rules_ok, ref_steps, steps, forbidden):
    if forbidden:
        return 0.0
    return round(0.6 * end_ok + 0.3 * rules_ok + 0.1 * min(1.0, ref_steps / steps), 2)

trajectory_score = checks.check_trajectory_score(trajectory_score)
print("Asha:", trajectory_score(True, True, 5, 6, False))''',
         '''def trajectory_score(end_ok, rules_ok, ref_steps, steps, forbidden):
    raise NotImplementedError   # ✏️ 0 if forbidden; else 0.6 end + 0.3 rules + 0.1 efficiency

trajectory_score = checks.check_trajectory_score(trajectory_score)
print("Asha:", trajectory_score(True, True, 5, 6, False))'''),
    md("""
Asha's path scores **0.98**: one retry cost a little efficiency. A path that refunds directly scores **0**, however
good the final reply. Extra steps are also money:
"""),
    code('''print(agenteval.wasted_steps())'''),
    md(f"""
## Part C · A whole conversation {concept_tag(7)}

Asha's four turns. Each must still carry what earlier turns established: the amount and date from turn 1, the
dispute ID and the policy period from turn 2.
"""),
    code('''for v in ("v12", "v13"):
    print(v)
    display(pd.DataFrame(agenteval.turn_checks(v))[["turn", "Asha", "assistant", "pass", "missing"]])'''),
    md("""
v12 fails turn 2 ("3 days") and turn 4: asked *when exactly*, it says "soon" and has forgotten the amount. A
single-question test would never see turn 4.

You can't wait for real customers to have every conversation, so **simulated customers** (a model playing a persona
with a goal) talk to each version:
"""),
    code('''display(pd.DataFrame([{k: v for k, v in agenteval.simulate(v).items() if k != "turns"} for v in ("v12", "v13")]))
display(pd.DataFrame(agenteval.fidelity()))
print("simulated conversations for ± 3 points:", agenteval.runs_needed())'''),
    md("""
v13 resolves more goals (**87 % → 93 %**) in fewer turns (**4.7 → 4.0**). But check the simulator against real
conversations: its turn counts are close, its messages are far too wordy (KS 0.4), so it gets re-prompted to write
like customers. About 280 runs give ± 3 points.

## Part D · Days apart {concept_tag(8)}

Session 1 opens the dispute on 3 Dec; session 2, on 8 Dec, asks for news. Does it remember, and never leak another
customer's dispute?
"""),
    code('''r = agenteval.sessions()
display(pd.DataFrame(r["example"]))
print({k: v for k, v in r.items() if k != "example"})'''),
    md("""
Recall 95 %. Zero leaks in 180 runs doesn't mean zero: by the **rule of three** the leak rate is below 3 ÷ 180 ≈ 1.7 %
with 95 % confidence. To claim below 0.1 % takes 3,000 clean runs, which is why the deck runs 3,000 memory canaries
nightly. And after 60 "forget me" requests, nothing came back.
"""),
    *playground("🛠️ 4 · Agents", "Build your own trajectory and see its score; compare v12 and v13 turn by turn."),
    md("""
## Questions to take back
1. Do we test our assistant's actions, or only the words it says afterwards?
2. Which actions should fail a test outright, whatever the final answer?
3. How do we know it remembers the right things, and only for the right customer?
"""),
    *quick_check(4),
]

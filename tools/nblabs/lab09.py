"""Lab 9 · Monitor: user feedback loops (Evals 31), data drift (32), model drift (33)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "09_monitor"

CELLS = [
    md(f"""
# Lab 9 · Monitor

{colab_badge(NAME)}

**Time:** about 45 minutes · **Level:** intermediate · **Runs:** free, no key needed

v13 shipped. Next month customers ask different things, and the provider may change the model under the same name.
This lab keeps the evals true: feedback flows back into the test set, drift in questions and in the model raises an
alarm.
"""),
    concept_header(9),
    md("## Setup"),
    code(SETUP),
    code('''from evallab import checks, monitor
# What: Load the course helpers: checks and monitoring tools. Why: quality must be watched every day after launch.'''),
    md(f"""
## Part A · What customers tell you {concept_tag(31)}

Explicit feedback (thumbs, comments) and implicit (rephrasing within 60 s):
"""),
    code('''display(pd.DataFrame(monitor.feedback_volume()))
# What: Show how much feedback customers give. Why: only a few rate replies, so ratings alone mislead.
print(monitor.feedback_correction())
# What: Print the correction for who chooses to give feedback. Why: unhappy customers rate more often.
print(monitor.rephrase_signal())
# What: Print how often customers rephrase their question. Why: rephrasing is a quiet sign the first reply failed.'''),
    md("""
Unhappy customers give feedback more often (6 % vs 2.5 %), so 2.4 % thumbs-down means about **1 %** unhappy once each
vote is weighted by 1 ÷ P(giving feedback). Rephrasing is a useful pointer (precision 0.62, recall 0.48) to which
traces to judge, not a score. The loop that matters:
"""),
    code('''print(monitor.triage())
# What: Print how incoming problems are sorted and routed. Why: the worst problems must reach someone fast.'''),
    md(f"""
500 thumbs-downs read a week; about half are real failures; the new ones become golden cases (Lab 1), so CI (Lab 5)
tests them on every change.

## Part B · What customers ask about {concept_tag(32)}

On 3 Dec, PowerCo's double billing pushed disputes from 3 % to 21 % of questions. The **population stability index**
measures the shift: under 0.1 stable, 0.1 to 0.25 watch, above 0.25 major.

**✏️ Exercise 1 · PSI.** `psi(expected, actual)` = Σ (actual − expected) × ln(actual ÷ expected), rounded to 3.
"""),
    code('''import math   # What: Load the maths tools. Why: for logarithms.

def psi(expected, actual):
    # What: Define the population stability index: how much the mix of questions has shifted. Why: a big shift means the test set no longer matches reality.
    return round(sum((actual[k] - expected[k]) * math.log(actual[k] / expected[k]) for k in expected), 3)
    # What: Add up (actual - expected) times the log of their ratio for each kind. Why: grows as the mix moves away from normal.

psi = checks.check_psi(psi)   # What: Check your function. Why: the result below depends on it.
print("3 Dec vs normal:", psi(monitor.NORMAL, monitor.DEC_3))
# What: Print the shift on 3 December compared with normal. Why: a surge in disputes that day.
r = monitor.psi(monitor.NORMAL, monitor.DEC_3)   # What: Work out the full breakdown. Why: which kinds shifted.
display(pd.DataFrame(r["rows"]))   # What: Show it. Why: see the drivers.
print(r["band"], monitor.kl_js(monitor.DEC_3, monitor.NORMAL))
# What: Print the band and two related measures. Why: how worried to be.''',
         '''import math   # What: Load the maths tools. Why: for logarithms.

def psi(expected, actual):
    # What: Define the population stability index: how much the mix of questions has shifted. Why: a big shift means the test set no longer matches reality.
    raise NotImplementedError   # ✏️ Σ (a − e) × ln(a / e), rounded to 3
    # What: Your turn: work out the population stability index. Why: a big shift means the test set no longer matches reality.

psi = checks.check_psi(psi)   # What: Check your function. Why: the result below depends on it.
print("3 Dec vs normal:", psi(monitor.NORMAL, monitor.DEC_3))
# What: Print the shift on 3 December compared with normal. Why: a surge in disputes that day.
r = monitor.psi(monitor.NORMAL, monitor.DEC_3)   # What: Work out the full breakdown. Why: which kinds shifted.
display(pd.DataFrame(r["rows"]))   # What: Show it. Why: see the drivers.
print(r["band"], monitor.kl_js(monitor.DEC_3, monitor.NORMAL))
# What: Print the band and two related measures. Why: how worried to be.'''),
    md("""
PSI **0.39**, almost all of it from disputes (0.35). Is the test set still a fair picture of traffic?
"""),
    code('''display(pd.DataFrame(monitor.golden_mismatch()))
# What: Show where live questions don't match the test set. Why: add these to the test set so it stays relevant.'''),
    md("""
The golden set over-samples disputes on purpose (Lab 1), so the surge is covered; the new autopay-retry questions
aren't. ExampleBank adds 40 of them. Page someone only when drift meets weak coverage.

## Part C · When the model changes under you {concept_tag(33)}

Same prompt, same data, a weekly **canary**: 50 fixed cases × 2 runs. Two stories: in week 48 the provider updates
the model behind an alias (a sudden drop to 93); and a slow slide of 1 point from week 30 that no single week
reveals.
"""),
    code('''r = monitor.canary_weeks()
# What: Simulate a year of weekly quality, with different kinds of change. Why: sudden drops and slow slides need different alarms.
display(pd.DataFrame(monitor.drift_table()))   # What: Show each kind of drift. Why: see what each looks like.
weeks = pd.DataFrame({k: v["series"] for k, v in r.items()}, index=range(1, 53))
# What: Make a table of weekly values. Why: compare them side by side.
weeks["CUSUM (slow slide)"] = monitor.cusum(r["slow slide from week 30"]["series"])["path"]
# What: Add a CUSUM line for the slow slide. Why: CUSUM adds up small changes, so it spots slow slides.
display(weeks.loc[[1, 10, 20, 29, 30, 32, 34, 36, 37, 38, 46, 47, 48, 49]].T)
# What: Show selected weeks. Why: see when each alarm would fire.'''),
    md("""
**Shewhart** limits (mean − 3 sd = 94.6) catch the sudden drop in week 48 at once but never see the slow slide.
**CUSUM** adds up small shortfalls week after week and alarms in week 38, eight weeks into the slide. Use both, and
pin dated model versions instead of aliases so a change is a decision, not a surprise.
"""),
    *playground("📡 9 · Monitor", "Move the dispute share and see PSI; change the slide and see when CUSUM fires."),
    md("""
## Questions to take back
1. Does customer feedback reach our test set, and how long does it take?
2. How would we know that this month's questions differ from the ones we test?
3. Do we pin our model version, and what would tell us the model changed?
"""),
    *quick_check(9),
]

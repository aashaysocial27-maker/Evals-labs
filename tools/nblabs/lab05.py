"""Lab 5 · Run reliably: repeat runs (Evals 17), failure handling (18), regression evals in CI (19), prompt drift (20)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "05_run_reliably"

CELLS = [
    md(f"""
# Lab 5 · Run reliably

{colab_badge(NAME)}

**Time:** about 55 minutes · **Level:** intermediate · **Runs:** free, no key needed

A score is only useful if it moves when quality moves, and not otherwise. This lab separates real changes from
noise, outages and unreviewed edits, and turns the eval into a gate that blocks bad releases.
"""),
    concept_header(5),
    md("## Setup"),
    code(SETUP),
    code('''from evallab import checks, reliability as rl
# What: Load the course helpers: checks and reliability tools. Why: an eval that gives different answers each run can't guide decisions.'''),
    md(f"""
## Part A · The same eval, twice {concept_tag(17)}

LLM answers vary from run to run. The pass rate over 800 cases wobbles because of **which cases** (fixed) and
**which run** (shrinks with repeats): Var = σ²_cases / n + σ²_runs / (n · k).
"""),
    code('''display(pd.DataFrame(rl.sd_table()))
# What: Show how much scores vary between identical runs. Why: know what counts as a real change.
print(rl.pass_k(0.9, 3))
# What: Print the chance of passing 3 runs in a row at 90% each. Why: occasional failures add up for customers.
print(rl.flaky_cases())
# What: Print the test cases that flip between pass and fail. Why: flaky cases need fixing or extra runs.'''),
    md("""
Three runs cut the wobble from 1.41 to **1.22 points**; ten runs barely help more (1.15), because the cases
themselves don't change. **pass^3** (all three runs pass: 0.73 at 90 %) measures reliability; **pass@3** (any passes:
0.999) measures capability. For a bank, reliability is the number. And the 70 flaky cases go on a list to read.

## Part B · When tools fail {concept_tag(18)}

The nightly run makes about 8,640 calls; 0.5 % fail for transient reasons. Without retries, a clean run is
practically impossible; with one retry you expect 0.2 errors.
"""),
    code('''display(pd.DataFrame([rl.errors_expected(), rl.errors_expected(retries=1)]))
# What: Show the expected errors without and with one retry. Why: providers fail sometimes; retries keep evals running.
print("backoff before retries 1..7 (s):", [rl.backoff(a) for a in range(1, 8)])
# What: Print the wait before each retry, doubling each time. Why: hammering a struggling provider makes it worse.'''),
    md("""
Every case ends in exactly **one of four states**: pass, fail, error, skipped. The totals must add up, and a run
with more than 2 % errors is invalid. Watch what a careless harness does during a tool outage:
"""),
    code('''display(pd.DataFrame([{"run": "normal night", **rl.harness()},
                      {"run": "outage, four states", **rl.harness(outage=True)},
                      {"run": "outage, errors counted as passes", **rl.harness(outage=True, errors_count_as_pass=True)}]))
# What: Show three nightly runs: normal, an outage handled properly, and an outage where errors count as passes. Why: an outage mustn't look like a perfect score.'''),
    md("""
During the outage the careful harness reports 40 % errors and calls the run **invalid**. The careless one reports
**94 %**, better than a normal night. That's how "the eval passed" during an outage.

## Part C · A gate on every change {concept_tag(19)}

PR 4412 changes the prompt. On the same 800 cases, 12 that passed on main now fail, and 2 that failed now pass. The
other 786 didn't change, so they carry no information: test only the flips (**McNemar**).

**✏️ Exercise 1 · McNemar.** `mcnemar(b, c)` = (|b − c| − 1)² ÷ (b + c), 0 if b + c is 0, rounded to 2.
"""),
    code('''def mcnemar(b, c):
    # What: Define McNemar's test for two versions on the same cases. Why: tells you if one version really fixes more than it breaks.
    return round((abs(b - c) - 1) ** 2 / (b + c), 2) if b + c else 0.0
    # What: Compare cases only one version passed, corrected for small numbers. Why: cases both pass or both fail tell you nothing about the difference.

mcnemar = checks.check_mcnemar(mcnemar)   # What: Check your function. Why: the result below depends on it.
print("PR 4412:", mcnemar(12, 2), "→", rl.mcnemar(12, 2))
# What: Print it for pull request 4412. Why: 12 fixed against 2 broken is a real improvement.''',
         '''def mcnemar(b, c):
    # What: Define McNemar's test for two versions on the same cases. Why: tells you if one version really fixes more than it breaks.
    raise NotImplementedError   # ✏️ (|b − c| − 1)² ÷ (b + c)
    # What: Your turn: work out McNemar's statistic. Why: tells you if one version really fixes more than it breaks.

mcnemar = checks.check_mcnemar(mcnemar)   # What: Check your function. Why: the result below depends on it.
print("PR 4412:", mcnemar(12, 2), "→", rl.mcnemar(12, 2))
# What: Print it for pull request 4412. Why: 12 fixed against 2 broken is a real improvement.'''),
    md("""
χ² 5.8, p ≈ 0.016: **block**. A 1.5-point drop that hides inside 1.22 points of noise is clear when the cases are
paired. But CI checks nine metrics, and nine tests at 5 % raise a false alarm somewhere 37 % of the time:
"""),
    code('''print(rl.family_error())
# What: Print the chance of a false alarm when testing many measures at once. Why: test enough things and one will look worse by chance.
display(pd.DataFrame(rl.holm(rl.PR_4412)))
# What: Show the Holm correction applied to PR 4412's results. Why: keeps false alarms in check across many tests.
display(pd.DataFrame(rl.ci_gate()))
# What: Show the checks that gate a merge. Why: what must pass before code reaches customers.'''),
    md("""
At a plain 5 %, four metrics would "fail". **Holm** keeps only the refund-period regression: the real one. The gate
runs in two stages: a 200-case smoke test in about 2 minutes, then the full 800 paired with main.

## Part D · Changes nobody reviewed {concept_tag(20)}

At 09:10 on 3 Dec someone edits the live system prompt in a console: "Reassure customers: refunds usually take 3
days." CI never saw it. A **manifest hash** over everything that shapes the answer (prompt, tools, few-shots,
parameters) is stamped on every reply:
"""),
    code('''print(rl.drift_check())
# What: Print whether the results have drifted from the baseline. Why: providers change models quietly; quality can slip with no code change.'''),
    md("""
The live hash no longer matches release v13: alarm, compare, restore. An hourly **canary** on fixed cases catches
effects the hash can't (a provider's model changing under the same name, Lab 9). How big must it be?
"""),
    code('''display(pd.DataFrame(rl.canary_table()))
# What: Show a canary release: a small share of traffic on the new version first. Why: catch problems on a few customers, not all of them.'''),
    md("""
50 cases once catch a drop from 96 % to 86 % only 55 % of the time; three runs of the same cases about 90 %. About
$860 a month.
"""),
    *playground("🔁 5 · Run reliably", "Set b and c for a PR, break a tool mid-run, edit the live prompt."),
    md("""
## Questions to take back
1. When our eval score moves by a point, do we know whether that's noise?
2. Can a change reach customers without passing the eval, and can the eval pass during an outage?
3. Could someone change our prompt in production today without a review, and would we notice?
"""),
    *quick_check(5),
]

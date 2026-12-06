"""Lab 10 · Capstone: ExampleBank's evaluation platform, budgeted, priced and written up."""
from nbcommon import SETUP, code, colab_badge, md, playground, quick_check

NAME = "10_capstone"

CELLS = [
    md(f"""
# Capstone · Design the evaluation platform

{colab_badge(NAME)}

**Time:** about 60 minutes · **Level:** all · **Runs:** free, no key needed

All 33 concepts in one place: a **release budget** for prompt v13 from pull request to 100 % of traffic, the
**monthly plan** for evaluating a million replies a day, the **decision register** (one decision per concept) and the
**incident playbook**. Switch levers off, see what you save and what you stop catching, and save your design.
"""),
    md("## Setup"),
    code(SETUP),
    code('''from IPython.display import HTML, display
from evallab import capstone, checks, concepts
display(HTML(concepts.map_html(highlight=range(1, 34))))'''),
    md("""
## Part A · One release, PR to 100 %
"""),
    code('''d = capstone.Design()
display(pd.DataFrame(capstone.release(d)))'''),
    md("""
About **8.5 days and $520**. CI, nightly and the bake-off are thin slivers; the 7-day A/B test is most of the time,
because evidence from real customers takes time.

**✏️ Exercise 1 · Within budget?** `release_ok(stage_days, stage_dollars)`: true if the days add up to 10 or less and
the dollars to 600 or less.
"""),
    code('''def release_ok(stage_days, stage_dollars, max_days=10.0, max_dollars=600.0):
    return sum(stage_days) <= max_days and sum(stage_dollars) <= max_dollars

release_ok = checks.check_release_ok(release_ok)
rows = capstone.release(d)[:-1]
print(release_ok([r["days"] for r in rows], [r["eval $"] for r in rows]))''',
         '''def release_ok(stage_days, stage_dollars, max_days=10.0, max_dollars=600.0):
    raise NotImplementedError   # ✏️ both totals within the budget

release_ok = checks.check_release_ok(release_ok)
rows = capstone.release(d)[:-1]
print(release_ok([r["days"] for r in rows], [r["eval $"] for r in rows]))'''),
    md("""
## Part B · A month of evaluation
"""),
    code('''display(pd.DataFrame(capstone.monthly(d)))'''),
    md("""
About **$16,300 a month, 2.9 % of what answering costs**. Model calls dominate: the assistant itself runs inside CI
and the nightly suite, not only the judge.

## Part C · What each lever is worth

Switch one off at a time. Some save money and cost nothing in what you catch; others save little and blind you:
"""),
    code('''rows = []
for lever, off in [("paired_gate", False), ("repeat_runs", 1), ("ab_test", False), ("calibration", False),
                   ("judge_cache", False), ("tail_sampling", False), ("live_judged_share", 0.005)]:
    mine = capstone.Design(**{lever: off})
    c = capstone.compare(mine)
    rows.append({"lever off": lever, "release days": c["release days (yours)"], "release $": c["release $ (yours)"],
                 "$ a month": c["$ a month (yours)"], "you stop catching": capstone.blind_spots(mine)[0]["what you stop catching"]})
display(pd.DataFrame(rows))'''),
    md("""
Skipping the A/B saves 7 days and $340 per release, and makes v13's 4-point gain a guess. The judge cache and tail
sampling are pure savings: turning them off costs about $6,000 a month each and catches nothing more. Calibration
costs nothing in dollars and keeps every judge number honest.

## Part D · The decision register
"""),
    code('''display(pd.DataFrame(capstone.decisions()))'''),
    md("""
## Part E · The incident playbook

When an eval number surprises you, where do you look first?
"""),
    code('''display(pd.DataFrame(capstone.playbook()))
print(capstone.triage("quality drops and nobody deployed"))'''),
    md("""
## Part F · Your design

**✏️ Exercise 2.** Pick your levers and volume, write one sentence for a manager, and save it. `eval_design.json` is
what you'd bring to the design review.
"""),
    code('''mine = capstone.Design(replies_per_day=1_500_000)
print(capstone.compare(mine))
path = capstone.save(mine, notes="Keep every gate; budget $24k a month for evals at 1.5 M replies a day.")
print("Saved", path)''',
         '''mine = capstone.Design(replies_per_day=1_500_000)      # ✏️ change levers, e.g. ab_test=False
print(capstone.compare(mine))
path = capstone.save(mine, notes="")                         # ✏️ your recommendation, one sentence
print("Saved", path)'''),
    *playground("🏁 Capstone · Your platform", "Pick levers and volume; read the release budget and the blind spots."),
    md("""
## Where next

You've followed one customer through five tracks: the **LLM** that writes, the **RAG** pipeline that finds the
policy, the **system** that serves a million chats a day, the **agent** that acts, and now the **evals** that prove it
all works and keep proving it. The decision register above is the evaluation platform on one page.

## Questions to take back
1. What does one release of our assistant cost in time and money to evaluate, and what's the slowest stage?
2. Which of the seven levers are on today, and which blind spots are we living with?
3. Which row of the incident playbook would we be least ready for?
"""),
    *quick_check(10),
]

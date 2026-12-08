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
    code('''# Load tools to show web content and tables in the notebook.
#   Why: the decision is made from side-by-side numbers.
from IPython.display import HTML, display
# Load the course helpers: the capstone, checks and concepts.
#   Why: the capstone puts every earlier lab together into one design.
from evallab import capstone, checks, concepts
# Show the concept map with every concept highlighted.
#   Why: the capstone uses them all.
display(HTML(concepts.map_html(highlight=range(1, 34))))'''),
    md("""
## Part A · One release, PR to 100 %
"""),
    code('''# Start from the course's eval design.
#   Why: the design to test against the budget.
d = capstone.Design()
# Show the time and cost of each release stage.
#   Why: see where the days and dollars go.
display(pd.DataFrame(capstone.release(d)))'''),
    md("""
About **8.5 days and $520**. CI, nightly and the bake-off are thin slivers; the 7-day A/B test is most of the time,
because evidence from real customers takes time.

**✏️ Exercise 1 · Within budget?** `release_ok(stage_days, stage_dollars)`: true if the days add up to 10 or less and
the dollars to 600 or less.
"""),
    code('''# Define whether a release fits the time and cost budget.
#   Why: evals that slow releases too much get skipped.
def release_ok(stage_days, stage_dollars, max_days=10.0, max_dollars=600.0):
    # Total days and total dollars must both be within their limits.
    #   Why: both matter to the business.
    return sum(stage_days) <= max_days and sum(stage_dollars) <= max_dollars

# Check your function.
#   Why: the result below depends on it.
release_ok = checks.check_release_ok(release_ok)
# Take every stage except the total row.
#   Why: the stages to add up.
rows = capstone.release(d)[:-1]
# Print whether the release fits.
#   Why: the answer the team needs.
print(release_ok([r["days"] for r in rows], [r["eval $"] for r in rows]))''',
         '''# Define whether a release fits the time and cost budget.
#   Why: evals that slow releases too much get skipped.
def release_ok(stage_days, stage_dollars, max_days=10.0, max_dollars=600.0):
    # Your turn: check both totals against the budget.
    #   Why: evals that slow releases too much get skipped.
    raise NotImplementedError   # ✏️ both totals within the budget

# Check your function.
#   Why: the result below depends on it.
release_ok = checks.check_release_ok(release_ok)
# Take every stage except the total row.
#   Why: the stages to add up.
rows = capstone.release(d)[:-1]
# Print whether the release fits.
#   Why: the answer the team needs.
print(release_ok([r["days"] for r in rows], [r["eval $"] for r in rows]))'''),
    md("""
## Part B · A month of evaluation
"""),
    code('''# Show the monthly cost of running evals.
#   Why: the ongoing budget to ask for.
display(pd.DataFrame(capstone.monthly(d)))'''),
    md("""
About **$16,300 a month, 2.9 % of what answering costs**. Model calls dominate: the assistant itself runs inside CI
and the nightly suite, not only the judge.

## Part C · What each lever is worth

Switch one off at a time. Some save money and cost nothing in what you catch; others save little and blind you:
"""),
    code('''# Start an empty list of results.
#   Why: one row per lever.
rows = []
# Switch off each lever in turn.
#   Why: see what each one is worth.
for lever, off in [("paired_gate", False), ("repeat_runs", 1), ("ab_test", False), ("calibration", False),
                   ("judge_cache", False), ("tail_sampling", False), ("live_judged_share", 0.005)]:
    # Build the design without it.
    #   Why: everything else stays the same.
    mine = capstone.Design(**{lever: off})
    # Compare it with the full design.
    #   Why: time and money saved.
    c = capstone.compare(mine)
    # Record the days, dollars and what you'd stop catching.
    #   Why: the risk of each saving.
    rows.append({"lever off": lever, "release days": c["release days (yours)"], "release $": c["release $ (yours)"],
                 "$ a month": c["$ a month (yours)"], "you stop catching": capstone.blind_spots(mine)[0]["what you stop catching"]})
# Show the table.
#   Why: the case for each lever.
display(pd.DataFrame(rows))'''),
    md("""
Skipping the A/B saves 7 days and $340 per release, and makes v13's 4-point gain a guess. The judge cache and tail
sampling are pure savings: turning them off costs about $6,000 a month each and catches nothing more. Calibration
costs nothing in dollars and keeps every judge number honest.

## Part D · The decision register
"""),
    code('''# Show the key decisions and the reasons for them.
#   Why: a reviewer can follow and challenge each one.
display(pd.DataFrame(capstone.decisions()))'''),
    md("""
## Part E · The incident playbook

When an eval number surprises you, where do you look first?
"""),
    code('''# Show the playbook: what to do for each kind of problem.
#   Why: a fast, agreed response when quality drops.
display(pd.DataFrame(capstone.playbook()))
# Print what to do when quality drops and nobody deployed.
#   Why: usually the provider changed something.
print(capstone.triage("quality drops and nobody deployed"))'''),
    md("""
## Part F · Your design

**✏️ Exercise 2.** Pick your levers and volume, write one sentence for a manager, and save it. `eval_design.json` is
what you'd bring to the design review.
"""),
    code('''# Your design, at 1.5 million replies a day.
#   Why: plan for next year's volume, not today's.
mine = capstone.Design(replies_per_day=1_500_000)
# Print it compared with the course's design.
#   Why: see the effect of your changes.
print(capstone.compare(mine))
# Save it with your recommendation.
#   Why: the next track builds on it.
path = capstone.save(mine, notes="Keep every gate; budget $24k a month for evals at 1.5 M replies a day.")
# Print where it was saved.
#   Why: so you can find it.
print("Saved", path)''',
         '''# Your design: change levers here, at 1.5 million replies a day.
#   Why: plan for next year's volume, not today's.
mine = capstone.Design(replies_per_day=1_500_000)      # ✏️ change levers, e.g. ab_test=False
# Print it compared with the course's design.
#   Why: see the effect of your changes.
print(capstone.compare(mine))
# Save it with your one-sentence recommendation.
#   Why: the next track builds on it.
path = capstone.save(mine, notes="")                         # ✏️ your recommendation, one sentence
# Print where it was saved.
#   Why: so you can find it.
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

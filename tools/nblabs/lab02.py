"""Lab 2 · Score: rubric scoring (Evals 21), LLM as a judge (4), pairwise comparison (20), judge calibration (18)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "02_score"

CELLS = [
    md(f"""
# Lab 2 · Score

{colab_badge(NAME)}

**Time:** about 60 minutes · **Level:** intermediate · **Runs:** free offline; optional Claude judge (a few cents)

You have a test set. Now: how do you score thousands of answers, and can you trust the scorer? This lab writes a
rubric, uses a model to apply it, compares versions head to head, and checks the judge against people.
"""),
    concept_header(2),
    md("## Setup"),
    code(SETUP),
    code('''from evallab import checks, score, world
# What: Load the course helpers: checks, scoring tools and the bank's pretend world. Why: they let you score answers consistently.'''),
    md(f"""
## Part A · A rubric with gates {concept_tag(21)}

Four criteria, 0 to 2 each. **Facts** and **policy** are *gating*: they must score 2, because a wrong amount or a wrong
refund period can't be made up for by a kind tone. The rest are weighted (weights learned from people's labels).
"""),
    code('''display(pd.DataFrame(score.RUBRIC, columns=["criterion", "scores 2 when", "gating", "weight"]))
# What: Show the rubric: each criterion, what earns full marks, whether it's a must-pass, and its weight. Why: a written rubric makes scoring repeatable.
for name, answer in [("draft", world.DRAFT), ("final", world.FINAL), ("off topic", world.OFF_TOPIC)]:
    # What: Score three answers: the draft, the final and an off-topic one. Why: the rubric should tell them apart.
    r = score.rubric(answer)   # What: Score it. Why: per-criterion scores and a verdict.
    print(f"{name:10} {r['scores']} → {'PASS' if r['pass'] else 'FAIL'} ({r['why']})")
    # What: Print the scores, pass or fail, and why. Why: a verdict anyone can check.'''),
    md("""
The draft has the facts, the next step and the tone, and still **fails**: the policy gate. A plain average would
have passed it with 6 of 8.

**✏️ Exercise 1 · Gates, then weights.** Write `rubric_pass(scores, weights, gates)`: false if any gating criterion
is below 2; otherwise true if Σ weight × score ≥ 70 % of Σ weight × 2.
"""),
    code('''def rubric_pass(scores, weights, gates, share=0.7):
    # What: Define whether an answer passes the rubric. Why: one rule applied to every answer.
    if any(scores[g] < 2 for g in gates):
        # What: Fail if any must-pass criterion scores below full marks. Why: a wrong refund time fails however polite the answer.
        return False
    return sum(weights[c] * scores[c] for c in weights) >= share * sum(2 * w for w in weights.values())
    # What: Otherwise pass if the weighted score reaches 70% of the maximum. Why: the rest can trade off against each other.

rubric_pass = checks.check_rubric_pass(rubric_pass)   # What: Check your function. Why: makes sure gates come first.''',
         '''def rubric_pass(scores, weights, gates, share=0.7):
    # What: Define whether an answer passes the rubric. Why: one rule applied to every answer.
    raise NotImplementedError   # ✏️ gates first, then the weighted share
    # What: Your turn: apply the gates first, then the weighted share. Why: a wrong refund time fails however polite the answer.

rubric_pass = checks.check_rubric_pass(rubric_pass)   # What: Check your function. Why: makes sure gates come first.'''),
    md("""
Which pass mark agrees best with people? On 400 labelled answers:
"""),
    code('''display(pd.DataFrame(score.threshold_sweep()))
# What: Show how the pass rate changes with the pass threshold. Why: choose a threshold that matches what the business accepts.
print(score.redundancy())   # What: Print which criteria overlap. Why: overlapping criteria count the same thing twice.'''),
    md("""
The best plain threshold agrees with people about 88 % of the time; gates plus learned weights do at least as well,
and never pass an answer with the wrong policy. And two criteria that always move together (tone and politeness,
r ≈ 0.9) measure one thing twice: merge them.

## Part B · A model applies the rubric {concept_tag(4)}

A judge model gets the question, the sources and the reply, and returns a score per criterion with its **reason
first**, as a structured output. Offline it is the rubric's rules (and says so). With a Claude key in your Colab
secrets, set `JUDGE = "haiku"` to have Claude judge (about 0.3¢ a reply).
"""),
    code('''JUDGE = "offline"          # "haiku", "sonnet" or "opus" with a Claude key
# What: Choose the judge model: offline, or a Claude model with a key. Why: a model can apply the rubric at scale.
for name, answer in [("draft", world.DRAFT), ("final", world.FINAL)]:
    # What: Judge the draft and the final. Why: compare with your own scores.
    v = score.judge(answer, JUDGE)   # What: Ask the judge. Why: scores, verdict and reasons.
    print(f"{name}: {v['scores']} pass={v['pass']} · {v['judged_by']}\\n   {v['reason']}")
    # What: Print the scores, verdict, judge and reason. Why: check the judge agrees with the rubric.'''),
    md("""
One judge can be wrong. Three independent judges with a majority vote are right more often, if their mistakes
don't overlap:
"""),
    code('''print("one judge 0.85 → jury of three:", score.jury(0.85))
# What: Print how accurate a jury of three judges is, if each is 85% accurate. Why: majority votes are more reliable than one judge.
print("expected score from the judge's probabilities for 0/1/2:", score.expected_score({"0": 0.15, "1": 0.10, "2": 0.75}))
# What: Print the expected score from the judge's probabilities. Why: smoother than taking only the top score.
print(score.cache_rerun())
# What: Print the effect of caching and re-running the judge. Why: judging costs money; reuse what you can.'''),
    md("""
**0.939** for the jury. Reading the judge's probabilities gives a finer score (1.6) than its top choice (2). And a
cache keyed by **(judge, version, rubric, input)** means re-judging the golden set after a prompt change only pays
for the 120 answers that changed: 85 % come from the cache.

## Part C · Which version is better? {concept_tag(20)}

Grading one answer alone is hard; choosing the better of two is easier and more consistent. Pairwise results feed
ratings like **Elo** and **Bradley–Terry**.
"""),
    code('''print("Elo: v13 at 1,080 vs v12 at 1,000 → v13 expected to win", score.elo_expected(1080, 1000),
      "; a win adds", score.elo_update(1080, 1000, True))
# What: Print Elo: how likely the higher-rated version wins, and what a win adds. Why: ranks versions from head-to-head comparisons.
print(score.sign_test(412, 168))   # What: Print a sign test on 412 wins to 168. Why: is the difference real, or chance?
display(pd.DataFrame(score.bradley_terry()))
# What: Show a Bradley-Terry ranking of several versions. Why: a fair ranking from many pairwise comparisons.'''),
    md("""
v13 beat v12 in 412 of 580 decisive comparisons: z ≈ 10, no doubt. Bradley–Terry ranks all four versions from every
pairwise result: v12 (the "3 days" prompt) comes last.

Judges have a **position bias**: they slightly prefer whichever answer they read first. Judge both orders and
average:
"""),
    code('''display(pd.DataFrame(score.position_bias()))
# What: Show how much the judge favours the answer shown first. Why: swap the order and average to remove the bias.'''),
    md(f"""
## Part D · Does the judge agree with people? {concept_tag(18)}

400 replies labelled by people (60 failing). How the judge did:
"""),
    code('''c = score.confusion()
# What: Compare the judge's verdicts with people's. Why: a judge is only useful if it agrees with people.
display(pd.DataFrame(c["table"]).set_index(""))
# What: Show the confusion table. Why: where it says pass but people say fail, and the reverse.
print({k: v for k, v in c.items() if k != "table"})
# What: Print the summary measures. Why: how often it catches real failures, and how often it raises false alarms.'''),
    md("""
It catches 85 % of failures (sensitivity) and keeps 93 % of good replies (specificity). On live dispute replies it
flags 14 %. Some of those are its own false alarms, so correct the rate:

**✏️ Exercise 2 · Rogan–Gladen.** `rogan_gladen(flagged, sens, spec)` = (flagged + spec − 1) / (sens + spec − 1),
not below 0, rounded to 3.
"""),
    code('''def rogan_gladen(flagged, sens, spec):
    # What: Define correcting a judge's failure rate for its mistakes (Rogan-Gladen). Why: an imperfect judge over- or under-reports failures.
    return round(max(0.0, (flagged + spec - 1) / (sens + spec - 1)), 3)
    # What: Adjust the flagged rate using how often the judge catches and clears correctly. Why: gives the true failure rate, not the judge's.

rogan_gladen = checks.check_rogan_gladen(rogan_gladen)
# What: Check your function. Why: the result below depends on it.
print("judge flags 14 % → truly failing:", rogan_gladen(0.14, 0.85, 0.93))
# What: Print the true failure rate when the judge flags 14%. Why: it's lower than what the judge reports.''',
         '''def rogan_gladen(flagged, sens, spec):
    # What: Define correcting a judge's failure rate for its mistakes (Rogan-Gladen). Why: an imperfect judge over- or under-reports failures.
    raise NotImplementedError   # ✏️ (flagged + spec − 1) / (sens + spec − 1)
    # What: Your turn: correct the flagged rate for the judge's mistakes. Why: an imperfect judge over- or under-reports failures.

rogan_gladen = checks.check_rogan_gladen(rogan_gladen)
# What: Check your function. Why: the result below depends on it.
print("judge flags 14 % → truly failing:", rogan_gladen(0.14, 0.85, 0.93))
# What: Print the true failure rate when the judge flags 14%. Why: it's lower than what the judge reports.'''),
    md("""
**About 9 %**, not 14 %: the golden set agrees. "Adjust until it agrees" also means choosing where to cut the
judge's p(fail):
"""),
    code('''display(pd.DataFrame(score.threshold_tradeoff()))
# What: Show the trade-off between catching failures and false alarms at different thresholds. Why: choose based on what each mistake costs the business.'''),
    *playground("⚖️ 2 · Score", "Write your own reply and see the rubric, the judge, the jury and the correction."),
    md("""
## Questions to take back
1. Which mistakes in our replies are so serious that nothing else should make up for them?
2. If an AI judges our assistant, when did we last check it against people?
3. Is the failure rate on our dashboard the judge's raw number or a corrected one?
"""),
    *quick_check(2),
]

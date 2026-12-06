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
    code('''from evallab import checks, score, world'''),
    md(f"""
## Part A · A rubric with gates {concept_tag(21)}

Four criteria, 0 to 2 each. **Facts** and **policy** are *gating*: they must score 2, because a wrong amount or a wrong
refund period can't be made up for by a kind tone. The rest are weighted (weights learned from people's labels).
"""),
    code('''display(pd.DataFrame(score.RUBRIC, columns=["criterion", "scores 2 when", "gating", "weight"]))
for name, answer in [("draft", world.DRAFT), ("final", world.FINAL), ("off topic", world.OFF_TOPIC)]:
    r = score.rubric(answer)
    print(f"{name:10} {r['scores']} → {'PASS' if r['pass'] else 'FAIL'} ({r['why']})")'''),
    md("""
The draft has the facts, the next step and the tone, and still **fails**: the policy gate. A plain average would
have passed it with 6 of 8.

**✏️ Exercise 1 · Gates, then weights.** Write `rubric_pass(scores, weights, gates)`: false if any gating criterion
is below 2; otherwise true if Σ weight × score ≥ 70 % of Σ weight × 2.
"""),
    code('''def rubric_pass(scores, weights, gates, share=0.7):
    if any(scores[g] < 2 for g in gates):
        return False
    return sum(weights[c] * scores[c] for c in weights) >= share * sum(2 * w for w in weights.values())

rubric_pass = checks.check_rubric_pass(rubric_pass)''',
         '''def rubric_pass(scores, weights, gates, share=0.7):
    raise NotImplementedError   # ✏️ gates first, then the weighted share

rubric_pass = checks.check_rubric_pass(rubric_pass)'''),
    md("""
Which pass mark agrees best with people? On 400 labelled answers:
"""),
    code('''display(pd.DataFrame(score.threshold_sweep()))
print(score.redundancy())'''),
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
for name, answer in [("draft", world.DRAFT), ("final", world.FINAL)]:
    v = score.judge(answer, JUDGE)
    print(f"{name}: {v['scores']} pass={v['pass']} · {v['judged_by']}\\n   {v['reason']}")'''),
    md("""
One judge can be wrong. Three independent judges with a majority vote are right more often, if their mistakes
don't overlap:
"""),
    code('''print("one judge 0.85 → jury of three:", score.jury(0.85))
print("expected score from the judge's probabilities for 0/1/2:", score.expected_score({"0": 0.15, "1": 0.10, "2": 0.75}))
print(score.cache_rerun())'''),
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
print(score.sign_test(412, 168))
display(pd.DataFrame(score.bradley_terry()))'''),
    md("""
v13 beat v12 in 412 of 580 decisive comparisons: z ≈ 10, no doubt. Bradley–Terry ranks all four versions from every
pairwise result: v12 (the "3 days" prompt) comes last.

Judges have a **position bias**: they slightly prefer whichever answer they read first. Judge both orders and
average:
"""),
    code('''display(pd.DataFrame(score.position_bias()))'''),
    md(f"""
## Part D · Does the judge agree with people? {concept_tag(18)}

400 replies labelled by people (60 failing). How the judge did:
"""),
    code('''c = score.confusion()
display(pd.DataFrame(c["table"]).set_index(""))
print({k: v for k, v in c.items() if k != "table"})'''),
    md("""
It catches 85 % of failures (sensitivity) and keeps 93 % of good replies (specificity). On live dispute replies it
flags 14 %. Some of those are its own false alarms, so correct the rate:

**✏️ Exercise 2 · Rogan–Gladen.** `rogan_gladen(flagged, sens, spec)` = (flagged + spec − 1) / (sens + spec − 1),
not below 0, rounded to 3.
"""),
    code('''def rogan_gladen(flagged, sens, spec):
    return round(max(0.0, (flagged + spec - 1) / (sens + spec - 1)), 3)

rogan_gladen = checks.check_rogan_gladen(rogan_gladen)
print("judge flags 14 % → truly failing:", rogan_gladen(0.14, 0.85, 0.93))''',
         '''def rogan_gladen(flagged, sens, spec):
    raise NotImplementedError   # ✏️ (flagged + spec − 1) / (sens + spec − 1)

rogan_gladen = checks.check_rogan_gladen(rogan_gladen)
print("judge flags 14 % → truly failing:", rogan_gladen(0.14, 0.85, 0.93))'''),
    md("""
**About 9 %**, not 14 %: the golden set agrees. "Adjust until it agrees" also means choosing where to cut the
judge's p(fail):
"""),
    code('''display(pd.DataFrame(score.threshold_tradeoff()))'''),
    *playground("⚖️ 2 · Score", "Write your own reply and see the rubric, the judge, the jury and the correction."),
    md("""
## Questions to take back
1. Which mistakes in our replies are so serious that nothing else should make up for them?
2. If an AI judges our assistant, when did we last check it against people?
3. Is the failure rate on our dashboard the judge's raw number or a corrected one?
"""),
    *quick_check(2),
]

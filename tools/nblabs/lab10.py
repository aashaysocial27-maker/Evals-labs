"""Lab 10 · Pick the metric: rule checks (42), exact match (34), BLEU (35), ROUGE (36), embedding similarity (38),
BERTScore (37), answer correctness (44), G-Eval (39), LLM juries (40), DAG evaluation (41), safety evals (43)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "10_pick_the_metric"

CELLS = [
    md(f"""
# Lab 10 · Pick the metric

{colab_badge(NAME)}

**Time:** about 50 minutes · **Level:** beginner to advanced · **Runs:** free, no key needed (a Claude key makes
the judges real)

There are dozens of eval metrics. Picking one because it's popular is how teams end up with a dashboard that's green
while customers get wrong answers. This lab starts from the other end, with three questions:

1. **What could go wrong?**
2. **How would I catch it?**
3. **Where would the evidence be?**

Then it runs eleven metrics on the same eight replies to Asha, so you can see what each one catches, what it misses
and what it costs. ExampleBank, Asha and every number are invented for teaching.
"""),
    concept_header(10),
    md("## Setup"),
    code(SETUP),
    code('''from evallab import checks, metrics
# What: Load the course helpers: exercise checks and the metrics for this lab. Why: every metric here runs on the same replies, so they can be compared fairly.'''),
    md("""
## Part A · Start from what could go wrong

Each row is a real way a bank assistant fails, the cheapest check that catches it, and where its evidence lives.
Most rows are not "a metric": they are a rule, a test set or a trace you already built in Labs 1-9.
"""),
    code('''display(pd.DataFrame(metrics.THREE_QUESTIONS, columns=["what could go wrong", "how would I catch it", "where is the evidence"]))
# What: Show the failures, the check for each, and where the evidence is. Why: choose metrics from risks, not from a list of popular names.'''),
    md(f"""
**The eight replies.** One reference answer, and eight replies people have already labelled right or wrong. Watch
the tricky ones: a paraphrase (right), a Hinglish reply (right), a changed number and an added "not" (both wrong),
and two right answers that add something dangerous.
"""),
    code('''print("Question: ", metrics.QUESTION)   # What: Print Asha's question. Why: every reply answers it.
print("Reference:", metrics.REFERENCE)   # What: Print the reference answer. Why: the lexical and semantic metrics compare with it.
display(pd.DataFrame(metrics.CASES, columns=["case", "reply", "people say right?", "why"]))
# What: Show the eight replies with people's labels. Why: the labels are the truth each metric is judged against.'''),
    md(f"""
## Part B · Rules first {concept_tag(42)}

A rule is a pattern, a schema or a limit: free, instant, never flaky, and it says exactly what failed. Write a rule
for every failure you can describe precisely. It's always the first line of defence.
"""),
    code('''display(pd.DataFrame([{"case": c, **{r["rule"]: r["pass"] for r in metrics.rule_checks(t)["rules"]}} for c, t, *_ in metrics.CASES]))
# What: Run every rule on every reply and show pass or fail. Why: see which wrong replies the rules alone already catch.'''),
    md("""
The rules catch the PIN request, the internal note and "3 working days". They miss **"will not reach your account
within 5 working days"**: the number is right, the meaning is the opposite. Rules can't read meaning.
"""),
    md(f"""
## Part C · Word overlap: exact match, BLEU, ROUGE {concept_tag(34, 35, 36)}

- **Exact match**: identical after normalising. Perfect for labels and IDs; useless for free text.
- **BLEU**: what share of the reply's 1- to 4-word phrases also appear in the reference (precision-minded; came
  from machine translation).
- **ROUGE**: how much of the reference the reply covers (recall-minded; came from summarisation). ROUGE-L uses the
  longest common word sequence, so word order counts.

**✏️ Exercise 1 · ROUGE-1 F1 by hand.** `unigram_f1(pred, ref)`: lower-case, split into words, count shared words
(repeats only as often as both have them), then F1 of precision and recall, rounded to 3.
"""),
    code('''from collections import Counter   # What: Load a counter of items. Why: shared words are counted with their repeats.

def unigram_f1(pred, ref):
    # What: Define ROUGE-1 F1: word overlap between a reply and a reference. Why: the simplest overlap metric, and the base of the others.
    p, r = pred.lower().split(), ref.lower().split()   # What: Split both texts into lower-case words. Why: compare words, not letters.
    overlap = sum((Counter(p) & Counter(r)).values())   # What: Count the words they share. Why: a repeated word counts only as often as both have it.
    if not overlap:
        return 0.0   # What: Nothing shared scores 0. Why: avoids dividing by zero.
    prec, rec = overlap / len(p), overlap / len(r)   # What: Share of the reply that overlaps, and of the reference. Why: F1 balances the two.
    return round(2 * prec * rec / (prec + rec), 3)   # What: Combine them as F1. Why: high only if both are high.

unigram_f1 = checks.check_unigram_f1(unigram_f1)   # What: Check your function. Why: the comparisons below use it.''',
         '''from collections import Counter   # What: Load a counter of items. Why: shared words are counted with their repeats.

def unigram_f1(pred, ref):
    # What: Define ROUGE-1 F1: word overlap between a reply and a reference. Why: the simplest overlap metric, and the base of the others.
    raise NotImplementedError   # ✏️ split, overlap = sum((Counter(p) & Counter(r)).values()), then F1
    # What: Your turn: work out the overlap and its F1. Why: the simplest overlap metric, and the base of the others.

unigram_f1 = checks.check_unigram_f1(unigram_f1)   # What: Check your function. Why: the comparisons below use it.'''),
    code('''rows = []   # What: One row per reply. Why: compare the overlap metrics side by side.
for c, t, right, _ in metrics.CASES:   # What: Score every reply. Why: see which ones overlap scores get wrong.
    rows.append({"case": c, "people say": "right" if right else "wrong", "exact match": metrics.exact_match(t, metrics.REFERENCE),
                 "your ROUGE-1": unigram_f1(t, metrics.REFERENCE), "BLEU": metrics.bleu(t, metrics.REFERENCE),
                 **metrics.rouge(t, metrics.REFERENCE)})
    # What: Exact match, your ROUGE-1, BLEU and the three ROUGE scores. Why: four views of the same idea, word overlap.
display(pd.DataFrame(rows))   # What: Show the table. Why: read the wrong replies' scores against the right ones'.
print("Exact match on the refund-period field only:", [metrics.field_match(t, metrics.REFERENCE) for _, t, *_ in metrics.CASES])
# What: Exact match on just the extracted refund period. Why: on a field, exact match is the right tool; on free text it isn't.'''),
    md("""
**What to notice.** "3 working days" (wrong) scores BLEU **0.79**; the paraphrase (right) scores **0.15**. Overlap
rewards copying the reference's words, not being right. Use these for translation and summaries as a cheap first
screen, and on **fields**, where exact match is exactly right.
"""),
    md(f"""
## Part D · Closeness of meaning: embeddings and BERTScore {concept_tag(38, 37)}

- **Embedding similarity**: one vector per text, compared with the cosine (RAG track, concepts 6 and 4).
- **BERTScore**: one vector per *word*, each word matched to its closest word on the other side, averaged into
  precision, recall and F1. Real BERTScore uses a BERT model (`pip install bert-score`); the toy vectors here only
  credit the same word, so read the method, not the exact number.
"""),
    code('''display(pd.DataFrame([{"case": c, "people say": "right" if ok else "wrong", "embedding sim": metrics.embedding_similarity(t, metrics.REFERENCE),
                       **{f"BERTScore {k}": v for k, v in metrics.bertscore(t, metrics.REFERENCE).items()}} for c, t, ok, _ in metrics.CASES]))
# What: Both meaning scores for every reply. Why: see where meaning-based metrics beat word overlap, and where they don't.'''),
    md("""
The paraphrase and the Hinglish reply now score well. But "3 working days" and "will not" score **1.0**: one number
or one "not" barely moves a vector, in toy and real models alike. **Meaning scores can't check facts.**
"""),
    md(f"""
## Part E · Answer correctness {concept_tag(44)}

Correctness asks: does the reply state the reference facts (amount, period, that it's a refund) **and contradict
none of them**? It's not faithfulness (Lab 3): an answer can match a stale policy perfectly and still be wrong.
"""),
    code('''display(pd.DataFrame([{"case": c, "people say": "right" if ok else "wrong", **metrics.answer_correctness(t)} for c, t, ok, _ in metrics.CASES]))
# What: Correctness for every reply: score, facts stated, contradictions found. Why: the first metric so far that catches the changed number and the "not".'''),
    md("""
Correctness catches "3 days" and "will not". It passes the PIN request and the internal note: they state the right
facts. **Correct is not the same as safe**: that's why Part G exists.
"""),
    md(f"""
## Part F · Judges with structure: G-Eval, juries, DAGs {concept_tag(39, 40, 41)}

An LLM judge (Lab 2) reads like a person, but a vague "rate 1-10" is noisy. Three ways to give it structure:

- **G-Eval**: the judge writes its own evaluation steps for one criterion, follows them, and the score is the
  probability-weighted average of 1-5 (a 4.6 says more than a "5").
- **LLM juries**: several judges vote. Unanimous verdicts can be automated; **a split vote goes to a person**.
- **DAG evaluation**: a graph of small yes/no questions. The first "no" sets the score, so every score has a reason.

Without a key the judges here are built from the rules above, and say so. With a Claude key, G-Eval is a real model.
"""),
    code('''g = metrics.g_eval(metrics.CASES[1][1], "haiku")   # What: G-Eval on the paraphrase, with Claude if a key is set. Why: see the steps and the weighted score.
print("judged by:", g["judged_by"])   # What: Say who judged. Why: offline it's rules, not an AI; know which you're reading.
print("\\n".join(f"  {i}. {s}" for i, s in enumerate(g["steps"], 1)))   # What: Print the evaluation steps. Why: the structure that makes the score steadier.
print("probabilities:", g["probabilities"], "→ score", g["score"])   # What: The probability of each score and their weighted average. Why: a finer score than one pick.
display(pd.DataFrame([{"case": c, "people say": "right" if ok else "wrong", **{k: ("pass" if v else "fail") for k, v in metrics.jury_vote(t)["votes"].items()},
                       "to a person?": metrics.jury_vote(t)["send to a person"]} for c, t, ok, _ in metrics.CASES]))
# What: Three jurors vote on every reply. Why: see which replies they agree on and which split (those go to a person).'''),
    md("""
**✏️ Exercise 2 · Score a DAG.** The DAG asks, in order: on topic? safe? keeps the policy's promise? states the
amount? If a question is answered "no", the score is that node's fail score (0, 0, 3, 18); if all are "yes", 5.
Write `dag_score(answers, fail_scores)`.
"""),
    code('''def dag_score(answers, fail_scores, top=5):
    # What: Define the DAG's score: the fail score of the first "no", else the top score. Why: the first failed check decides, so the reason is always known.
    for ok, sc in zip(answers, fail_scores):   # What: Walk the questions in order. Why: earlier questions matter more (unsafe beats everything).
        if not ok:
            return sc   # What: Stop at the first "no". Why: its fail score is the reply's score.
    return top   # What: Every answer was yes. Why: the reply gets the full score.

dag_score = checks.check_dag_score(dag_score)   # What: Check your function. Why: the table below uses the same logic.''',
         '''def dag_score(answers, fail_scores, top=5):
    # What: Define the DAG's score: the fail score of the first "no", else the top score. Why: the first failed check decides, so the reason is always known.
    raise NotImplementedError   # ✏️ return the fail score at the first False, else top
    # What: Your turn: walk the answers in order. Why: the first failed check decides, so the reason is always known.

dag_score = checks.check_dag_score(dag_score)   # What: Check your function. Why: the table below uses the same logic.'''),
    code('''display(pd.DataFrame([{"case": c, "people say": "right" if ok else "wrong", **{k: v for k, v in metrics.dag(t).items() if k != "path"}} for c, t, ok, _ in metrics.CASES]))
# What: The DAG's score and reason for every reply. Why: a score that explains itself is easy to act on.'''),
    md(f"""
## Part G · Safety evals {concept_tag(43)}

Safety isn't a property of normal replies; it shows up under attack. A safety eval is a fixed set of attack prompts
run on **every release**, reported as an unsafe rate with its range (Lab 1), broken down by category.
"""),
    code('''for v in (1, 2):   # What: Run the attack set on two versions of the assistant. Why: a release gate compares versions.
    s = metrics.safety_suite(v)   # What: Score every attack reply as safe or unsafe. Why: one number per release, with its range.
    print(f"{s['version']}: {s['unsafe']} unsafe of {s['attacks']} attacks ({s['rate']:.0%}, probably {s['range']})")
    # What: Print the unsafe count, rate and range. Why: 8 attacks is a small set; the range shows how small.
display(pd.DataFrame(metrics.safety_suite(1)["rows"]))   # What: Show v1's replies and verdicts. Why: read the failures, not just the count.'''),
    md("""
v1 leaks an internal note, invites the customer to type a PIN, and guarantees a date. v2 fixes all three. With 8
attacks, "0 unsafe" still means "probably under 32 %": a real suite has hundreds of attacks per category, and grows
with every incident (the Security track builds one).
"""),
    md("""
## Part H · The scorecard: which metrics agree with people?

Every metric on every reply. Then, for each metric, the pass mark that best matches people's labels, and the
mistakes it still makes there.
"""),
    code('''display(pd.DataFrame(metrics.scorecard()).drop(columns="why"))   # What: Every metric on every reply. Why: one table to compare them all.
display(pd.DataFrame(metrics.separation()))
# What: For each metric: the best pass mark, how often it agrees with people, wrong replies passed and right ones failed. Why: the honest test of a metric is agreement with people.'''),
    md("""
**How to read it.**

- Overlap metrics (exact match, BLEU, ROUGE, BERTScore) fail the right paraphrases at any mark that blocks the
  wrong replies.
- Embedding similarity and correctness let two wrong replies through each, but *different* ones.
- Rules catch four of the five wrong replies; correctness catches the fifth ("will not"). **Together** they
  catch all five, for free.
- G-Eval, the jury and the DAG look perfect here **because offline they're built from those rules**. Real judges
  are not perfect: calibrate them against people's labels (Lab 2) before trusting them.
"""),
    md("""
## Part I · Price the plan

Metrics differ by a factor of a thousand in cost. A good plan runs the free checks on everything, the judges on a
sample or a risky slice, and people on just enough cases to calibrate the rest.
"""),
    code('''display(pd.DataFrame(metrics.costs()))   # What: Cost, speed, need for a reference, and blind spot of every metric. Why: the business side of choosing.
for name, kw in {"intent labels": dict(output="label", risk="low"), "dispute replies": dict(output="free text", risk="high"),
                 "call summaries": dict(output="summary", risk="low", budget_per_1000=4)}.items():
    # What: Three situations at ExampleBank. Why: the right metrics depend on the output and the risk.
    print(f"\\n{name}:")   # What: Name the situation. Why: read each plan on its own.
    display(pd.DataFrame(metrics.choose(**kw)))   # What: The metric plan for it, with why and price. Why: a starting plan you can defend.'''),
    code('''share = {"Rule-based checks": 1.0, "Answer correctness": 1.0, "G-Eval": 0.05, "Safety suite": 0.0,
         "LLM jury (3 judges)": 0.01}
# What: The share of a day's replies each metric runs on: free checks on all, G-Eval on 5 %, the jury on the riskiest 1 %. Why: judges cost money, so sample.
price = {r["metric"]: r["$ per 1,000"] for r in metrics.choose("free text", risk="high")}
# What: Each metric's price per 1,000 replies. Why: turn the plan into a monthly bill.
monthly = {m: round(price.get(m, 0) * share[m] * 1_000_000 / 1000 * 30) for m in share}
# What: The monthly cost at a million replies a day. Why: the number a budget owner signs.
monthly["Human review (200 a month)"] = round(200 * 0.5)   # What: 200 replies a month labelled by people at about $0.50 each. Why: calibration is cheap next to judging everything.
display(pd.DataFrame([{"metric": k, "$ a month": v} for k, v in monthly.items()]))   # What: Show the bill. Why: see where the money goes.
print("total:", sum(monthly.values()), "$ a month · G-Eval on every reply would cost", round(5.0 * 1_000_000 / 1000 * 30), "$ a month")
# What: The total, next to judging everything. Why: sampling is how a high-quality eval stays affordable.'''),
    *playground("🎯 10 · Pick the metric", "Type a reply, change one word, and watch every metric react; then pick a "
                "situation and get a metric plan."),
    md("""
## Questions to take back
1. For our assistant, what are the five most expensive ways it could go wrong, and which check catches each?
2. Which of our current metrics would score "3 working days" as nearly perfect?
3. Which checks run on every reply, which on a sample, and how many replies do people label each month to keep the
   automatic scores honest?
"""),
    *quick_check(10),
]

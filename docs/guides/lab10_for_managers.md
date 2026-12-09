# Lab 10 · Pick the metric · a 10-minute guide for managers

**Concepts covered:** 42 Rule-based checks · 34 Exact match · 35 BLEU · 36 ROUGE · 38 Embedding similarity ·
37 BERTScore · 44 Answer correctness · 39 G-Eval · 40 LLM juries · 41 DAG evaluation · 43 Safety evals
**You need:** the playground link. No key needed.

## Why this matters to you
A dashboard can be green while customers get wrong answers, because the metric can't see the mistake. A reply that
promises "3 working days" instead of the policy's 5 scores 0.79 on BLEU and 1.0 on embedding similarity: nearly
perfect. Choosing metrics is a risk decision, not a technical detail. ExampleBank and its data are invented.

## 1 · Start from the risks (3 min)
Ask three questions of every assistant: **What could go wrong? How would we catch it? Where would the evidence
be?** The playground lists ten common failures, the cheapest check for each, and where its evidence lives.

## 2 · Change one word (3 min) · concepts 34-38, 42, 44
Open **🎯 10 · Pick the metric**. The reply box holds the "3 working days" reply: press **Score it and plan**. Then
change "3" to "5", and then add "not". Watch which metrics move. Word-overlap and meaning scores barely do; the rules
and the correctness check do.

## 3 · Which metrics agree with people (2 min) · concepts 39-41
Read **Which metrics agree with people**: overlap metrics fail right paraphrases; meaning metrics pass wrong facts;
rules plus correctness catch every wrong reply for free. Judges (G-Eval, a jury, a decision graph) read like
people but cost money and must be checked against people's labels.

## 4 · The plan and the bill (2 min) · concept 43
Pick what your assistant outputs, whether you have reference answers, and the risk. Read **Your metric plan**: free
checks on every reply, judges on a sample, a safety suite on every release, and about 200 replies a month labelled
by people to keep the automatic scores honest.

> **Takeaway:** no single metric is enough. Free rules and fact checks on everything, judges on a sample, people to
> calibrate, and a safety gate on every release.

## Questions to take back to your team
1. Which of our current metrics would score "3 working days" as nearly perfect?
2. What are our five most expensive failures, and which check catches each?
3. How many replies do people label each month to keep our automatic scores honest?

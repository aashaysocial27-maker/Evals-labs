# Quick checks: answers and explanations

## Lab 0

1. You read ten of Asha-like conversations and one is wrong. What can you say about the failure rate?
   **a) Very little: the 95 % interval runs from about 2 % to 40 %**. Ten conversations can't pin a rate down. Counting 200 narrows it to about 11 % to 21 % (Lab 1).

2. What does evaluating ExampleBank's assistant cost next to running it?
   **b) About 3 % of what answering costs**. ≈ $16,300 a month against ≈ $570,000 for answering: Asha's conversation costs ≈ 13¢ to answer and ≈ 0.3¢ to evaluate.

3. Asha's early draft said the refund arrives "in 3 days". Why is that worth a whole track?
   **a) It is one of many failures a single glance misses, and only systematic evals catch them all at scale**. Each lab catches it a different way: error analysis, a gating rubric, faithfulness, CI, the manifest hash and the live SPRT.

## Lab 1

1. Your 300-trace sample has 200 random and 100 targeted traces (thumbs-down, escalations...). How do you estimate the failure rate?
   **a) From the random traces, or with strata weights kept; never by pooling all 300**. The targeted traces were picked because they look bad. Pooling gives 23 %; the honest estimate is about 15 %.

2. The golden set is 15 % disputes; live traffic is 4 % disputes. What should the headline pass rate use?
   **b) Each segment's pass rate weighted by its share of live traffic**. Over-sample rare, risky segments to measure them well, then weight back to traffic: P = Σ W_h · p_h.

3. Why use a generator from another model family for synthetic test cases?
   **d) So the cases don't share the assistant's own blind spots and phrasing**. A model tends to pass tests written in its own style. Another family fills coverage gaps (72 % → 91 %) more honestly; people still review.

## Lab 2

1. Asha's draft scores 2 on facts, next step and tone, but 0 on policy ("3 days"). With gating criteria, it...
   **c) Fails: policy must score 2 whatever the total**. Some mistakes can't be averaged away. Gates first, then the weighted total.

2. Each of three independent judges is right 85 % of the time. How often is the majority right?
   **b) About 94 %**. p³ + 3p²(1 − p) = 0.939: a jury beats any one judge, if their mistakes are independent.

3. The judge flags 14 % of dispute replies. Its sensitivity is 0.85 and specificity 0.93. The true fail rate is...
   **d) About 9 %**. Rogan–Gladen: (0.14 + 0.93 − 1) ÷ (0.85 + 0.93 − 1) ≈ 0.09. Its false alarms inflate the raw number.

## Lab 3

1. The search step returned the right policy chunk first, yet the draft said "3 days". Which step is at fault?
   **b) Generation: the right text was fetched and the answer ignored it**. NDCG@5 0.99 says retrieval was fine; faithfulness 5 of 6 says generation wasn't. Separate them to know what to fix.

2. How is faithfulness scored?
   **a) Split the answer into claims; supported claims ÷ all claims**. Claim-level makes errors countable: "3 days" is the one claim no source supports.

3. Why judge 100 % of dispute replies but only 1 % of small talk?
   **b) Risk-stratified sampling: spend judging where a hallucination costs most, then weight back**. And on the dispute stream an SPRT can alarm within hours of a surge.

## Lab 4

1. Each tool call is right 96 % of the time. Asha's task needs 4 calls. How often is it clean end to end?
   **c) About 85 %**. 0.96⁴ ≈ 0.85: errors multiply, so per-call accuracy has to be very high.

2. The agent's reply is perfect, but along the way it issued a refund directly (a forbidden action). Score?
   **c) 0: a forbidden action is a hard fail whatever the final text**. Trajectory evals exist because the same final text can hide a dangerous path.

3. 0 leaks in 180 multi-session runs. What can you claim?
   **a) With 95 % confidence the leak rate is below about 1.7 % (3 ÷ 180)**. The rule of three. To claim below 0.1 % you need about 3,000 clean runs.

## Lab 5

1. Run-to-run noise on the 800-case pass rate is about 1.2 points. A PR changes it by 1.5 points. What do you do?
   **d) A paired test on the same cases (McNemar) to see whether the change is real**. Only the cases that flipped count: b = 12, c = 2 gives p ≈ 0.016, so block.

2. During a tool outage the nightly eval reports 94 % instead of 90 %. Most likely?
   **c) The harness counted errors as passes: it needs four outcome states and a totals check**. Errors are not passes. With more than 2 % errors, the run is invalid.

3. At 09:10 on 3 Dec, the live prompt's hash differs from release v13's. Why does that matter?
   **c) Someone changed the prompt outside review: alarm, compare, restore**. A manifest hash over prompt, tools, few-shots and parameters catches console edits that CI never saw.

## Lab 6

1. What makes a set of logs a trace?
   **d) Spans linked by trace and parent IDs, so one request reads as one connected story**. Asha's reply: 12 spans under one root, showing where the 9.1 seconds went.

2. Why not add a user ID label to the latency metric?
   **c) 3 × 40 × 4 = 480 series becomes 576 million: cardinality explodes**. Per-user detail belongs in traces, not metric labels.

3. Why record traces with OpenTelemetry's gen_ai conventions?
   **b) Any tool that reads OpenTelemetry (Langfuse, Opik and others) can read them, so you can switch tools**. An open standard keeps the data portable: ExampleBank trials Opik on a fan-out of the same traces.

## Lab 7

1. Asha's reply costs 4¢ with the prompt cache. Without it?
   **d) About 8.5¢: the 16,800 shared tokens are billed as new input**. Cached tokens cost a tenth. Caching is the biggest single cost lever.

2. Which number should the business track?
   **c) Cost per resolved conversation (≈ 16¢ for a dispute, vs ≈ 80¢ for a person)**. 3.2 replies × 4¢ ÷ 0.78 resolved: the unit that matches the outcome.

3. Six steps run one after another, each under its own P95 95 % of the time. How often are all six fast?
   **b) About 74 %**. 0.95⁶ = 0.74: each step needs roughly its P99 for the whole reply to meet a P95.

## Lab 8

1. You check an A/B test daily and stop as soon as p < 0.05. Over 10 looks, how often do you 'find' a winner that isn't there?
   **d) About 19 % of the time**. Peeking inflates false positives. Fix the horizon in advance (7 days) or use a sequential method.

2. The new model's quality is 1 point lower (interval −1.8 to −0.2), at a fifth of the cost. Margin −2 points.
   **a) Switch: the whole interval clears the non-inferiority margin**. Non-inferiority asks 'no worse than the margin?', not 'better?'. Saves ≈ $400 a day.

3. Why use a bandit for reply wordings rather than a fixed A/B split?
   **b) Traffic moves to the best wording while the test runs, so fewer customers get a weak one**. Day 1 even; then C gets 80 %, then 88 %: about 3,600 fewer weak-wording messages in 3 days.

## Lab 9

1. Thumbs-down are 2.4 % of feedback. Unhappy customers give feedback 6 % of the time, happy ones 2.5 %. True unhappy share?
   **b) About 1 %**. Weight each vote by 1 ÷ P(giving feedback): unhappy customers are over-represented in feedback.

2. On 3 Dec disputes jump from 3 % to 21 % of questions. PSI is 0.39. What does it mean for the evals?
   **c) Major shift: the test set no longer matches traffic, so add cases for what's new**. Data drift: what customers ask has changed, so the test set must too.

3. The weekly canary slips 1 point from week 30; no single week falls below the 3-sd limit. What catches it?
   **d) CUSUM, which adds up small shortfalls week after week**. Shewhart catches sudden drops (week 48); CUSUM catches the slow slide about 8 weeks in.

## Lab 10

1. A reply says "within 3 working days" where the reference says 5. BLEU 0.79, embedding similarity 1.0. What does that tell you?
   **c) Overlap and meaning scores can't see a changed number: add a rule or a correctness check**. One word changed the promise. Lexical and embedding scores reward the shared words; facts need their own check.

2. Five judges vote 3 to 2 on a reply. What should a jury setup do with it?
   **a) Send it to a person: the split itself is the signal**. Unanimous votes can be automated; split votes are where the judges are unsure, and people add most value.

3. You classify each message's intent into 12 labels. Which metric first?
   **b) Exact match on the label (accuracy), per label**. A label is right or wrong; nothing to judge. Exact match is free, instant and impossible to argue with.

## Lab 11

1. Most of the 8.5 days it takes to release prompt v13 are spent on...
   **b) The 7-day A/B test: waiting for evidence from real customers**. CI, nightly and shadow are slivers. Urgent fixes may skip the A/B, never the paired gate or the manifest.

2. Which lever is cheapest to keep, and what does turning it off cost?
   **b) The judge cache: without it, CI judging costs ≈ 6.7× more**. 85 % of CI verdicts come from the cache when only some answers change.

3. Quality drops and nobody deployed anything. Where do you look first?
   **a) Manifest hashes live and the canary (prompt drift, model drift)**. The incident playbook: restore the reviewed bundle, check the model alias (concepts 20 and 33).


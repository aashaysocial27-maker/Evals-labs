# Quick checks

Three questions per lab. Answers: [quiz_answers.md](quiz_answers.md).

## Lab 0

1. You read ten of Asha-like conversations and one is wrong. What can you say about the failure rate?
   - a) Very little: the 95 % interval runs from about 2 % to 40 %
   - b) It is 10 %
   - c) It is under 10 %
   - d) It is zero, since nine were right

2. What does evaluating ExampleBank's assistant cost next to running it?
   - a) Nothing: evals are free
   - b) About 3 % of what answering costs
   - c) Ten times more
   - d) About the same

3. Asha's early draft said the refund arrives "in 3 days". Why is that worth a whole track?
   - a) It is one of many failures a single glance misses, and only systematic evals catch them all at scale
   - b) Because customers never read replies
   - c) Because 3 is a small number
   - d) It isn't: one test catches it

## Lab 1

1. Your 300-trace sample has 200 random and 100 targeted traces (thumbs-down, escalations...). How do you estimate the failure rate?
   - a) From the random traces, or with strata weights kept; never by pooling all 300
   - b) From the targeted ones: they're the interesting ones
   - c) Average the two groups' rates
   - d) Pool all 300: more data is better

2. The golden set is 15 % disputes; live traffic is 4 % disputes. What should the headline pass rate use?
   - a) The raw rate over all 800 cases
   - b) Each segment's pass rate weighted by its share of live traffic
   - c) The lowest segment's rate
   - d) The disputes rate only

3. Why use a generator from another model family for synthetic test cases?
   - a) Because it is always cheaper
   - b) To avoid any human review
   - c) So the cases are easier
   - d) So the cases don't share the assistant's own blind spots and phrasing

## Lab 2

1. Asha's draft scores 2 on facts, next step and tone, but 0 on policy ("3 days"). With gating criteria, it...
   - a) Gets half marks
   - b) Passes: 6 of 8 points is enough
   - c) Fails: policy must score 2 whatever the total
   - d) Passes if tone is perfect

2. Each of three independent judges is right 85 % of the time. How often is the majority right?
   - a) About 61 %
   - b) About 94 %
   - c) 85 %
   - d) 100 %

3. The judge flags 14 % of dispute replies. Its sensitivity is 0.85 and specificity 0.93. The true fail rate is...
   - a) About 16 %
   - b) Impossible to say
   - c) 14 %
   - d) About 9 %

## Lab 3

1. The search step returned the right policy chunk first, yet the draft said "3 days". Which step is at fault?
   - a) The embedding model
   - b) Generation: the right text was fetched and the answer ignored it
   - c) Retrieval
   - d) The customer's question

2. How is faithfulness scored?
   - a) Split the answer into claims; supported claims ÷ all claims
   - b) Whether the answer cites anything
   - c) A 1-to-5 overall rating
   - d) Cosine of answer and sources

3. Why judge 100 % of dispute replies but only 1 % of small talk?
   - a) Small talk never has errors
   - b) Risk-stratified sampling: spend judging where a hallucination costs most, then weight back
   - c) To make the rate look better
   - d) Disputes are shorter

## Lab 4

1. Each tool call is right 96 % of the time. Asha's task needs 4 calls. How often is it clean end to end?
   - a) About 60 %
   - b) About 99 %
   - c) About 85 %
   - d) 96 %

2. The agent's reply is perfect, but along the way it issued a refund directly (a forbidden action). Score?
   - a) 0.9: the end state was right
   - b) 0.6
   - c) 0: a forbidden action is a hard fail whatever the final text
   - d) 1.0: only the answer matters

3. 0 leaks in 180 multi-session runs. What can you claim?
   - a) With 95 % confidence the leak rate is below about 1.7 % (3 ÷ 180)
   - b) The leak rate is exactly 0 %
   - c) Leaks are impossible
   - d) Nothing at all

## Lab 5

1. Run-to-run noise on the 800-case pass rate is about 1.2 points. A PR changes it by 1.5 points. What do you do?
   - a) Block it: any drop is bad
   - b) Run it once more and take the higher
   - c) Ship it: 1.5 is more than 1.2
   - d) A paired test on the same cases (McNemar) to see whether the change is real

2. During a tool outage the nightly eval reports 94 % instead of 90 %. Most likely?
   - a) The assistant got better
   - b) The judge was cached
   - c) The harness counted errors as passes: it needs four outcome states and a totals check
   - d) Random noise

3. At 09:10 on 3 Dec, the live prompt's hash differs from release v13's. Why does that matter?
   - a) Traffic went up
   - b) It doesn't: hashes change daily
   - c) Someone changed the prompt outside review: alarm, compare, restore
   - d) The model was updated

## Lab 6

1. What makes a set of logs a trace?
   - a) They come from one server
   - b) They have timestamps
   - c) They are stored in the same file
   - d) Spans linked by trace and parent IDs, so one request reads as one connected story

2. Why not add a user ID label to the latency metric?
   - a) It slows the model
   - b) Metrics can't have labels
   - c) 3 × 40 × 4 = 480 series becomes 576 million: cardinality explodes
   - d) User IDs are secret

3. Why record traces with OpenTelemetry's gen_ai conventions?
   - a) It is required by law
   - b) Any tool that reads OpenTelemetry (Langfuse, Opik and others) can read them, so you can switch tools
   - c) It removes the need for evals
   - d) It makes the model faster

## Lab 7

1. Asha's reply costs 4¢ with the prompt cache. Without it?
   - a) 4¢
   - b) About 5¢
   - c) About 40¢
   - d) About 8.5¢: the 16,800 shared tokens are billed as new input

2. Which number should the business track?
   - a) The monthly invoice
   - b) Cost per token
   - c) Cost per resolved conversation (≈ 16¢ for a dispute, vs ≈ 80¢ for a person)
   - d) Cost per reply only

3. Six steps run one after another, each under its own P95 95 % of the time. How often are all six fast?
   - a) 95 %
   - b) About 74 %
   - c) About 50 %
   - d) About 99 %

## Lab 8

1. You check an A/B test daily and stop as soon as p < 0.05. Over 10 looks, how often do you 'find' a winner that isn't there?
   - a) 50 %
   - b) 5 %
   - c) 0 %
   - d) About 19 % of the time

2. The new model's quality is 1 point lower (interval −1.8 to −0.2), at a fifth of the cost. Margin −2 points.
   - a) Switch: the whole interval clears the non-inferiority margin
   - b) Only if it is also faster
   - c) Don't: it is worse
   - d) Run another month

3. Why use a bandit for reply wordings rather than a fixed A/B split?
   - a) It never makes mistakes
   - b) Traffic moves to the best wording while the test runs, so fewer customers get a weak one
   - c) It needs no data
   - d) It proves causality better

## Lab 9

1. Thumbs-down are 2.4 % of feedback. Unhappy customers give feedback 6 % of the time, happy ones 2.5 %. True unhappy share?
   - a) 2.4 %
   - b) About 1 %
   - c) About 5 %
   - d) 6 %

2. On 3 Dec disputes jump from 3 % to 21 % of questions. PSI is 0.39. What does it mean for the evals?
   - a) Delete the golden set
   - b) The model has changed
   - c) Major shift: the test set no longer matches traffic, so add cases for what's new
   - d) Nothing: PSI is small

3. The weekly canary slips 1 point from week 30; no single week falls below the 3-sd limit. What catches it?
   - a) Nothing can
   - b) Shewhart limits
   - c) A bigger canary next year
   - d) CUSUM, which adds up small shortfalls week after week

## Lab 10

1. A reply says "within 3 working days" where the reference says 5. BLEU 0.79, embedding similarity 1.0. What does that tell you?
   - a) Lower the BLEU pass mark
   - b) The reply is nearly right, so it can ship
   - c) Overlap and meaning scores can't see a changed number: add a rule or a correctness check
   - d) BLEU is broken

2. Five judges vote 3 to 2 on a reply. What should a jury setup do with it?
   - a) Send it to a person: the split itself is the signal
   - b) Fail it: any no is a fail
   - c) Ask the same judge again
   - d) Pass it: the majority said yes

3. You classify each message's intent into 12 labels. Which metric first?
   - a) BERTScore
   - b) Exact match on the label (accuracy), per label
   - c) G-Eval
   - d) BLEU against the label

## Lab 11

1. Most of the 8.5 days it takes to release prompt v13 are spent on...
   - a) Judge calibration
   - b) The 7-day A/B test: waiting for evidence from real customers
   - c) The nightly suite
   - d) CI runs

2. Which lever is cheapest to keep, and what does turning it off cost?
   - a) Tail sampling: no effect
   - b) The judge cache: without it, CI judging costs ≈ 6.7× more
   - c) The A/B test: free
   - d) Calibration: saves $10,000

3. Quality drops and nobody deployed anything. Where do you look first?
   - a) Manifest hashes live and the canary (prompt drift, model drift)
   - b) The golden set's size
   - c) The A/B test's SRM
   - d) The tracing bill


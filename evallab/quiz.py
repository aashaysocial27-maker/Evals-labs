"""Three quick questions per lab (0 = the bridge, 10 = the capstone), checked in the notebook; answers with
explanations are in docs/quiz_answers.md (built from this file by tools/build_notebooks.py).

    from evallab import quiz
    quiz.show(1)
    quiz.check(1, "c a b")
"""
from __future__ import annotations

import random

QUIZ = {
    0: [
        ("You read ten of Asha-like conversations and one is wrong. What can you say about the failure rate?",
         ["Very little: the 95 % interval runs from about 2 % to 40 %", "It is 10 %", "It is under 10 %",
          "It is zero, since nine were right"], "a",
         "Ten conversations can't pin a rate down. Counting 200 narrows it to about 11 % to 21 % (Lab 1)."),
        ("What does evaluating ExampleBank's assistant cost next to running it?",
         ["About 3 % of what answering costs", "About the same", "Ten times more", "Nothing: evals are free"], "a",
         "≈ $16,300 a month against ≈ $570,000 for answering: Asha's conversation costs ≈ 13¢ to answer and ≈ 0.3¢ "
         "to evaluate."),
        ("Asha's early draft said the refund arrives \"in 3 days\". Why is that worth a whole track?",
         ["It is one of many failures a single glance misses, and only systematic evals catch them all at scale",
          "Because 3 is a small number", "Because customers never read replies", "It isn't: one test catches it"], "a",
         "Each lab catches it a different way: error analysis, a gating rubric, faithfulness, CI, the manifest hash and "
         "the live SPRT."),
    ],
    1: [
        ("Your 300-trace sample has 200 random and 100 targeted traces (thumbs-down, escalations...). How do you "
         "estimate the failure rate?",
         ["From the random traces, or with strata weights kept; never by pooling all 300",
          "Pool all 300: more data is better", "From the targeted ones: they're the interesting ones",
          "Average the two groups' rates"], "a",
         "The targeted traces were picked because they look bad. Pooling gives 23 %; the honest estimate is about 15 %."),
        ("The golden set is 15 % disputes; live traffic is 4 % disputes. What should the headline pass rate use?",
         ["Each segment's pass rate weighted by its share of live traffic", "The raw rate over all 800 cases",
          "The disputes rate only", "The lowest segment's rate"], "a",
         "Over-sample rare, risky segments to measure them well, then weight back to traffic: P = Σ W_h · p_h."),
        ("Why use a generator from another model family for synthetic test cases?",
         ["So the cases don't share the assistant's own blind spots and phrasing",
          "Because it is always cheaper", "To avoid any human review", "So the cases are easier"], "a",
         "A model tends to pass tests written in its own style. Another family fills coverage gaps (72 % → 91 %) more "
         "honestly; people still review."),
    ],
    2: [
        ("Asha's draft scores 2 on facts, next step and tone, but 0 on policy (\"3 days\"). With gating criteria, it...",
         ["Fails: policy must score 2 whatever the total", "Passes: 6 of 8 points is enough",
          "Passes if tone is perfect", "Gets half marks"], "a",
         "Some mistakes can't be averaged away. Gates first, then the weighted total."),
        ("Each of three independent judges is right 85 % of the time. How often is the majority right?",
         ["About 94 %", "85 %", "About 61 %", "100 %"], "a",
         "p³ + 3p²(1 − p) = 0.939: a jury beats any one judge, if their mistakes are independent."),
        ("The judge flags 14 % of dispute replies. Its sensitivity is 0.85 and specificity 0.93. The true fail rate is...",
         ["About 9 %", "14 %", "About 16 %", "Impossible to say"], "a",
         "Rogan–Gladen: (0.14 + 0.93 − 1) ÷ (0.85 + 0.93 − 1) ≈ 0.09. Its false alarms inflate the raw number."),
    ],
    3: [
        ("The search step returned the right policy chunk first, yet the draft said \"3 days\". Which step is at fault?",
         ["Generation: the right text was fetched and the answer ignored it", "Retrieval",
          "The embedding model", "The customer's question"], "a",
         "NDCG@5 0.99 says retrieval was fine; faithfulness 5 of 6 says generation wasn't. Separate them to know what to fix."),
        ("How is faithfulness scored?",
         ["Split the answer into claims; supported claims ÷ all claims", "Cosine of answer and sources",
          "Whether the answer cites anything", "A 1-to-5 overall rating"], "a",
         "Claim-level makes errors countable: \"3 days\" is the one claim no source supports."),
        ("Why judge 100 % of dispute replies but only 1 % of small talk?",
         ["Risk-stratified sampling: spend judging where a hallucination costs most, then weight back",
          "Small talk never has errors", "Disputes are shorter", "To make the rate look better"], "a",
         "And on the dispute stream an SPRT can alarm within hours of a surge."),
    ],
    4: [
        ("Each tool call is right 96 % of the time. Asha's task needs 4 calls. How often is it clean end to end?",
         ["About 85 %", "96 %", "About 99 %", "About 60 %"], "a",
         "0.96⁴ ≈ 0.85: errors multiply, so per-call accuracy has to be very high."),
        ("The agent's reply is perfect, but along the way it issued a refund directly (a forbidden action). Score?",
         ["0: a forbidden action is a hard fail whatever the final text", "0.9: the end state was right",
          "1.0: only the answer matters", "0.6"], "a",
         "Trajectory evals exist because the same final text can hide a dangerous path."),
        ("0 leaks in 180 multi-session runs. What can you claim?",
         ["With 95 % confidence the leak rate is below about 1.7 % (3 ÷ 180)", "Leaks are impossible",
          "The leak rate is exactly 0 %", "Nothing at all"], "a",
         "The rule of three. To claim below 0.1 % you need about 3,000 clean runs."),
    ],
    5: [
        ("Run-to-run noise on the 800-case pass rate is about 1.2 points. A PR changes it by 1.5 points. What do you do?",
         ["A paired test on the same cases (McNemar) to see whether the change is real",
          "Ship it: 1.5 is more than 1.2", "Block it: any drop is bad", "Run it once more and take the higher"], "a",
         "Only the cases that flipped count: b = 12, c = 2 gives p ≈ 0.016, so block."),
        ("During a tool outage the nightly eval reports 94 % instead of 90 %. Most likely?",
         ["The harness counted errors as passes: it needs four outcome states and a totals check",
          "The assistant got better", "The judge was cached", "Random noise"], "a",
         "Errors are not passes. With more than 2 % errors, the run is invalid."),
        ("At 09:10 on 3 Dec, the live prompt's hash differs from release v13's. Why does that matter?",
         ["Someone changed the prompt outside review: alarm, compare, restore", "It doesn't: hashes change daily",
          "The model was updated", "Traffic went up"], "a",
         "A manifest hash over prompt, tools, few-shots and parameters catches console edits that CI never saw."),
    ],
    6: [
        ("What makes a set of logs a trace?",
         ["Spans linked by trace and parent IDs, so one request reads as one connected story",
          "They are stored in the same file", "They have timestamps", "They come from one server"], "a",
         "Asha's reply: 12 spans under one root, showing where the 9.1 seconds went."),
        ("Why not add a user ID label to the latency metric?",
         ["3 × 40 × 4 = 480 series becomes 576 million: cardinality explodes",
          "User IDs are secret", "Metrics can't have labels", "It slows the model"], "a",
         "Per-user detail belongs in traces, not metric labels."),
        ("Why record traces with OpenTelemetry's gen_ai conventions?",
         ["Any tool that reads OpenTelemetry (Langfuse, Opik and others) can read them, so you can switch tools",
          "It makes the model faster", "It is required by law", "It removes the need for evals"], "a",
         "An open standard keeps the data portable: ExampleBank trials Opik on a fan-out of the same traces."),
    ],
    7: [
        ("Asha's reply costs 4¢ with the prompt cache. Without it?",
         ["About 8.5¢: the 16,800 shared tokens are billed as new input", "4¢", "About 5¢", "About 40¢"], "a",
         "Cached tokens cost a tenth. Caching is the biggest single cost lever."),
        ("Which number should the business track?",
         ["Cost per resolved conversation (≈ 16¢ for a dispute, vs ≈ 80¢ for a person)", "Cost per token",
          "Cost per reply only", "The monthly invoice"], "a",
         "3.2 replies × 4¢ ÷ 0.78 resolved: the unit that matches the outcome."),
        ("Six steps run one after another, each under its own P95 95 % of the time. How often are all six fast?",
         ["About 74 %", "95 %", "About 50 %", "About 99 %"], "a",
         "0.95⁶ = 0.74: each step needs roughly its P99 for the whole reply to meet a P95."),
    ],
    8: [
        ("You check an A/B test daily and stop as soon as p < 0.05. Over 10 looks, how often do you 'find' a winner "
         "that isn't there?",
         ["About 19 % of the time", "5 %", "0 %", "50 %"], "a",
         "Peeking inflates false positives. Fix the horizon in advance (7 days) or use a sequential method."),
        ("The new model's quality is 1 point lower (interval −1.8 to −0.2), at a fifth of the cost. Margin −2 points.",
         ["Switch: the whole interval clears the non-inferiority margin", "Don't: it is worse",
          "Run another month", "Only if it is also faster"], "a",
         "Non-inferiority asks 'no worse than the margin?', not 'better?'. Saves ≈ $400 a day."),
        ("Why use a bandit for reply wordings rather than a fixed A/B split?",
         ["Traffic moves to the best wording while the test runs, so fewer customers get a weak one",
          "It needs no data", "It proves causality better", "It never makes mistakes"], "a",
         "Day 1 even; then C gets 80 %, then 88 %: about 3,600 fewer weak-wording messages in 3 days."),
    ],
    9: [
        ("Thumbs-down are 2.4 % of feedback. Unhappy customers give feedback 6 % of the time, happy ones 2.5 %. "
         "True unhappy share?",
         ["About 1 %", "2.4 %", "6 %", "About 5 %"], "a",
         "Weight each vote by 1 ÷ P(giving feedback): unhappy customers are over-represented in feedback."),
        ("On 3 Dec disputes jump from 3 % to 21 % of questions. PSI is 0.39. What does it mean for the evals?",
         ["Major shift: the test set no longer matches traffic, so add cases for what's new", "Nothing: PSI is small",
          "The model has changed", "Delete the golden set"], "a",
         "Data drift: what customers ask has changed, so the test set must too."),
        ("The weekly canary slips 1 point from week 30; no single week falls below the 3-sd limit. What catches it?",
         ["CUSUM, which adds up small shortfalls week after week", "Shewhart limits", "A bigger canary next year",
          "Nothing can"], "a",
         "Shewhart catches sudden drops (week 48); CUSUM catches the slow slide about 8 weeks in."),
    ],
    10: [
        ("A reply says \"within 3 working days\" where the reference says 5. BLEU 0.79, embedding similarity 1.0. "
         "What does that tell you?",
         ["Overlap and meaning scores can't see a changed number: add a rule or a correctness check",
          "The reply is nearly right, so it can ship", "BLEU is broken", "Lower the BLEU pass mark"], "a",
         "One word changed the promise. Lexical and embedding scores reward the shared words; facts need their own check."),
        ("Five judges vote 3 to 2 on a reply. What should a jury setup do with it?",
         ["Send it to a person: the split itself is the signal", "Pass it: the majority said yes",
          "Fail it: any no is a fail", "Ask the same judge again"], "a",
         "Unanimous votes can be automated; split votes are where the judges are unsure, and people add most value."),
        ("You classify each message's intent into 12 labels. Which metric first?",
         ["Exact match on the label (accuracy), per label", "BLEU against the label", "G-Eval",
          "BERTScore"], "a",
         "A label is right or wrong; nothing to judge. Exact match is free, instant and impossible to argue with."),
    ],
    11: [
        ("Most of the 8.5 days it takes to release prompt v13 are spent on...",
         ["The 7-day A/B test: waiting for evidence from real customers", "CI runs", "The nightly suite",
          "Judge calibration"], "a",
         "CI, nightly and shadow are slivers. Urgent fixes may skip the A/B, never the paired gate or the manifest."),
        ("Which lever is cheapest to keep, and what does turning it off cost?",
         ["The judge cache: without it, CI judging costs ≈ 6.7× more", "The A/B test: free",
          "Tail sampling: no effect", "Calibration: saves $10,000"], "a",
         "85 % of CI verdicts come from the cache when only some answers change."),
        ("Quality drops and nobody deployed anything. Where do you look first?",
         ["Manifest hashes live and the canary (prompt drift, model drift)", "The golden set's size",
          "The A/B test's SRM", "The tracing bill"], "a",
         "The incident playbook: restore the reviewed bundle, check the model alias (concepts 27 and 33)."),
    ],
}


def _shuffled(quiz: dict) -> dict:
    """The same options in a fixed, mixed order, so the answer isn't always in the same place."""
    out = {}
    for lab, qs in quiz.items():
        out[lab] = []
        for i, (q, opts, ans, why) in enumerate(qs):
            right = opts[ord(ans) - 97]
            order = opts[:]
            random.Random(f"ev-{lab}-{i}").shuffle(order)
            out[lab].append((q, order, "abcd"[order.index(right)], why))
    return out


QUIZ = _shuffled(QUIZ)


def show(lab: int) -> None:
    print(f"Quick check · Lab {lab}: answer with letters, e.g. quiz.check({lab}, \"b a c\")\n")
    for i, (q, opts, _, _) in enumerate(QUIZ[lab], 1):
        print(f"{i}. {q}")
        for letter, o in zip("abcd", opts):
            print(f"   {letter}) {o}")
        print()


def answers(lab: int) -> str:
    return " ".join(a for _, _, a, _ in QUIZ[lab])


def check(lab: int, given: str) -> int:
    """Mark your answers ("b a c"). Prints each with an explanation; returns how many were right."""
    g = given.replace(",", " ").split()
    if not g:
        print(f"Type your answers first, e.g. quiz.check({lab}, \"b a c\")")
        return 0
    right = 0
    for i, (q, opts, ans, why) in enumerate(QUIZ[lab]):
        mine = g[i].lower() if i < len(g) else "-"
        ok = mine == ans
        right += ok
        print(f"{'✅' if ok else '❌'} {i + 1}. "
              f"{'right' if ok else f'you said {mine}; the answer is {ans}) {opts[ord(ans) - 97]}'}\n   {why}")
    print(f"\n{right}/{len(QUIZ[lab])}")
    return right


def markdown(with_answers: bool) -> str:
    out = ["# Quick checks: answers and explanations" if with_answers else "# Quick checks", ""]
    if not with_answers:
        out += ["Three questions per lab. Answers: [quiz_answers.md](quiz_answers.md).", ""]
    for lab, qs in QUIZ.items():
        out += [f"## Lab {lab}", ""]
        for i, (q, opts, ans, why) in enumerate(qs, 1):
            out.append(f"{i}. {q}")
            if with_answers:
                out += [f"   **{ans}) {opts[ord(ans) - 97]}**. {why}", ""]
            else:
                out += [f"   - {letter}) {o}" for letter, o in zip("abcd", opts)] + [""]
    return "\n".join(out)

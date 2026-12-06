# Lab 3 · Grounding · a 10-minute guide for managers

**Concepts covered:** 22 Answer relevance · 23 Context precision · 9 Faithfulness · 10 Hallucination detection
**You need:** the playground link. No key needed.

## Why this matters to you
Search found the right policy (NDCG 0.99), yet the draft still said "3 days": the fault was in writing, not finding. Checking every claim against its source scores the draft **5 of 6**. Live, a sequential test raised the alarm the same morning the bad prompt went out.

## 1 · Check the claims (4 min) · concept 9
Open **📎 3 · Grounding**, click **Check**: one claim has no source. Edit it to match POL-12 §3 and check again.

## 2 · Search vs writing (2 min) · concepts 22, 23
Read the relevance and ranking numbers: retrieval was fine, so the fix belongs in the prompt.

## 3 · The live alarm (4 min) · concept 10
Move **Live hallucination rate on disputes**: at double the normal rate the alarm fires within about 1.5 hours; at the normal rate it doesn't.

> **Takeaway:** check claims, not citations; watch the stream, not the weekly report.

## Questions to take back to your team
1. When an answer is wrong, can we tell whether search or the model was at fault?
2. Do we check our answers' claims against sources?
3. If hallucinations doubled this morning, when would we know?

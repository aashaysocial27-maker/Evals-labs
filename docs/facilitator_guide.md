# Facilitator guide

How to run the Evals labs with a group: what to set up, three agendas, what to say at each lab, where people get
stuck, and where the labs' numbers differ from the decks. This is the fifth track, after the
[LLM Concepts labs](https://github.com/aashaysocial27-maker/llm-concepts-labs), the
[RAG Concepts labs](https://github.com/aashaysocial27-maker/rag-concepts-labs), the
[AI System Design labs](https://github.com/aashaysocial27-maker/ai-system-design-labs) and the
[AI Agents labs](https://github.com/aashaysocial27-maker/ai-agents-labs). People who did those will recognise the
keys, the playground, the spending cap and Asha.

## Who it's for

| Group | Uses | Needs |
|---|---|---|
| **Engineers, data scientists, QA** | the Colab notebooks (Labs 0-9, then the capstone) | a Google account; Python helps |
| **Managers, product owners, risk** | the playground and the 10-15 minute guides in `docs/guides/` | a browser and the link you share |
| **Mixed rooms** | engineers drive the notebooks; managers follow the same step in the playground | both of the above |

Everything runs free with no key. The judge and the claim verifier have **offline rules** that stand in for a model,
and the traffic, labels, traces and experiments are **seeded simulations** with the decks' illustrative numbers, so
every number in the notebooks is the same on every run and can be checked. With a Claude key, pick a Claude model as
the judge (Lab 2) or the verifier (Lab 3) and Claude scores the replies instead; nothing else needs a key.

## The back-link rule

Each lab opens with a **"⬅ From earlier tracks"** box: one line per earlier concept the lab *uses*, linked to the LLM,
RAG, System Design or Agents notebook that teaches it. Nothing is re-taught. Concepts new in this track (error
analysis, human labeling, pairwise comparison, OpenTelemetry for LLMs, Langfuse, Opik, A/B testing prompts,
multi-armed bandits) have no box.

## The story amount

The Agents track's Asha disputed **₹1,200**; the Evals decks use **₹2,340**. The labs follow the decks: same customer,
same dispute (DR-4471), same transactions (T-5531, T-5532), the decks' amount. Lab 0 says so; mention it if someone
did the Agents track.

## Before the day (about 1 hour, a week ahead)

1. **Open Lab 0** in Colab and run it. Note anything your network blocks (GitHub, the API hosts).
2. **Decide on keys:** none is needed. If you want a real judge in Labs 2-3, each participant brings a Claude key
   with a limit set, or you lend one per table.
3. **The spending cap** is $2 a Python session; change it with `providers.set_budget(...)`. A Claude judge on the
   lab's examples costs well under 5¢.
4. **Start the playground** for the managers: run the "See it in the playground" cell of any lab in Colab and share
   the public link.
5. Share `docs/quizzes.md` (answers in `docs/quiz_answers.md`) and `docs/concepts.md`.

## Agendas

### Half day (3½ hours): managers and mixed rooms, in the playground

| Time | What | Notes |
|---|---|---|
| 0:00 | **Lab 0**: two replies | Ask the room to find the wrong claim before you reveal it |
| 0:20 | **Lab 1**: count, label, weight | 10 replies vs 200: the interval table |
| 0:40 | **Lab 2**: score and calibrate | The draft fails the policy gate; the judge says 14 %, the truth is 9 % |
| 1:05 | **Lab 3**: claims and the live alarm | The SPRT fires the same morning |
| 1:30 | Break | |
| 1:45 | **Lab 5**: the outage that looked green | Tick both boxes: 94 % on a broken night |
| 2:10 | **Lab 8**: peeking | 19 % false winners |
| 2:35 | **Lab 9**: drift | CUSUM sees the slow slide; Shewhart never does |
| 3:00 | **Lab 10**: pick the metric | Change "5" to "3" in the reply: BLEU stays high, the rules and correctness catch it |
| 3:15 | **Capstone** and questions to take back | |

### Two days: engineers, in the notebooks

| Day | Morning | Afternoon |
|---|---|---|
| 1 | Labs 0-3 (test set, score, grounding) | Lab 4 (agents), Lab 5 (run reliably) |
| 2 | Labs 6-7 (trace, cost and speed) | Labs 8-9, then the capstone; each table presents its design |

### One week, one lab a day (about 90 minutes each)

Labs 0+1, 2, 3, 4, 5, 6+7, 8, 9, capstone. Ask people to bring one assistant or feature from their own work to Lab 0
and design its evals as they go.

## What to say at each lab

| Lab | Open with | The moment |
|---|---|---|
| 0 | "The assistant works. Prove it, and keep proving it." | "3 days" in a fluent, polite reply |
| 1 | "Read before you score." | Pooling targeted traces overstates the rate: 23 % vs 15.5 % |
| 2 | "A judge is an instrument. Who calibrated it?" | The Rogan-Gladen correction: 14 % flagged, about 9 % real |
| 3 | "Did search fail, or did writing fail?" | NDCG 0.99, faithfulness 0.83: the fault was writing |
| 4 | "Grade the path, not just the end." | `issue_refund`: end state reached, score 0 |
| 5 | "Is a 1.5-point drop real?" | McNemar blocks PR 4412; the outage run counted as 94 % |
| 6 | "Where did the 9 seconds go?" | The user-ID label: 576 million series |
| 7 | "What does a resolved dispute cost?" | 16¢ vs 80¢ for a person |
| 8 | "When will you stop the test?" | Peeking: 19 % false winners |
| 9 | "What changed when nobody deployed?" | The slow slide: CUSUM in week 38 |
| Capstone | "Evaluation is a budget line." | Switch the A/B off: 7 days saved, the gain becomes a guess |

## Where people get stuck

- **"Is the offline judge fake?"** It's a set of rules in place of a model, so runs are repeatable. Everything around
  it (gates, juries, calibration, caching) is what you'd build around a real judge. With a key, Claude judges.
- **κ vs accuracy.** Two labellers agreeing 88 % sounds good until chance agreement (58 %) is subtracted.
- **Paired tests** confuse people who think in averages. Say: only the cases that changed carry information.
- **SPRT** looks like magic. Show the evidence row: each bad reply pushes it up, each clean one pulls it down slightly.
- **Weighting** comes back in Labs 1, 3, 6 and 9 (strata, risk sampling, tail sampling, feedback). Say so: it's the
  idea worth remembering from this track.

## Where the labs' numbers differ from the decks

The labs compute every number; most match the decks exactly. These don't, and why:

| Where | Deck | Labs | Why |
|---|---|---|---|
| Lab 1, Wilson interval | 11.2 % low end | 11.1 % | rounding |
| Lab 1, priority | 8,830 and 1,980 | 883 and 198 | the deck multiplies by 10; same ranking |
| Lab 2, plain rubric | 92 % best accuracy | 88 % at ≥ 7; 89 % with gates and weights | the labs' 400 labelled answers |
| Lab 3, relevance | 0.96 vs 0.70 | 0.51 vs 0.35 | the RAG track's toy embeddings; the gap is the point |
| Lab 3, ROC | AUC 0.93 | AUC 0.97; 0.80 catches 82 %, flags 6 % | simulated scores |
| Lab 3, SPRT alarm | about 11:40 on the chart | 11:44, after 2,632 judged replies (about 1.5 h) | one seeded stream |
| Lab 4, tool accuracy | 98.6 % after the fix | 97.2 % (0.893 end to end) | the labs fix only the 14 date errors; the deck also fixes look-alike tools |
| Lab 4, multi-turn | 88 % → 93 %, 4.6 → 4.0 turns | 87 % → 93 %, 4.7 → 4.0 | 360 simulated conversations |
| Lab 4, simulator fidelity | KS 0.21 for message length | 0.4 | the toy simulator is wordier |
| Lab 8, interleaving vs A/B | ≈ 40,000 searches | 39,000 | rounding |


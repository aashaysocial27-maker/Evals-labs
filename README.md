# Evals Labs

Hands-on labs for the **33 Evals concepts** in the Evals decks: ten Colab notebooks, one per step from choosing what
to test to monitoring a live assistant, a capstone that puts them together, and the **Evals Playground**, an app where
you score a reply, break a tool mid-run, peek at an A/B test or let a model drift, and watch which check catches it.

It's the fifth track:

1. [LLM Concepts labs](https://github.com/aashaysocial27-maker/llm-concepts-labs): what a model does with the text
   it's given.
2. [RAG Concepts labs](https://github.com/aashaysocial27-maker/rag-concepts-labs): how to give it the **right** text.
3. [AI System Design labs](https://github.com/aashaysocial27-maker/ai-system-design-labs): how to serve that to **a
   million chat turns a day**.
4. [AI Agents labs](https://github.com/aashaysocial27-maker/ai-agents-labs): how the assistant stops answering and
   starts **doing**.
5. **Evals** (this one): how to **prove** it all works, and keep proving it, at a million replies a day.

| Lab | Step | Concepts | Notebook | Manager guide |
|---|---|---|---|---|
| 0 | From Agents to evals | the bridge: reading a few vs counting; what changes; the journey | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/00_from_agents_to_evals.ipynb) | [15 minutes](docs/guides/lab00_for_managers.md) |
| 1 | Test set | 1 Error analysis · 2 Human labeling · 3 Golden datasets · 4 Synthetic test data | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/01_test_set.ipynb) | [guide](docs/guides/lab01_for_managers.md) |
| 2 | Score | 5 Rubric scoring · 6 LLM as a judge · 7 Pairwise comparison · 8 Judge calibration | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/02_score.ipynb) | [guide](docs/guides/lab02_for_managers.md) |
| 3 | Grounding | 9 Answer relevance · 10 Context precision · 11 Faithfulness · 12 Hallucination detection | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/03_grounding.ipynb) | [guide](docs/guides/lab03_for_managers.md) |
| 4 | Agents | 13 Tool call accuracy · 14 Trajectory evals · 15 Multi-turn evals · 16 Multi-session evals | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/04_agents.ipynb) | [guide](docs/guides/lab04_for_managers.md) |
| 5 | Run reliably | 17 Repeat runs for flaky results · 18 Failure handling · 19 Regression evals in CI · 20 Prompt drift checks | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/05_run_reliably.ipynb) | [guide](docs/guides/lab05_for_managers.md) |
| 6 | Trace | 21 Tracing · 22 OpenTelemetry for LLMs · 23 Langfuse · 24 Opik | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/06_trace.ipynb) | [guide](docs/guides/lab06_for_managers.md) |
| 7 | Cost & speed | 25 Cost per request · 26 P95 latency | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/07_cost_and_speed.ipynb) | [guide](docs/guides/lab07_for_managers.md) |
| 8 | Experiment | 27 A/B testing prompts · 28 A/B testing models · 29 Interleaving · 30 Multi-armed bandits | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/08_experiment.ipynb) | [guide](docs/guides/lab08_for_managers.md) |
| 9 | Monitor | 31 User feedback loops · 32 Data drift · 33 Model drift | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/09_monitor.ipynb) | [guide](docs/guides/lab09_for_managers.md) |
| 10 | Pick the metric | 42 Rule-based checks · 34 Exact match · 35 BLEU · 36 ROUGE · 38 Embedding similarity · 37 BERTScore · 44 Answer correctness · 39 G-Eval · 40 LLM juries · 41 DAG evaluation · 43 Safety evals | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/10_pick_the_metric.ipynb) | [guide](docs/guides/lab10_for_managers.md) |
| 11 | **Capstone** | the evaluation platform: release budget, monthly plan, decision register, incident playbook | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/Evals-labs/blob/main/notebooks/11_capstone.ipynb) | [reading guide](docs/guides/capstone_for_managers.md) |

Running it for a group? See the [facilitator guide](docs/facilitator_guide.md), the [quick checks](docs/quizzes.md)
([answers](docs/quiz_answers.md)) and the [concept list](docs/concepts.md).

Each notebook has ✏️ exercises with automatic checks (a reference answer steps in if yours isn't right yet, so
**Run all** always works); solved versions are in `notebooks/solutions/`. Every lab runs free with no key.

## The story

**3 December, 10:20.** Asha writes: *"PowerCo ne ₹2,340 do baar kaat liya!"* ("PowerCo took ₹2,340 twice!").
ExampleBank's assistant finds the two debits (T-5531 and T-5532), asks her to confirm, opens dispute **DR-4471**,
texts her the ID and says the refund arrives **within 5 working days** (POL-12 §3). An early draft, prompt v12, said
**"3 days"**: fluent, polite, right amount, wrong policy. Nobody noticed by reading a few replies. Each lab adds one
check that would have caught it, or something like it, at a million replies a day: the golden set, the gated
rubric, the claim check, the paired CI gate, the live alarm, the A/B test, the drift monitor.

(The Agents track's Asha disputed ₹1,200; these labs use the Evals decks' ₹2,340.)

## How the tracks link: back-links, not repeats

Students go LLM → RAG → System Design → Agents → Evals, so each lab names the earlier concepts it **uses**, and only
those:

- A **"⬅ From earlier tracks"** box opens every lab: one line per earlier concept, linked to the notebook that teaches
  it. For example, in Lab 2: *Evals 6 uses [LLM 20 · Structured outputs](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/05_model_writes.ipynb)*.
  Nothing is taught twice: click to revisit, or skip if you remember.
- Concepts that are new in this track (error analysis, human labeling, pairwise comparison, OpenTelemetry for LLMs,
  Langfuse, Opik, A/B testing prompts, multi-armed bandits) have no back-links.
- The playground shows the same box on every tab.
- [docs/concepts.md](docs/concepts.md) has the whole map: every Evals concept and the earlier concepts it builds on.
- The capstone saves its design to `eval_design.json`.

## What runs

| Choice | Cost | Notes |
|---|---|---|
| Offline judge, verifier and simulators | free | Rules stand in for the judge and the claim verifier; traffic, labels, traces and experiments are seeded simulations with the decks' illustrative numbers, so every run gives the same numbers. |
| Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 | per token | Key: `ANTHROPIC_API_KEY`. Pick a Claude model as the judge (Lab 2) or the claim verifier (Lab 3), in the notebook or the playground. Well under 5¢ for the lab's examples. |
| OpenAI, Google Gemini, xAI Grok | per token | Keys: `OPENAI_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY`, shared with the earlier tracks. |

**Keys:** save them in Colab's 🔑 Secrets under the names above, or don't: when you pick a model without a key, the
notebook asks for it (hidden input) and the playground opens its 🔑 panel. Keys typed in the playground stay in your
browser tab, in memory only. **Cost:** real API calls stop once a Python session has spent $2
(`providers.set_budget(5)` to change it).

## The playground

```python
from evallab.playground import launch
launch()        # in Colab: a public link you can share while the notebook runs
```

- **🌉 0**: the two replies; reading a few vs counting; the journey of a release.
- **🧪 1 · Test set**: failure counts and their intervals, the golden set weighted like traffic.
- **⚖️ 2 · Score**: score any reply with the gated rubric and a judge (offline or Claude); the jury; the corrected rate.
- **📎 3 · Grounding**: check claims against sources; the live hallucination alarm.
- **🛠️ 4 · Agents**: compounding tool errors, grade any trajectory, v12 vs v13 turn by turn.
- **🔁 5 · Run reliably**: repeat runs, the paired CI gate, a tool outage, a prompt edited live.
- **🔭 6 · Trace**: Asha's waterfall, tail sampling, the label that explodes the metrics.
- **💰 7 · Cost & speed**: cache hit rate, the traffic mix, queues and hedging.
- **🧫 8 · Experiment**: size an A/B test, peek at it, run the bandit.
- **📡 9 · Monitor**: PSI for question drift, Shewhart and CUSUM for model drift.
- **🎯 10 · Pick the metric**: change one word in a reply and watch eleven metrics react; the scorecard against people's labels; a priced metric plan.
- **🏁 Capstone**: pick your levers; release budget, monthly plan, blind spots and the playbook.

## Layout

```
evallab/           one module per step: testset, score (rubric, judge, pairwise, calibration), grounding,
                   agenteval, reliability, trace, cost, experiment, monitor; world (Asha's case), bridge (Lab 0),
                   capstone, concepts (with the back-links), checks for the exercises, quiz, and the playground
llmlab/, raglab/,  shared with the earlier tracks: keys, models, providers, embeddings, the earlier concept lists
sdlab/, agentlab/
notebooks/         learner notebooks (with ✏️ TODOs) and solutions/
tools/             build_notebooks.py (notebooks are built from tools/nblabs/), run_notebooks.py
docs/              guides for managers, facilitator guide, quick checks, the concept list
tests/
```

On a laptop: `pip install -r requirements-dev.txt`, then `pytest -q` and `python tools/run_notebooks.py`.

ExampleBank, Asha, PowerCo and every number here are fictional or illustrative. Model prices are from Anthropic's
documentation in December 2026 and change: check https://claude.com/pricing.

# The 44 Evals concepts and the earlier concepts they build on

Generated from `evallab/concepts.py`.

## By step

| # | Concept | Lab | Chain | In one line |
|---|---|---|---|---|
| 1 | Error analysis | 1 · Test set | Test set | Read real conversations, name the ways the assistant fails, and count them. |
| 2 | Human labeling | 1 · Test set | Test set | People mark conversations as good or bad, with a reason, so every score has a trusted reference. |
| 3 | Golden datasets | 1 · Test set | Test set | A fixed, trusted set of test conversations with known good answers. |
| 4 | Synthetic test data | 1 · Test set | Test set | Generate extra test cases with an LLM to cover rare situations and new phrasings. |
| 5 | Rubric scoring | 2 · Score | Judge | A checklist of what a good answer must contain, with points for each item. |
| 6 | LLM as a judge | 2 · Score | Judge | Use a language model to score answers against a rubric, at the speed of a computer. |
| 7 | Pairwise comparison | 2 · Score | Judge | Show the judge two answers and ask which is better, instead of grading one alone. |
| 8 | Judge calibration | 2 · Score | Judge | Check how often the judge agrees with people, and adjust it until it does. |
| 9 | Answer relevance | 3 · Grounding | Grounding | Does the answer actually address what the customer asked? |
| 10 | Context precision | 3 · Grounding | Grounding | Did the search step bring back the right documents, ranked near the top? |
| 11 | Faithfulness | 3 · Grounding | Grounding | Is every claim in the answer supported by the documents and data it was given? |
| 12 | Hallucination detection | 3 · Grounding | Grounding | Find answers that state things that are not true or not in the sources. |
| 13 | Tool call accuracy | 4 · Agents | Agent | Did the assistant call the right tool, with the right inputs? |
| 14 | Trajectory evals | 4 · Agents | Agent | Check the whole path of steps the assistant took, not only the final answer. |
| 15 | Multi-turn evals | 4 · Agents | Agent | Test a whole conversation, turn by turn, not just one question and one answer. |
| 16 | Multi-session evals | 4 · Agents | Agent | Check that the assistant remembers correctly across separate conversations, days apart. |
| 17 | Repeat runs for flaky results | 5 · Run reliably | Gate | Run each test several times, because LLM answers vary from run to run. |
| 18 | Failure handling | 5 · Run reliably | Gate | Test how the assistant behaves when tools fail, and make sure eval errors aren't counted as passes. |
| 19 | Regression evals in CI | 5 · Run reliably | Gate | Run the eval automatically on every change, and block changes that make things worse. |
| 20 | Prompt drift checks | 5 · Run reliably | Gate | Catch prompt changes that happen outside the normal review, and their effects. |
| 21 | Tracing | 6 · Trace | Observe | Record every step of a request (model calls, tools, timings) as one connected story. |
| 22 | OpenTelemetry for LLMs | 6 · Trace | Observe | An open standard for recording traces, so any tool can read them. |
| 23 | Langfuse | 6 · Trace | Observe | An open-source platform to view traces, score them and manage prompts and datasets. |
| 24 | Opik | 6 · Trace | Observe | Another open-source platform for tracing and evaluation, with built-in judge metrics. |
| 25 | Cost per request | 7 · Cost & speed | Budget | How much one answer costs: tokens, tools and everything else, per request. |
| 26 | P95 latency | 7 · Cost & speed | Budget | The time within which 95 % of requests finish: what most customers actually experience. |
| 27 | A/B testing prompts | 8 · Experiment | Experiment | Give two prompt versions to two groups of real users and compare the results. |
| 28 | A/B testing models | 8 · Experiment | Budget | Compare two models on live traffic: quality, cost and speed together. |
| 29 | Interleaving | 8 · Experiment | Experiment | Mix results from two versions in one list and let users' choices pick the winner. |
| 30 | Multi-armed bandits | 8 · Experiment | Experiment | Shift traffic towards the best version automatically while you are still testing. |
| 31 | User feedback loops | 9 · Monitor | Production | Collect what users tell you (thumbs, comments, actions) and feed it back into evals. |
| 32 | Data drift | 9 · Monitor | Production | Notice when what users ask about changes, so your tests still match reality. |
| 33 | Model drift | 9 · Monitor | Production | Notice when the model's behaviour changes even though your prompt and data did not. |
| 34 | Exact match | 10 · Pick the metric | Metric | Is the output exactly the expected one, after normalising? Ideal for labels and IDs. |
| 35 | BLEU | 10 · Pick the metric | Metric | How many of the output's short phrases also appear in the reference (precision-minded). |
| 36 | ROUGE | 10 · Pick the metric | Metric | How much of the reference's words and phrases the output covers (recall-minded). |
| 37 | BERTScore | 10 · Pick the metric | Metric | Match each word to its closest word on the other side using word vectors, then average. |
| 38 | Embedding similarity | 10 · Pick the metric | Metric | Cosine between one vector for the output and one for the reference. |
| 39 | G-Eval | 10 · Pick the metric | Metric | A judge writes evaluation steps for a criterion, follows them, and gives a probability-weighted score. |
| 40 | LLM juries | 10 · Pick the metric | Metric | Several judges vote; the majority decides and a split vote goes to a person. |
| 41 | DAG evaluation | 10 · Pick the metric | Metric | A graph of small yes/no questions; the first 'no' sets the score and the reason. |
| 42 | Rule-based checks | 10 · Pick the metric | Metric | Deterministic checks (patterns, schemas, lengths): free, instant and explainable. |
| 43 | Safety evals | 10 · Pick the metric | Metric | Attack prompts run on every release, reported as an unsafe rate with its range. |
| 44 | Answer correctness | 10 · Pick the metric | Metric | Does the answer state the reference facts without contradicting them? |

## Chains

- **Test set** (1 → 2 → 3 → 4): From real failures to a test set you can trust.
- **Judge** (5 → 6 → 7 → 8): From a checklist to a judge that agrees with people.
- **Grounding** (9 → 10 → 11 → 12): From "on topic" to "every claim has a source".
- **Agent** (13 → 14 → 15 → 16): From one tool call to a whole relationship over days.
- **Gate** (17 → 18 → 19 → 20): From a noisy score to a gate that blocks bad releases.
- **Observe** (21 → 22 → 23 → 24): From one request's story to a platform the whole team uses.
- **Budget** (25 → 26 → 28): Quality is not enough: it must be affordable and fast.
- **Experiment** (27 → 29 → 30): From offline scores to proof with real customers.
- **Production** (31 → 32 → 33): Keeping the eval true as the world changes.
- **Metric** (42 → 34 → 35 → 36 → 38 → 37 → 44 → 39 → 40 → 41 → 43): From "what could go wrong?" to the cheapest metric that catches it.

## Bridge from the LLM, RAG, System Design and AI Agents tracks

| Evals concept | Builds on | How |
|---|---|---|
| 1 · Error analysis | new in this track | |
| 2 · Human labeling | new in this track | |
| 3 · Golden datasets | [LLM 1 · Model selection](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | you chose a model on a fixed test set; a golden set is that set, kept trusted and versioned |
| 3 · Golden datasets | [Agents 38 · Harness engineering](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/09_production.ipynb) (Agents Lab 9) | the agent's eval ladder ran on fixed tasks; this is where those tasks come from |
| 4 · Synthetic test data | [LLM 8 · Few-shot examples](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/02_build_the_prompt.ipynb) (LLM Lab 2) | the generator is prompted with a few real cases as examples |
| 5 · Rubric scoring | [LLM 7 · Prompt engineering](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/02_build_the_prompt.ipynb) (LLM Lab 2) | a rubric is a prompt: each criterion is written so a model and a person read it the same way |
| 6 · LLM as a judge | [LLM 20 · Structured outputs](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/05_model_writes.ipynb) (LLM Lab 5) | the judge returns a structured verdict (reason first, then the score) |
| 6 · LLM as a judge | [LLM 21 · Hallucinations](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/06_check_the_answer.ipynb) (LLM Lab 6) | the judge is a model too, so it can be wrong: that's why it is calibrated |
| 7 · Pairwise comparison | new in this track | |
| 8 · Judge calibration | [Agents 1 · Intent classification](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/01_understand.ipynb) (Agents Lab 1) | the intent classifier's confidence was calibrated the same way: compare with people's labels |
| 9 · Answer relevance | [RAG 6 · Embeddings](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | relevance embeds the question and a question regenerated from the answer |
| 9 · Answer relevance | [RAG 7 · Cosine similarity](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | and compares them with cosine similarity |
| 10 · Context precision | [RAG 20 · Recall@k](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/07_measure.ipynb) (RAG Lab 7) | recall@k asks whether the needed chunk is in the top k; precision asks how high |
| 10 · Context precision | [RAG 21 · MRR & nDCG](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/07_measure.ipynb) (RAG Lab 7) | NDCG and MRR are the same ranking measures, now run on every judged reply |
| 10 · Context precision | [RAG 16 · Reranking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/05_retrieve_and_rank.ipynb) (RAG Lab 5) | the reranker is the step whose ranking this scores |
| 11 · Faithfulness | [LLM 22 · Grounding with IDs](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/06_check_the_answer.ipynb) (LLM Lab 6) | every claim is checked against the source IDs the answer was given |
| 11 · Faithfulness | [RAG 17 · Citations](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/06_answer_and_cite.ipynb) (RAG Lab 6) | a citation is only useful if the cited chunk supports the claim |
| 12 · Hallucination detection | [LLM 21 · Hallucinations](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/06_check_the_answer.ipynb) (LLM Lab 6) | a hallucination is what you met in the LLM track; here it is counted on live traffic |
| 13 · Tool call accuracy | [Agents 3 · Tool calling](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/02_use_tools.ipynb) (Agents Lab 2) | a tool call is the model asking your code to run a function: this checks the request |
| 13 · Tool call accuracy | [Agents 5 · Tool call validation](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/02_use_tools.ipynb) (Agents Lab 2) | validation blocked bad calls at run time; tool call accuracy counts them across a test set |
| 14 · Trajectory evals | [Agents 14 · The agent loop](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/04_loop_and_plan.ipynb) (Agents Lab 4) | the trajectory is the agent loop's steps, read back in order |
| 14 · Trajectory evals | [Agents 19 · Stop conditions](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/04_loop_and_plan.ipynb) (Agents Lab 4) | a stop condition that fires late shows up as extra steps |
| 14 · Trajectory evals | [Agents 42 · Human in the loop](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/09_production.ipynb) (Agents Lab 9) | skipping the human approval is a forbidden step that scores 0 |
| 15 · Multi-turn evals | [Agents 21 · Short-term memory](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/05_context.ipynb) (Agents Lab 5) | short-term memory must carry the amount and the date from turn 1 to turn 4 |
| 16 · Multi-session evals | [Agents 23 · Long-term memory](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/06_recall.ipynb) (Agents Lab 6) | long-term memory is what a second conversation, days later, should recall |
| 16 · Multi-session evals | [Agents 30 · Validate memory before saving](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/07_remember.ipynb) (Agents Lab 7) | a memory saved without validation is what leaks into the next session |
| 17 · Repeat runs for flaky results | [LLM 19 · Temperature & top-p](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/05_model_writes.ipynb) (LLM Lab 5) | temperature and sampling are why the same case can pass, then fail |
| 18 · Failure handling | [SD 20 · Timeouts](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/06_survive_failure.ipynb) (SD Lab 6) | a timed-out tool is a test case, not a crash of the eval |
| 18 · Failure handling | [SD 22 · Model fallbacks](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/06_survive_failure.ipynb) (SD Lab 6) | the fallback reply is what the eval checks when the tool fails |
| 18 · Failure handling | [Agents 7 · Tool execution workflows](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/02_use_tools.ipynb) (Agents Lab 2) | retries with idempotency keys mean a retried tool call must not open a second dispute |
| 19 · Regression evals in CI | [Agents 38 · Harness engineering](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/09_production.ipynb) (Agents Lab 9) | the harness was tested on every change; CI makes that automatic and blocking |
| 20 · Prompt drift checks | [LLM 6 · System prompts](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/02_build_the_prompt.ipynb) (LLM Lab 2) | the system prompt is the thing that drifts; its hash is in every trace |
| 21 · Tracing | [Agents 15 · ReAct pattern](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/04_loop_and_plan.ipynb) (Agents Lab 4) | each thought and action the agent logged becomes a span |
| 22 · OpenTelemetry for LLMs | new in this track | |
| 23 · Langfuse | new in this track | |
| 24 · Opik | new in this track | |
| 25 · Cost per request | [LLM 13 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | cost per request starts from tokens × price |
| 25 · Cost per request | [LLM 17 · Prompt caching](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | a cached prefix is billed at a tenth, which changes the cost per reply |
| 25 · Cost per request | [SD 27 · Cost optimization](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/07_scale_and_spend.ipynb) (SD Lab 7) | the levers that cut cost are the ones from System Design; this measures them per request |
| 26 · P95 latency | [SD 18 · Time to first token](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/05_stream_back.ipynb) (SD Lab 5) | time to first token is the first part of the wait |
| 26 · P95 latency | [SD 12 · Throughput vs latency](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/04_serve_the_model.ipynb) (SD Lab 4) | the busier the servers, the longer the tail: the throughput vs latency trade-off |
| 27 · A/B testing prompts | new in this track | |
| 28 · A/B testing models | [LLM 1 · Model selection](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | model selection offline becomes a live test on real traffic |
| 28 · A/B testing models | [SD 5 · Model routing](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/02_gateway_and_route.ipynb) (SD Lab 2) | the router sends each arm's share of traffic to its model |
| 29 · Interleaving | [RAG 16 · Reranking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/05_retrieve_and_rank.ipynb) (RAG Lab 5) | two rankers' result lists are interleaved, like two rerankers' outputs |
| 30 · Multi-armed bandits | new in this track | |
| 31 · User feedback loops | [RAG 17 · Citations](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/06_answer_and_cite.ipynb) (RAG Lab 6) | a thumbs-down on an answer points to the cited chunk that misled it |
| 32 · Data drift | [RAG 6 · Embeddings](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | drift in what people ask can be measured on embeddings, not only on intent labels |
| 32 · Data drift | [Agents 1 · Intent classification](https://colab.research.google.com/github/aashaysocial27-maker/ai-agents-labs/blob/main/notebooks/01_understand.ipynb) (Agents Lab 1) | the intent classifier's labels give the distribution to compare |
| 33 · Model drift | [LLM 1 · Model selection](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | pin a dated model version, as in model selection, so a silent change can be caught |
| 34 · Exact match | new in this track | |
| 35 · BLEU | new in this track | |
| 36 · ROUGE | new in this track | |
| 37 · BERTScore | [RAG 6 · Embeddings](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | one vector per word instead of one per text: the matching is what's new |
| 38 · Embedding similarity | [RAG 6 · Embeddings](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | the same embeddings that find chunks now compare an answer with its reference |
| 38 · Embedding similarity | [RAG 7 · Cosine similarity](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | and the score is the same cosine similarity |
| 39 · G-Eval | new in this track | |
| 40 · LLM juries | new in this track | |
| 41 · DAG evaluation | new in this track | |
| 42 · Rule-based checks | [LLM 20 · Structured outputs](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/05_model_writes.ipynb) (LLM Lab 5) | a schema check on a structured output is the simplest rule there is |
| 43 · Safety evals | [LLM 21 · Hallucinations](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/06_check_the_answer.ipynb) (LLM Lab 6) | an unsafe answer is checked like a hallucination: counted on a fixed set, with a range |
| 44 · Answer correctness | [RAG 20 · Recall@k](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/07_measure.ipynb) (RAG Lab 7) | search can find the evidence (a hit) and the answer still get the fact wrong |

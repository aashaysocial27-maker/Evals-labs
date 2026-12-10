"""Lab 3 · Grounding: answer relevance (Evals 9), context precision (10), faithfulness (11), hallucination detection
(10)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "03_grounding"

CELLS = [
    md(f"""
# Lab 3 · Grounding

{colab_badge(NAME)}

**Time:** about 55 minutes · **Level:** intermediate · **Runs:** free offline; optional Claude verifier

A reply can be fluent and on topic and still wrong. This lab checks, in order: does it answer the question? Did the
search bring back the right text, near the top? Is **every claim** backed by a source? And, live: are
hallucinations rising right now?
"""),
    concept_header(3),
    md("## Setup"),
    code(SETUP),
    code('''from evallab import checks, grounding, world
# What: Load the course helpers: checks, grounding tools and the bank's pretend world. Why: they let you check whether answers stick to the sources.'''),
    md(f"""
## Part A · Does it answer the question? {concept_tag(9)}

Write three questions the reply would answer, embed them and the real question, and average the cosines. An
off-topic reply (about autopay setup) scores lower than Asha's.
"""),
    code('''for name, a in [("final", world.FINAL), ("off topic", world.OFF_TOPIC)]:
    # What: Try the final answer and an off-topic one. Why: relevance should tell them apart.
    r = grounding.relevance(world.ASHA, a)
    # What: Score how relevant the answer is to Asha's question. Why: an answer must address what was asked.
    print(f"{name:10} relevance {r['relevance']}  cosines {r['cosines']}")
    # What: Print the relevance score and the similarities behind it. Why: see why it scored as it did.'''),
    md("""
These are the RAG track's toy embeddings, so the numbers are lower than a real model's (the deck: 0.96 vs 0.70); the
gap is what matters. Choose the threshold on a ROC curve against 400 people's labels (scores from a real embedding
model, simulated):
"""),
    code('''r = grounding.roc()
# What: Measure how well relevance separates good from bad answers (ROC). Why: a measure is only useful if it separates them.
print("AUC:", r["AUC"])   # What: Print the area under the curve. Why: 1 is perfect, 0.5 is guessing.
display(pd.DataFrame(r["thresholds"]))
# What: Show catches and false alarms at each threshold. Why: choose where to draw the line.'''),
    md("""
At **0.80** it catches about 82 % of off-topic replies and wrongly flags 6 % of good ones; at 0.85 it catches more and
flags far more. Relevance is a cheap first filter: necessary, not sufficient.

## Part B · Did search bring back the right text? {concept_tag(10)}

Asha's top 5 chunks, graded by people (2 = answers it, 1 = related, 0 = no):
"""),
    code('''display(pd.DataFrame(grounding.asha_chunks()))
# What: Show the chunks retrieved for Asha and how relevant each is. Why: a wrong answer often starts with wrong documents.'''),
    md("""
**✏️ Exercise 1 · NDCG.** DCG = Σ (2^rel − 1) / log₂(position + 1); NDCG divides by the DCG of the same grades
sorted best first. Write `ndcg(rels)`, rounded to 2 (0 if the ideal DCG is 0).
"""),
    code('''import math   # What: Load the maths tools. Why: for logarithms.

def ndcg(rels):
    # What: Define nDCG: how good a ranking is compared with the best possible. Why: rewards putting the most relevant chunks first.
    d = sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(rels))
    # What: Add up each chunk's value, discounted by its position. Why: lower places count less.
    ideal = sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(sorted(rels, reverse=True)))
    # What: Do the same for the best possible order. Why: the score to compare against.
    return round(d / ideal, 2) if ideal else 0.0
    # What: Divide the two, or 0 if nothing was relevant. Why: 1 means the ranking is perfect.

ndcg = checks.check_ndcg(ndcg)   # What: Check your function. Why: the result below depends on it.
print("Asha:", ndcg([2, 2, 0, 1, 0]))   # What: Print Asha's nDCG. Why: how good her search results were.
print(grounding.ranking_metrics([2, 2, 0, 1, 0]))   # What: Print other ranking measures. Why: compare them.''',
         '''import math   # What: Load the maths tools. Why: for logarithms.

def ndcg(rels):
    # What: Define nDCG: how good a ranking is compared with the best possible. Why: rewards putting the most relevant chunks first.
    raise NotImplementedError   # ✏️ DCG ÷ ideal DCG, rounded to 2
    # What: Your turn: divide the ranking's value by the ideal ranking's value. Why: rewards putting the most relevant chunks first.

ndcg = checks.check_ndcg(ndcg)   # What: Check your function. Why: the result below depends on it.
print("Asha:", ndcg([2, 2, 0, 1, 0]))   # What: Print Asha's nDCG. Why: how good her search results were.
print(grounding.ranking_metrics([2, 2, 0, 1, 0]))   # What: Print other ranking measures. Why: compare them.'''),
    md("""
NDCG@5 **0.99**, context precision (graded AP) **0.95**, MRR 1, recall@5 1. Retrieval was fine. So when the draft
said "3 days", the fault was in **generation**:
"""),
    code('''print(grounding.diagnose(retrieval_ok=True, answer_faithful=False))
# What: Print the diagnosis when search was fine but the answer wasn't faithful. Why: tells you which part to fix.'''),
    md(f"""
## Part C · Is every claim backed? {concept_tag(11)}

Split the reply into claims and check each against the sources: the five policy chunks and what the tools returned.
"""),
    code('''for name, claims in [("draft", world.DRAFT_CLAIMS), ("final", world.FINAL_CLAIMS)]:
    # What: Check the draft and final answers claim by claim. Why: every claim must be backed by a source.
    r = grounding.faithfulness(claims)
    # What: Check each claim against the sources. Why: one unsupported claim can mislead a customer.
    print(f"{name}: {r['supported']} of {r['total']} supported → faithfulness {r['faithfulness']}")
    # What: Print how many are supported, and the faithfulness score. Why: the share of the answer you can trust.
    display(pd.DataFrame(r["claims"]))   # What: Show each claim and its verdict. Why: see which one is wrong.'''),
    md("""
Draft **5 of 6 = 0.83**: no source says "3 days". Final 6 of 6. The offline verifier checks numbers, IDs and shared
words; with a Claude key, set `VERIFIER = "haiku"` and Claude verifies each claim instead.
"""),
    code('''VERIFIER = "offline"          # "haiku" with a Claude key
# What: Choose the verifier: offline, or a Claude model with a key. Why: a model can check claims at scale.
r = grounding.verify_claims(world.DRAFT_CLAIMS, VERIFIER)
# What: Verify the draft's claims. Why: compare with the offline check.
print(r["verified_by"], "→", r["faithfulness"])
# What: Print who verified and the faithfulness. Why: real model or demo.
display(pd.DataFrame(grounding.verifier_cost()))
# What: Show what verifying costs. Why: checking every claim of every answer adds up.'''),
    md("""
A small NLI model screens every claim almost free; the LLM verifies only the uncertain quarter (numbers, dates):
0.045¢ instead of 0.18¢ per reply.

## Part D · Hallucinations, live {concept_tag(12)}

You can't judge a million replies a day. Judge by risk, then weight back:
"""),
    code('''r = grounding.risk_strata()
# What: Sample replies by risk level for checking. Why: check risky answers more, cheap ones less.
display(pd.DataFrame(r["rows"]))   # What: Show each risk level's sample. Why: where the checking effort goes.
print("judged a day:", r["judged a day"], "· overall rate:", r["overall rate (weighted back)"])
# What: Print how many are judged a day and the overall rate. Why: weighted back to the true traffic mix.
print("judged replies needed to see 0.3 % → 0.6 %:", grounding.sample_size(0.003, 0.006))
# What: Print how many judged replies are needed to spot 0.3% becoming 0.6%. Why: small rates need big samples to watch.'''),
    md("""
Seeing the dispute rate double from 0.3 % to 0.6 % with a weekly report needs about 7,800 judged replies. A
**sequential test (SPRT)** watches the stream instead: each hallucination adds +0.69 of evidence, each clean reply
−0.003; it alarms at ln 19 ≈ 2.94. On 3 Dec, the "3 days" edit went live at 10:10:
"""),
    code('''r = grounding.sprt_stream()
# What: Watch a live stream of replies with a sequential test (SPRT). Why: raise the alarm as soon as the evidence is clear, not at the end of the week.
print({k: v for k, v in r.items() if k != "path"})   # What: Print the outcome. Why: when it decided, and what.
display(pd.DataFrame(r["path"]).iloc[::6].set_index("replies").T)       # the evidence as it builds up
# What: Show how the evidence built up. Why: see it cross the alarm line.'''),
    md("""
The alarm fires the same morning, after about 2,600 judged dispute replies (the average is about 2,500). At the
normal rate the evidence keeps falling back and the test restarts; a 5 % false-alarm chance per test means the
on-call person confirms before rolling back.
"""),
    code('''print({k: v for k, v in grounding.sprt_stream(true_rate=0.003).items() if k != "path"})
# What: Run the same test when the true rate is fine (0.3%). Why: it should stay quiet, not raise false alarms.'''),
    *playground("📎 3 · Grounding", "Edit a claim and see faithfulness change; move the SPRT's rates."),
    md("""
## Questions to take back
1. When an answer is wrong, can we tell whether search or the model was at fault?
2. Do we check the claims in our answers against the sources, or only that a source is cited?
3. If hallucinations doubled this morning, when would we know?
"""),
    *quick_check(3),
]

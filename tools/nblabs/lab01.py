"""Lab 1 · Test set: error analysis (Evals 2), human labeling (26), golden datasets (1), synthetic test data (5)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "01_test_set"

CELLS = [
    md(f"""
# Lab 1 · Test set

{colab_badge(NAME)}

**Time:** about 60 minutes · **Level:** beginner · **Runs:** free, no key needed

Before scoring anything you need to know **what to test**. This lab reads real conversations to find how the
assistant fails, has people label them, builds a trusted golden set weighted like live traffic, and fills its gaps
with generated cases.
"""),
    concept_header(1),
    md("## Setup"),
    code(SETUP),
    code('''from evallab import checks, testset, world'''),
    md(f"""
## Part A · Read, name, count {concept_tag(2)}

This month's sample: **200 random traces** (to estimate rates) plus **100 targeted** ones: thumbs-down, escalations,
long conversations, new intents (to discover new failures). Each gets its first failure, using a codebook.
"""),
    code('''display(pd.DataFrame(testset.CODEBOOK))
display(pd.DataFrame(testset.rates_table()))'''),
    md("""
"Wrong refund time" is 31 of the 200 random traces: **15.5 %**. How sure is that?

**✏️ Exercise 1 · Wilson interval.** Better than *p ± 1.96 × SE* for small samples. Write `wilson(k, n)` returning
`(low, high)`, each rounded to 3 places, with z = 1.96:
centre = (p + z²/2n) / (1 + z²/n), half = z·√(p(1−p)/n + z²/4n²) / (1 + z²/n).
"""),
    code('''import math

def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (round(centre - half, 3), round(centre + half, 3))

wilson = checks.check_wilson(wilson)
print("wrong refund time, 31 of 200:", wilson(31, 200))''',
         '''import math

def wilson(k, n, z=1.96):
    raise NotImplementedError   # ✏️ (centre − half, centre + half), rounded to 3

wilson = checks.check_wilson(wilson)
print("wrong refund time, 31 of 200:", wilson(31, 200))'''),
    md("""
**11.1 % to 21.2 %** (the deck rounds the low end to 11.2 %). Now the trap: the targeted traces were *chosen*
because they look bad. Pooling all 300 overstates the rate; keeping the strata weights doesn't.
"""),
    code('''display(pd.DataFrame(testset.stratified_rate()))'''),
    md("""
Then **prioritise by expected harm**: share × severity × reach. A rare failure that moves money can outrank a
frequent tone problem.
"""),
    code('''display(pd.DataFrame(testset.priority_table()))'''),
    md("""
At scale nobody reads 50,000 judge notes one by one: embed them, group them, and read a few from each group. Here
each note goes to its nearest codebook entry (the RAG track's toy embeddings, so a few land in odd places: a real
embedding model does better):
"""),
    code('''display(pd.DataFrame(testset.group_notes()))'''),
    md(f"""
## Part B · People's labels, and how far to trust them {concept_tag(26)}

Two people label the same 400 traces and agree 88 % of the time; by chance alone they'd agree 58 %. Cohen's κ
measures agreement beyond chance, and it has an error bar too:
"""),
    code('''print(testset.kappa_se(0.88, 0.58, 400))'''),
    md("""
κ = 0.71 ± 0.08. To get ± 0.05 you need about 920 labels: about 46 hours of two people's time. With more than two
labellers, and some labels missing, use **Krippendorff's α**:
"""),
    code('''units = testset.label_set()
print("three labellers, 40 traces:", units[:4], "...")
print("Krippendorff's alpha:", round(testset.krippendorff_alpha(units), 2))'''),
    md("""
Labels are expensive, so spend them where they teach most: on the traces the judge is least sure about. Asha's
draft scored p(pass) = 0.52: exactly the kind of case people should see.
"""),
    code('''print(testset.active_queue())'''),
    md(f"""
## Part C · The golden set {concept_tag(1)}

Golden v7: 800 trusted cases, labelled by people, with known good answers. Asha's conversation is one of them:
"""),
    code('''print(testset.asha_case())
display(pd.DataFrame(testset.STRATA, columns=["segment", "share of live traffic", "pass rate", "golden cases"]))'''),
    md("""
Disputes are 15 % of the golden set but only 4 % of live traffic: over-sampled on purpose, to measure them well.
The headline number must weight them back.

**✏️ Exercise 2 · Weighted pass rate.** `strata` is a list of `(segment, traffic share, pass rate)`. Return
Σ share × pass rate, rounded to 3 places.
"""),
    code('''def weighted_pass_rate(strata):
    return round(sum(w * p for _, w, p in strata), 3)

weighted_pass_rate = checks.check_weighted_pass_rate(weighted_pass_rate)
print(weighted_pass_rate([(s, w, p) for s, w, p, _ in testset.STRATA]))
print(testset.weighted_pass_rate())''',
         '''def weighted_pass_rate(strata):
    raise NotImplementedError   # ✏️ Σ traffic share × pass rate, rounded to 3

weighted_pass_rate = checks.check_weighted_pass_rate(weighted_pass_rate)
print(weighted_pass_rate([(s, w, p) for s, w, p, _ in testset.STRATA]))
print(testset.weighted_pass_rate())'''),
    md("""
**0.879** weighted vs 0.886 raw. If you were choosing case counts from scratch, **Neyman allocation** puts cases
where traffic is large and results are uncertain; you'd then add disputes back deliberately, because they are where
a mistake costs most:
"""),
    code('''display(pd.DataFrame(testset.neyman()))'''),
    md("""
One more check: golden text that leaked into a prompt measures **memory, not skill**. A few-shot example in the
prompt shares most of its 8-word sequences with GD-0412, the golden case built from conversations like Asha's:
"""),
    code('''display(pd.DataFrame(testset.contamination()))'''),
    md(f"""
## Part D · Filling the gaps {concept_tag(5)}

The golden set covers 86 of 120 (intent × style) clusters. A generator from **another model family** writes cases for
the gaps; then validate, de-duplicate and drop the too-easy ones.
"""),
    code('''r = testset.synthetic_pipeline()
display(pd.DataFrame(r["funnel"]))
print("yield:", r["yield"])
display(pd.DataFrame(r["coverage"]))
display(pd.DataFrame(r["kept"][:5])[["id", "intent", "style", "question", "expected"]])'''),
    md("""
1,000 generated → 820 valid → 700 unique → **640 kept** (64 %), and coverage goes from **72 % to 91 %**. The last 11
clusters (voice transcripts, elderly customers) the generator never managed: those need real examples, which is
Lab 9's feedback loop.
"""),
    *playground("🧪 1 · Test set", "Change the failure counts and the strata; watch the intervals and the weighted rate."),
    md("""
## Questions to take back
1. When did someone last read 200 of our assistant's conversations and count the failures?
2. Who labels our test cases, and how often do two of them agree?
3. Does our test set look like this month's traffic, or last year's?
"""),
    *quick_check(1),
]

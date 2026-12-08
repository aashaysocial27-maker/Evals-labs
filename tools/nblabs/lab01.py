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
    code('''# Load the course helpers: checks, test set tools and the bank's pretend world.
#   Why: a good test set is the base of every eval.
from evallab import checks, testset, world'''),
    md(f"""
## Part A · Read, name, count {concept_tag(2)}

This month's sample: **200 random traces** (to estimate rates) plus **100 targeted** ones: thumbs-down, escalations,
long conversations, new intents (to discover new failures). Each gets its first failure, using a codebook.
"""),
    code('''# Show the codebook: each kind of failure with its definition.
#   Why: everyone must label failures the same way.
display(pd.DataFrame(testset.CODEBOOK))
# Show how often each failure happens.
#   Why: fix the most common and most harmful first.
display(pd.DataFrame(testset.rates_table()))'''),
    md("""
"Wrong refund time" is 31 of the 200 random traces: **15.5 %**. How sure is that?

**✏️ Exercise 1 · Wilson interval.** Better than *p ± 1.96 × SE* for small samples. Write `wilson(k, n)` returning
`(low, high)`, each rounded to 3 places, with z = 1.96:
centre = (p + z²/2n) / (1 + z²/n), half = z·√(p(1−p)/n + z²/4n²) / (1 + z²/n).
"""),
    code('''# Load the maths tools.
#   Why: for the square root.
import math

# Define the Wilson interval: the likely range of a true rate.
#   Why: a rate from a sample is uncertain; the range says how much.
def wilson(k, n, z=1.96):
    # The observed share.
    #   Why: the starting point.
    p = k / n
    # The centre of the range, pulled slightly towards 50%.
    #   Why: works well even for small samples and rates near 0 or 100%.
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    # Half the width of the range.
    #   Why: how far either side the true rate may lie.
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    # Return the low and high ends.
    #   Why: the range to report.
    return (round(centre - half, 3), round(centre + half, 3))

# Check your function.
#   Why: the result below depends on it.
wilson = checks.check_wilson(wilson)
# Print the range for 31 wrong refund times out of 200.
#   Why: report a range, not a single number.
print("wrong refund time, 31 of 200:", wilson(31, 200))''',
         '''# Load the maths tools.
#   Why: for the square root.
import math

# Define the Wilson interval: the likely range of a true rate.
#   Why: a rate from a sample is uncertain; the range says how much.
def wilson(k, n, z=1.96):
    # Your turn: work out the Wilson interval.
    #   Why: a rate from a sample is uncertain; the range says how much.
    raise NotImplementedError   # ✏️ (centre − half, centre + half), rounded to 3

# Check your function.
#   Why: the result below depends on it.
wilson = checks.check_wilson(wilson)
# Print the range for 31 wrong refund times out of 200.
#   Why: report a range, not a single number.
print("wrong refund time, 31 of 200:", wilson(31, 200))'''),
    md("""
**11.1 % to 21.2 %** (the deck rounds the low end to 11.2 %). Now the trap: the targeted traces were *chosen*
because they look bad. Pooling all 300 overstates the rate; keeping the strata weights doesn't.
"""),
    code('''# Show the failure rate measured by segment and combined.
#   Why: sampling each segment gives a fairer overall rate.
display(pd.DataFrame(testset.stratified_rate()))'''),
    md("""
Then **prioritise by expected harm**: share × severity × reach. A rare failure that moves money can outrank a
frequent tone problem.
"""),
    code('''# Show failures ranked by how often and how badly they hurt.
#   Why: decide what to fix first.
display(pd.DataFrame(testset.priority_table()))'''),
    md("""
At scale nobody reads 50,000 judge notes one by one: embed them, group them, and read a few from each group. Here
each note goes to its nearest codebook entry (the RAG track's toy embeddings, so a few land in odd places: a real
embedding model does better):
"""),
    code('''# Show notes on each group of customers.
#   Why: some groups fail more, which a single average hides.
display(pd.DataFrame(testset.group_notes()))'''),
    md(f"""
## Part B · People's labels, and how far to trust them {concept_tag(26)}

Two people label the same 400 traces and agree 88 % of the time; by chance alone they'd agree 58 %. Cohen's κ
measures agreement beyond chance, and it has an error bar too:
"""),
    code('''# Print the uncertainty of the agreement between labellers (kappa).
#   Why: if labellers disagree, the labels can't be trusted.
print(testset.kappa_se(0.88, 0.58, 400))'''),
    md("""
κ = 0.71 ± 0.08. To get ± 0.05 you need about 920 labels: about 46 hours of two people's time. With more than two
labellers, and some labels missing, use **Krippendorff's α**:
"""),
    code('''# Get 40 answers labelled by three people.
#   Why: to measure how much they agree.
units = testset.label_set()
# Print the first few.
#   Why: see what the labels look like.
print("three labellers, 40 traces:", units[:4], "...")
# Print the agreement score (Krippendorff's alpha).
#   Why: works for any number of labellers and missing labels.
print("Krippendorff's alpha:", round(testset.krippendorff_alpha(units), 2))'''),
    md("""
Labels are expensive, so spend them where they teach most: on the traces the judge is least sure about. Asha's
draft scored p(pass) = 0.52: exactly the kind of case people should see.
"""),
    code('''# Print the queue of answers to label next (active learning).
#   Why: label the most informative cases first to save labelling time.
print(testset.active_queue())'''),
    md(f"""
## Part C · The golden set {concept_tag(1)}

Golden v7: 800 trusted cases, labelled by people, with known good answers. Asha's conversation is one of them:
"""),
    code('''# Print Asha's case.
#   Why: a real example of a segment.
print(testset.asha_case())
# Show each segment's share of traffic, pass rate and number of test cases.
#   Why: the test set must reflect real traffic.
display(pd.DataFrame(testset.STRATA, columns=["segment", "share of live traffic", "pass rate", "golden cases"]))'''),
    md("""
Disputes are 15 % of the golden set but only 4 % of live traffic: over-sampled on purpose, to measure them well.
The headline number must weight them back.

**✏️ Exercise 2 · Weighted pass rate.** `strata` is a list of `(segment, traffic share, pass rate)`. Return
Σ share × pass rate, rounded to 3 places.
"""),
    code('''# Define the pass rate weighted by traffic.
#   Why: a segment's results should count as much as its traffic.
def weighted_pass_rate(strata):
    # Add up each segment's share times its pass rate.
    #   Why: the rate customers actually experience.
    return round(sum(w * p for _, w, p in strata), 3)

# Check your function.
#   Why: the result below depends on it.
weighted_pass_rate = checks.check_weighted_pass_rate(weighted_pass_rate)
# Print your weighted pass rate.
#   Why: compare with the course's.
print(weighted_pass_rate([(s, w, p) for s, w, p, _ in testset.STRATA]))
# Print the course's version.
#   Why: they should match.
print(testset.weighted_pass_rate())''',
         '''# Define the pass rate weighted by traffic.
#   Why: a segment's results should count as much as its traffic.
def weighted_pass_rate(strata):
    # Your turn: work out the weighted pass rate.
    #   Why: a segment's results should count as much as its traffic.
    raise NotImplementedError   # ✏️ Σ traffic share × pass rate, rounded to 3

# Check your function.
#   Why: the result below depends on it.
weighted_pass_rate = checks.check_weighted_pass_rate(weighted_pass_rate)
# Print your weighted pass rate.
#   Why: compare with the course's.
print(weighted_pass_rate([(s, w, p) for s, w, p, _ in testset.STRATA]))
# Print the course's version.
#   Why: they should match.
print(testset.weighted_pass_rate())'''),
    md("""
**0.879** weighted vs 0.886 raw. If you were choosing case counts from scratch, **Neyman allocation** puts cases
where traffic is large and results are uncertain; you'd then add disputes back deliberately, because they are where
a mistake costs most:
"""),
    code('''# Show how many test cases each segment should get (Neyman allocation).
#   Why: put more cases where results vary most, for the same total effort.
display(pd.DataFrame(testset.neyman()))'''),
    md("""
One more check: golden text that leaked into a prompt measures **memory, not skill**. A few-shot example in the
prompt shares most of its 8-word sequences with GD-0412, the golden case built from conversations like Asha's:
"""),
    code('''# Show test cases that may have leaked into the model's training or prompts.
#   Why: a leaked test overstates quality.
display(pd.DataFrame(testset.contamination()))'''),
    md(f"""
## Part D · Filling the gaps {concept_tag(5)}

The golden set covers 86 of 120 (intent × style) clusters. A generator from **another model family** writes cases for
the gaps; then validate, de-duplicate and drop the too-easy ones.
"""),
    code('''# Run the pipeline that writes synthetic test cases.
#   Why: fill gaps where real examples are rare.
r = testset.synthetic_pipeline()
# Show how many survived each filter.
#   Why: many generated cases are poor and must be dropped.
display(pd.DataFrame(r["funnel"]))
# Print the share kept.
#   Why: what generation really yields.
print("yield:", r["yield"])
# Show coverage by intent and style.
#   Why: check the gaps are filled.
display(pd.DataFrame(r["coverage"]))
# Show the first 5 kept cases.
#   Why: read them to judge quality.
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

"""Lab 8 · Experiment: A/B testing prompts (Evals 11), A/B testing models (12), interleaving (30), bandits (31)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "08_experiment"

CELLS = [
    md(f"""
# Lab 8 · Experiment

{colab_badge(NAME)}

**Time:** about 55 minutes · **Level:** intermediate · **Runs:** free, no key needed

Offline scores say v13 is better. Real customers decide. This lab runs the experiments that prove it: an A/B test
done properly, a cheaper model tested for "no worse", interleaving for rankers, and a bandit for wordings.
"""),
    concept_header(8),
    md("## Setup"),
    code(SETUP),
    code('''from evallab import checks, experiment as ex'''),
    md(f"""
## Part A · A/B testing a prompt {concept_tag(11)}

Hash (experiment, user) to a number: the same customer always gets the same version, every visit.
"""),
    code('''display(pd.DataFrame([ex.assign(u) for u in ["Asha", "Ravi", "Meera", "John"]]))'''),
    md("""
How many conversations per arm to see the resolution rate move from 74 % to 78 % (α 0.05, power 0.8)?

**✏️ Exercise 1 · Sample size.** `n_per_arm(p1, p2)` = 7.84 × (p1(1 − p1) + p2(1 − p2)) ÷ (p2 − p1)², rounded to the
nearest 10.
"""),
    code('''def n_per_arm(p1, p2):
    return int(round(7.84 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2, -1))

n_per_arm = checks.check_n_per_arm(n_per_arm)
print("74 → 78 %:", n_per_arm(0.74, 0.78), "per arm · with CUPED (ρ 0.5):", ex.n_per_arm(0.74, 0.78, rho=0.5))''',
         '''def n_per_arm(p1, p2):
    raise NotImplementedError   # ✏️ 7.84 × (p1q1 + p2q2) ÷ (p2 − p1)², nearest 10

n_per_arm = checks.check_n_per_arm(n_per_arm)
print("74 → 78 %:", n_per_arm(0.74, 0.78), "per arm · with CUPED (ρ 0.5):", ex.n_per_arm(0.74, 0.78, rho=0.5))'''),
    md("""
About **1,780** per arm; **CUPED** (subtracting what last month's resolution rate per customer already explains)
cuts it to 1,340. Before reading the result, check the split itself, then don't peek:
"""),
    code('''print(ex.srm(41_870, 42_130))
print(ex.ab_result(1_800, 1_332, 1_800, 1_404))
print(ex.peeking())'''),
    md("""
The split is fine (p 0.37). v13 resolves **4 points** more (interval +1.2 to +6.8). But stopping the first time
p < 0.05 across 10 daily looks "finds" a winner in about **19 %** of A/A tests where nothing differs: fix the horizon
(7 days) before starting.

## Part B · A cheaper model {concept_tag(12)}

The clarifying-question step: is a small model good enough? Look at quality, cost and speed together:
"""),
    code('''display(pd.DataFrame(ex.pareto()))
print(ex.non_inferiority(-1.0, 0.8, -2.0))
print(ex.model_switch())'''),
    md("""
Only models no other beats on all three are on the **frontier**. The small model scores 1 point lower, interval −1.8
to −0.2: the question isn't "is it better?" but "is it **no worse than 2 points**?". Yes: switch, and save about $400 a
day. Before any customer sees it, a **shadow lane** sends a copy of traffic to the candidate (≈ $100 a day).

## Part C · Interleaving {concept_tag(30)}

For a change to the search ranker, show one list that mixes both rankers' results (team draft) and credit each click
to the ranker that contributed it:
"""),
    code('''print(ex.team_draft(ex.RANKER_A, ex.RANKER_B))
print(ex.interleave_test())
print(ex.interleave_vs_ab())'''),
    md("""
Each customer compares both rankers on the same query, so the noise between customers disappears: 4,000 searches
give a clear answer (B wins about 54 %, z ≈ 3) where an A/B test on click-through would need about ten times as many.

## Part D · Bandits {concept_tag(31)}

Three wordings for the dispute-confirmation message. After day 1 (1,200 each), wording C is almost surely best:
"""),
    code('''display(pd.DataFrame(ex.p_best_day1()))
r = ex.thompson()
display(pd.DataFrame(r["daily"]))
display(pd.DataFrame(r["beliefs"]))
print("weak-wording messages:", r["weak-wording messages"], "vs fixed split:",
      r["weak-wording messages, fixed 1/3 split"], "→ spared", r["spared"])'''),
    md("""
**Thompson sampling** serves each wording in proportion to its chance of being best, keeping a little exploration:
C gets 80 % on day 2 and 88 % on day 3, and about **3,600 fewer** customers get a weak wording than with a fixed
split. Use it for low-risk choices like wording, not for policy. Logged choice probabilities also let you estimate a
new policy offline (**IPS**):
"""),
    code('''print(ex.ips())'''),
    *playground("🧫 8 · Experiment", "Size an A/B test, try peeking, run the bandit for more days."),
    md("""
## Questions to take back
1. Do our A/B tests fix their length in advance, and check that the split came out even?
2. When we consider a cheaper model, what is our "no worse than" margin?
3. Where could we let traffic move to the winner automatically, and where must we not?
"""),
    *quick_check(8),
]

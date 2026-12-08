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
    code('''from evallab import checks, experiment as ex
# What: Load the course helpers: checks and experiment tools. Why: a live test on real customers is the final word on quality.'''),
    md(f"""
## Part A · A/B testing a prompt {concept_tag(11)}

Hash (experiment, user) to a number: the same customer always gets the same version, every visit.
"""),
    code('''display(pd.DataFrame([ex.assign(u) for u in ["Asha", "Ravi", "Meera", "John"]]))
# What: Show which version four customers are assigned to. Why: each customer must always see the same version, or results mix.'''),
    md("""
How many conversations per arm to see the resolution rate move from 74 % to 78 % (α 0.05, power 0.8)?

**✏️ Exercise 1 · Sample size.** `n_per_arm(p1, p2)` = 7.84 × (p1(1 − p1) + p2(1 − p2)) ÷ (p2 − p1)², rounded to the
nearest 10.
"""),
    code('''def n_per_arm(p1, p2):
    # What: Define how many customers each version needs. Why: too few and a real difference stays hidden.
    return int(round(7.84 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2, -1))
    # What: 7.84 times the two variances, divided by the squared difference, to the nearest 10. Why: 80% power at the usual 5% level.

n_per_arm = checks.check_n_per_arm(n_per_arm)   # What: Check your function. Why: the numbers below depend on it.
print("74 → 78 %:", n_per_arm(0.74, 0.78), "per arm · with CUPED (ρ 0.5):", ex.n_per_arm(0.74, 0.78, rho=0.5))
# What: Print the sample needed to see 74% rise to 78%, and with CUPED. Why: using past behaviour can cut the sample sharply.''',
         '''def n_per_arm(p1, p2):
    # What: Define how many customers each version needs. Why: too few and a real difference stays hidden.
    raise NotImplementedError   # ✏️ 7.84 × (p1q1 + p2q2) ÷ (p2 − p1)², nearest 10
    # What: Your turn: work out the customers needed per version. Why: too few and a real difference stays hidden.

n_per_arm = checks.check_n_per_arm(n_per_arm)   # What: Check your function. Why: the numbers below depend on it.
print("74 → 78 %:", n_per_arm(0.74, 0.78), "per arm · with CUPED (ρ 0.5):", ex.n_per_arm(0.74, 0.78, rho=0.5))
# What: Print the sample needed to see 74% rise to 78%, and with CUPED. Why: using past behaviour can cut the sample sharply.'''),
    md("""
About **1,780** per arm; **CUPED** (subtracting what last month's resolution rate per customer already explains)
cuts it to 1,340. Before reading the result, check the split itself, then don't peek:
"""),
    code('''print(ex.srm(41_870, 42_130))
# What: Print a check that the split between versions is as planned (sample ratio mismatch). Why: a skewed split means a bug, and the results can't be trusted.
print(ex.ab_result(1_800, 1_332, 1_800, 1_404))
# What: Print the A/B test result. Why: is the new version really better?
print(ex.peeking())
# What: Print what happens if you peek at results early and stop when they look good. Why: peeking makes chance results look real.'''),
    md("""
The split is fine (p 0.37). v13 resolves **4 points** more (interval +1.2 to +6.8). But stopping the first time
p < 0.05 across 10 daily looks "finds" a winner in about **19 %** of A/A tests where nothing differs: fix the horizon
(7 days) before starting.

## Part B · A cheaper model {concept_tag(12)}

The clarifying-question step: is a small model good enough? Look at quality, cost and speed together:
"""),
    code('''display(pd.DataFrame(ex.pareto()))
# What: Show versions that trade quality against cost (the Pareto front). Why: only versions not beaten on both are worth considering.
print(ex.non_inferiority(-1.0, 0.8, -2.0))
# What: Print a non-inferiority test. Why: a cheaper version only needs to be not meaningfully worse.
print(ex.model_switch())   # What: Print the case for switching models. Why: quality, cost and risk together.'''),
    md("""
Only models no other beats on all three are on the **frontier**. The small model scores 1 point lower, interval −1.8
to −0.2: the question isn't "is it better?" but "is it **no worse than 2 points**?". Yes: switch, and save about $400 a
day. Before any customer sees it, a **shadow lane** sends a copy of traffic to the candidate (≈ $100 a day).

## Part C · Interleaving {concept_tag(30)}

For a change to the search ranker, show one list that mixes both rankers' results (team draft) and credit each click
to the ranker that contributed it:
"""),
    code('''print(ex.team_draft(ex.RANKER_A, ex.RANKER_B))
# What: Print an interleaved ranking that mixes two rankers' results. Why: one customer compares both at once.
print(ex.interleave_test())   # What: Print the interleaving test result. Why: which ranker customers prefer.
print(ex.interleave_vs_ab())
# What: Print how much faster interleaving is than A/B testing. Why: get an answer with far less traffic.'''),
    md("""
Each customer compares both rankers on the same query, so the noise between customers disappears: 4,000 searches
give a clear answer (B wins about 54 %, z ≈ 3) where an A/B test on click-through would need about ten times as many.

## Part D · Bandits {concept_tag(31)}

Three wordings for the dispute-confirmation message. After day 1 (1,200 each), wording C is almost surely best:
"""),
    code('''display(pd.DataFrame(ex.p_best_day1()))
# What: Show each wording's chance of being best on day 1. Why: early on, nothing is certain.
r = ex.thompson()
# What: Run Thompson sampling, which sends more traffic to what's working. Why: fewer customers get the weak version while you learn.
display(pd.DataFrame(r["daily"]))   # What: Show the daily split. Why: see traffic shift to the winner.
display(pd.DataFrame(r["beliefs"]))   # What: Show the beliefs about each version. Why: how sure we are by the end.
print("weak-wording messages:", r["weak-wording messages"], "vs fixed split:",
      r["weak-wording messages, fixed 1/3 split"], "→ spared", r["spared"])
# What: Print how many customers got the weak wording, compared with a fixed split. Why: the customers spared a worse experience.'''),
    md("""
**Thompson sampling** serves each wording in proportion to its chance of being best, keeping a little exploration:
C gets 80 % on day 2 and 88 % on day 3, and about **3,600 fewer** customers get a weak wording than with a fixed
split. Use it for low-risk choices like wording, not for policy. Logged choice probabilities also let you estimate a
new policy offline (**IPS**):
"""),
    code('''print(ex.ips())
# What: Print an estimate of a new policy's results from past logs (IPS). Why: test ideas on past traffic before trying them on customers.'''),
    *playground("🧫 8 · Experiment", "Size an A/B test, try peeking, run the bandit for more days."),
    md("""
## Questions to take back
1. Do our A/B tests fix their length in advance, and check that the split came out even?
2. When we consider a cheaper model, what is our "no worse than" margin?
3. Where could we let traffic move to the winner automatically, and where must we not?
"""),
    *quick_check(8),
]

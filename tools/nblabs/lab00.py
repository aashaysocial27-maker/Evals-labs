"""Lab 0 · From Agents to evals: the assistant works; now prove it, and keep proving it."""
from nbcommon import AGENTS_REPO, SETUP, code, colab_badge, md, playground, quick_check

NAME = "00_from_agents_to_evals"

CELLS = [
    md(f"""
# Lab 0 · From Agents to evals

{colab_badge(NAME)}

**Time:** about 30 minutes · **Level:** beginner · **Runs:** free, no key needed

In the [AI Agents track]({AGENTS_REPO}) ExampleBank's assistant learned to **do** things: find a double debit, open
a dispute, text the customer. On **3 December** Asha writes:

> *"PowerCo ne ₹2,340 do baar kaat liya!"* ("PowerCo took ₹2,340 twice!")

The assistant finds the two debits, asks her to confirm, opens dispute **DR-4471**, texts her the ID and says the
refund arrives **within 5 working days**. An early draft (prompt v12) said **"3 days"**. Nobody noticed by reading a
few replies.

This track is about noticing: building the tests, the scores and the alarms that catch "3 days" before customers
do, across a million replies a day.

> ### 🗺️ The nine steps of this track
> **1** Test set · **2** Score · **3** Grounding · **4** Agents · **5** Run reliably · **6** Trace ·
> **7** Cost & speed · **8** Experiment · **9** Monitor · then the **capstone**: your evaluation platform, budgeted.

Every concept is numbered as in the Evals decks ("Evals n"). When a concept builds on one you met in an earlier
track, a box links to it in one line ("LLM n", "RAG n", "SD n", "Agents n"): a pointer, not a re-lesson.

> **Story note.** The Agents track's Asha disputed ₹1,200; the Evals decks use ₹2,340. Same customer, same dispute
> number, the decks' amount.
"""),
    md("## Setup"),
    code(SETUP),
    code('''# Load tools to show web content and tables in the notebook.
#   Why: results are easier to judge when laid out clearly.
from IPython.display import HTML, display
# Load the course helpers: the bridge, checks, concepts and the bank's pretend world.
#   Why: they let you measure an assistant's quality without real customers.
from evallab import bridge, checks, concepts, world
# Show the map linking each evals concept to the earlier tracks.
#   Why: build on what learners already know.
display(HTML(concepts.map_html()))'''),
    md("""
## Part A · Two replies to Asha

The draft and the final reply. Read them: which would you catch, and how?
"""),
    code('''# Print the draft prompt's answer (version 12).
#   Why: the version before the change.
print("Draft (v12): ", world.DRAFT)
# Print a blank line.
#   Why: keeps the two apart.
print()
# Print the final prompt's answer (version 13).
#   Why: is it better? Reading one answer can't tell you.
print("Final (v13): ", world.FINAL)'''),
    md("""
They differ by one claim. The draft reads fluently, has the right amount, the right dispute ID, a next step and a
kind tone. Only someone who knows the policy (POL-12 §3: *within 5 working days*) spots "3 days". At a million
replies a day, nobody reads them all.

## Part B · Reading a few vs counting

You read ten dispute replies and one has a wrong refund time. Lab 1 counts 200 random ones and finds 31.
"""),
    code('''# Show what reading a handful of answers by eye concludes.
#   Why: a few examples feel convincing but often mislead.
display(pd.DataFrame(bridge.eyeball()))'''),
    md("""
Ten replies say "somewhere between 2 % and 40 %": useless for a decision. Two hundred say 11 % to 21 %. That gap is
the whole reason evals are a discipline and not a glance.

**✏️ Exercise 1 · How sure is a rate?** Write `standard_error(k, n)`: the standard error of the rate `k / n`, in
percentage points (× 100), rounded to 2 places.
"""),
    code('''# Load the maths tools.
#   Why: for the square root.
import math

# Define the standard error of a failure rate.
#   Why: tells you how much a rate could be off by chance.
def standard_error(k, n):
    # The share that failed.
    #   Why: the rate being measured.
    p = k / n
    # The square root of p times (1 - p) divided by n, in percentage points.
    #   Why: more cases give a smaller error.
    return round(math.sqrt(p * (1 - p) / n) * 100, 2)

# Check your function.
#   Why: the numbers below depend on it.
standard_error = checks.check_standard_error(standard_error)
# Print the error after reading 10 answers and after counting 200.
#   Why: 10 answers can't tell a good version from a bad one.
print("10 read:", standard_error(1, 10), "points · 200 counted:", standard_error(31, 200), "points")''',
         '''# Load the maths tools.
#   Why: for the square root.
import math

# Define the standard error of a failure rate.
#   Why: tells you how much a rate could be off by chance.
def standard_error(k, n):
    # Your turn: work out the standard error.
    #   Why: tells you how much a rate could be off by chance.
    raise NotImplementedError   # ✏️ √(p(1 − p) / n) × 100, rounded to 2

# Check your function.
#   Why: the numbers below depend on it.
standard_error = checks.check_standard_error(standard_error)
# Print the error after reading 10 answers and after counting 200.
#   Why: 10 answers can't tell a good version from a bad one.
print("10 read:", standard_error(1, 10), "points · 200 counted:", standard_error(31, 200), "points")'''),
    md("""
About 9.5 points of uncertainty from ten replies against 2.6 from two hundred. To halve the uncertainty you need four
times the cases: that's why Lab 1 is about choosing *which* cases.

## Part C · What changes from the earlier tracks

You've measured things before: a model on a test set, retrieval with recall@k, an agent on 200 tasks. Each lab here
turns one of those into a system that runs on every change and every day.
"""),
    code('''# Show what changes when you move from eyeballing to real evals.
#   Why: each change makes quality decisions more trustworthy.
display(pd.DataFrame(bridge.WHAT_CHANGES))'''),
    md("""
## Part D · "3 days", caught nine ways

The same faulty draft travels through the whole track. Each lab catches it differently:
"""),
    code('''# Show the journey through the course's labs.
#   Why: see where each skill is built.
display(pd.DataFrame(bridge.journey()))'''),
    md("""
## Part E · What it costs to know
"""),
    code('''# Print how much of the work evals should take.
#   Why: teams that skip evals ship surprises to customers.
print(bridge.eval_share())'''),
    md("""
Evaluating everything in this track costs about **$16,300 a month**, about **3 %** of what answering costs. The
capstone (Lab 10) builds that budget line by line.
"""),
    *playground("🌉 0 · From Agents to evals", "Read both replies, the uncertainty table and the journey."),
    md("""
## Questions to take back
1. How do we know today that our assistant's answers are right, and how many replies is that based on?
2. Which wrong answer would hurt us most, and how quickly would we notice it?
3. What share of the assistant's budget do we spend on finding out whether it works?
"""),
    *quick_check(0),
]

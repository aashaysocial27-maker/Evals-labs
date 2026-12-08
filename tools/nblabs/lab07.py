"""Lab 7 · Cost & speed: cost per request (Evals 16), P95 latency (17)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "07_cost_and_speed"

CELLS = [
    md(f"""
# Lab 7 · Cost & speed

{colab_badge(NAME)}

**Time:** about 40 minutes · **Level:** beginner · **Runs:** free, no key needed

A right answer that costs too much, or arrives too late, still fails. This lab prices Asha's reply from its trace,
turns that into cost per resolved dispute, and measures the wait most customers actually get.
"""),
    concept_header(7),
    md("## Setup"),
    code(SETUP),
    code('''# Load the course helpers: checks and cost tools.
#   Why: quality must be weighed against what each reply costs.
from evallab import checks, cost'''),
    md(f"""
## Part A · What one reply costs {concept_tag(16)}

From Lab 6's trace: 4,200 new input tokens, 16,800 read from the cache, 800 output, plus tools and search. Prices
are illustrative: $3 per million new input tokens, $0.30 cached, $15 output.

**✏️ Exercise 1 · Price a reply.** `reply_cents(new_input, cached, output, tools_cents)`, in cents, rounded to 2.
"""),
    code('''# Define the cost of one reply in cents.
#   Why: the number every design choice changes.
def reply_cents(new_input, cached, output, tools_cents=1.0):
    # New input at $3 a million, cached at $0.30, output at $15, in cents, plus tool costs.
    #   Why: prices per million tokens turned into cents per reply.
    return round((new_input * 3.0 + cached * 0.30 + output * 15.0) / 1e6 * 100 + tools_cents, 2)

# Check your function.
#   Why: the costs below depend on it.
reply_cents = checks.check_reply_cents(reply_cents)
# Print Asha's reply cost with and without caching.
#   Why: shows what caching saves.
print("Asha's reply:", reply_cents(4_200, 16_800, 800), "¢ · no cache:", reply_cents(21_000, 0, 800), "¢")
# Show the cost broken down.
#   Why: see where the money goes.
display(pd.DataFrame(cost.reply_cost()["rows"]))''',
         '''# Define the cost of one reply in cents.
#   Why: the number every design choice changes.
def reply_cents(new_input, cached, output, tools_cents=1.0):
    # Your turn: work out the cost of one reply.
    #   Why: the number every design choice changes.
    raise NotImplementedError   # ✏️ $3/M new, $0.30/M cached, $15/M output, in cents, + tools

# Check your function.
#   Why: the costs below depend on it.
reply_cents = checks.check_reply_cents(reply_cents)
# Print Asha's reply cost with and without caching.
#   Why: shows what caching saves.
print("Asha's reply:", reply_cents(4_200, 16_800, 800), "¢ · no cache:", reply_cents(21_000, 0, 800), "¢")
# Show the cost broken down.
#   Why: see where the money goes.
display(pd.DataFrame(cost.reply_cost()["rows"]))'''),
    md("""
**≈ 4¢** with the cache, **8.5¢** without: caching is the biggest single lever. A prompt edit that breaks the shared
prefix silently doubles the bill:
"""),
    code('''# Show how cost falls as more of the prompt is cached.
#   Why: decide how much effort caching is worth.
display(pd.DataFrame(cost.cache_curve()))'''),
    md("""
The number the business cares about is the outcome, not the reply:
"""),
    code('''# Print the cost per resolved problem.
#   Why: a cheap reply that doesn't help costs more in the end.
print(cost.per_resolved())
# Print a normal day's bill.
#   Why: the baseline budget.
print("normal day:", cost.daily_bill())
# Print the bill on a surge day with many disputes.
#   Why: plan for peaks, not averages.
print("3 Dec surge:", cost.daily_bill(dispute_share=0.21))'''),
    md("""
A dispute takes 3.2 replies and 78 % are resolved: about **16¢ per resolved dispute**, against about 80¢ for a person.
Forecast spend from the traffic mix: on 3 Dec disputes jump from 3 % to 21 % and the bill rises from about $19,000 to
$22,900 a day with no code change. That's expected, not an anomaly.

## Part B · How long most customers wait {concept_tag(17)}

Averages hide the customers who complain. The **P95** is the time within which 95 % of replies finish. A reply that
waits on six steps is slow if any one of them is:
"""),
    code('''# Print how often a 6-step reply is slow when each step is only slow 5% of the time.
#   Why: slow steps add up.
print("6 steps, each under its own P95:", cost.fan_out(6))
# Show the time of each step in Asha's reply.
#   Why: find what to speed up.
display(pd.DataFrame(cost.asha_latency()))'''),
    md("""
Only 74 % of replies get six fast steps, so each step needs roughly its own P99 for the whole reply to meet a P95.
Near capacity, waiting time explodes:
"""),
    code('''# Show queue waits at different loads.
#   Why: waits grow sharply near full capacity.
display(pd.DataFrame(cost.queue_table()))'''),
    md("""
At 50 % utilisation the queue adds one service time; at 80 %, four; at 90 %, nine. On 3 Dec the provider quota hit
78 %. Hence the alarm at **70 %**. For the rare slow tool call, **hedge**: send an identical second request after 2 s
and take whichever answers first (safe for lookups; for actions, only with idempotency keys).
"""),
    code('''# Show the effect of sending a backup request when the first is slow (hedging).
#   Why: cuts the slowest waits for a small extra cost.
display(pd.DataFrame(cost.hedging_table()))'''),
    md("""
Hedging barely moves the median but cuts the P99 by about 4 seconds: the tail is where the slow tool calls live.
"""),
    *playground("💰 7 · Cost & speed", "Move the cache hit rate, the traffic mix and the utilisation."),
    md("""
## Questions to take back
1. What does one resolved conversation cost us, next to a person doing it?
2. Which single change in our prompt could double our bill without anyone noticing?
3. Do we report average latency or P95, and at what utilisation do we raise an alarm?
"""),
    *quick_check(7),
]

"""Lab 7 · Cost & speed: cost per request (Evals 25), P95 latency (26)."""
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
    code('''from evallab import checks, cost
# What: Load the course helpers: checks and cost tools. Why: quality must be weighed against what each reply costs.'''),
    md(f"""
## Part A · What one reply costs {concept_tag(25)}

From Lab 6's trace: 4,200 new input tokens, 16,800 read from the cache, 800 output, plus tools and search. Prices
are illustrative: $3 per million new input tokens, $0.30 cached, $15 output.

**✏️ Exercise 1 · Price a reply.** `reply_cents(new_input, cached, output, tools_cents)`, in cents, rounded to 2.
"""),
    code('''def reply_cents(new_input, cached, output, tools_cents=1.0):
    # What: Define the cost of one reply in cents. Why: the number every design choice changes.
    return round((new_input * 3.0 + cached * 0.30 + output * 15.0) / 1e6 * 100 + tools_cents, 2)
    # What: New input at $3 a million, cached at $0.30, output at $15, in cents, plus tool costs. Why: prices per million tokens turned into cents per reply.

reply_cents = checks.check_reply_cents(reply_cents)   # What: Check your function. Why: the costs below depend on it.
print("Asha's reply:", reply_cents(4_200, 16_800, 800), "¢ · no cache:", reply_cents(21_000, 0, 800), "¢")
# What: Print Asha's reply cost with and without caching. Why: shows what caching saves.
display(pd.DataFrame(cost.reply_cost()["rows"]))   # What: Show the cost broken down. Why: see where the money goes.''',
         '''def reply_cents(new_input, cached, output, tools_cents=1.0):
    # What: Define the cost of one reply in cents. Why: the number every design choice changes.
    raise NotImplementedError   # ✏️ $3/M new, $0.30/M cached, $15/M output, in cents, + tools
    # What: Your turn: work out the cost of one reply. Why: the number every design choice changes.

reply_cents = checks.check_reply_cents(reply_cents)   # What: Check your function. Why: the costs below depend on it.
print("Asha's reply:", reply_cents(4_200, 16_800, 800), "¢ · no cache:", reply_cents(21_000, 0, 800), "¢")
# What: Print Asha's reply cost with and without caching. Why: shows what caching saves.
display(pd.DataFrame(cost.reply_cost()["rows"]))   # What: Show the cost broken down. Why: see where the money goes.'''),
    md("""
**≈ 4¢** with the cache, **8.5¢** without: caching is the biggest single lever. A prompt edit that breaks the shared
prefix silently doubles the bill:
"""),
    code('''display(pd.DataFrame(cost.cache_curve()))
# What: Show how cost falls as more of the prompt is cached. Why: decide how much effort caching is worth.'''),
    md("""
The number the business cares about is the outcome, not the reply:
"""),
    code('''print(cost.per_resolved())
# What: Print the cost per resolved problem. Why: a cheap reply that doesn't help costs more in the end.
print("normal day:", cost.daily_bill())   # What: Print a normal day's bill. Why: the baseline budget.
print("3 Dec surge:", cost.daily_bill(dispute_share=0.21))
# What: Print the bill on a surge day with many disputes. Why: plan for peaks, not averages.'''),
    md("""
A dispute takes 3.2 replies and 78 % are resolved: about **16¢ per resolved dispute**, against about 80¢ for a person.
Forecast spend from the traffic mix: on 3 Dec disputes jump from 3 % to 21 % and the bill rises from about $19,000 to
$22,900 a day with no code change. That's expected, not an anomaly.

## Part B · How long most customers wait {concept_tag(26)}

Averages hide the customers who complain. The **P95** is the time within which 95 % of replies finish. A reply that
waits on six steps is slow if any one of them is:
"""),
    code('''print("6 steps, each under its own P95:", cost.fan_out(6))
# What: Print how often a 6-step reply is slow when each step is only slow 5% of the time. Why: slow steps add up.
display(pd.DataFrame(cost.asha_latency()))
# What: Show the time of each step in Asha's reply. Why: find what to speed up.'''),
    md("""
Only 74 % of replies get six fast steps, so each step needs roughly its own P99 for the whole reply to meet a P95.
Near capacity, waiting time explodes:
"""),
    code('''display(pd.DataFrame(cost.queue_table()))
# What: Show queue waits at different loads. Why: waits grow sharply near full capacity.'''),
    md("""
At 50 % utilisation the queue adds one service time; at 80 %, four; at 90 %, nine. On 3 Dec the provider quota hit
78 %. Hence the alarm at **70 %**. For the rare slow tool call, **hedge**: send an identical second request after 2 s
and take whichever answers first (safe for lookups; for actions, only with idempotency keys).
"""),
    code('''display(pd.DataFrame(cost.hedging_table()))
# What: Show the effect of sending a backup request when the first is slow (hedging). Why: cuts the slowest waits for a small extra cost.'''),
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

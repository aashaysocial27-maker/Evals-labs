"""Lab 6 · Trace: tracing (Evals 13), OpenTelemetry for LLMs (28), Langfuse (14), Opik (15)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "06_trace"

CELLS = [
    md(f"""
# Lab 6 · Trace

{colab_badge(NAME)}

**Time:** about 45 minutes · **Level:** intermediate · **Runs:** free, no key, nothing installed

When a score drops you need to see **what happened inside** one request: which prompt version answered, which tool
failed, where the seconds went. This lab records Asha's reply as a trace, in the open standard's shape, and looks at
what it takes to keep 14 million spans a day.
"""),
    concept_header(6),
    md("## Setup"),
    code(SETUP),
    code('''from IPython.display import HTML, display
# What: Load tools to show web content and tables in the notebook. Why: a trace is easiest to read as a picture.
from evallab import checks, trace
# What: Load the course helpers: checks and tracing tools. Why: traces record every step of every reply, so problems can be found later.'''),
    md(f"""
## Part A · One request, one story {concept_tag(13)}

Every step is a **span**: a name, a start and an end, a parent, and attributes. Linked by one trace ID, they read as
one story.
"""),
    code('''spans = trace.asha_trace()
# What: Get the trace of Asha's reply: one span per step. Why: see exactly what happened and when.
display(HTML(trace.waterfall_html(spans)))   # What: Draw it as a waterfall. Why: long bars show where customers wait.
display(pd.DataFrame(trace.breakdown(spans)))
# What: Show the time and cost of each step. Why: find the slowest and costliest steps.'''),
    md("""
9.1 s: **6.2 s** in two model calls, **2.1 s** in tools (including the date-format error and its retry, in red), 0.8 s
everything else. The root span carries the prompt version and its manifest hash (Lab 5): when a reply is wrong you
know exactly which bundle wrote it.

At ExampleBank's scale:
"""),
    code('''print(trace.span_volume())
# What: Print how many spans a day the service produces. Why: tracing everything is expensive to store.
print(trace.tail_sampling())
# What: Print what tail sampling keeps. Why: keep every slow or failed trace, and only a sample of good ones.'''),
    md("""
14 M spans a day is 28 GB raw. **Tail sampling** decides after a trace ends: keep every error, every slow trace, every
low judge score, plus 2 % of the rest at random: about 10 % of traces, 3.4 GB a day. But the kept traces are
deliberately the bad ones, so their mean latency (5.6 s) is far above the truth (3.8 s). Weighting the random ones ×50
brings the estimate back to 4.0 s.

## Part B · An open standard {concept_tag(28)}

OpenTelemetry's **gen_ai** conventions name the attributes every tool expects: operation, model, token counts.
"""),
    code('''display(pd.DataFrame(trace.gen_ai_attributes()))
# What: Show the standard attributes for AI calls (OpenTelemetry). Why: standard names let any tool read your traces.
print(trace.otel_json(spans)[4])   # What: Print one span as JSON. Why: see what's actually stored.'''),
    md("""
21,000 input tokens (16,800 from the cache) and 800 output for the reply: Lab 7 prices exactly these. In code, with
the real OpenTelemetry API:
"""),
    code('''print(trace.OTEL_CODE)   # What: Print example tracing code. Why: see how little it takes to add tracing.'''),
    md("""
Traces carry detail; **metrics** carry counts over time, and every distinct label combination is a separate series.

**✏️ Exercise 1 · How many series?** `series(labels)`: multiply the number of distinct values of each label (1 if
there are no labels).
"""),
    code('''def series(labels):
    # What: Define how many separate series a metric creates. Why: each combination of labels is stored and paid for separately.
    n = 1   # What: Start at one. Why: we multiply from here.
    for v in labels.values():   # What: Go through each label's number of values. Why: every label multiplies the total.
        n *= v   # What: Multiply. Why: every combination is its own series.
    return n   # What: Return the total. Why: the number of series to store.

series = checks.check_series(series)   # What: Check your function. Why: the numbers below depend on it.
print(series({"model": 3, "intent": 40, "outcome": 4}), "vs with a user label:",
      f'{series({"model": 3, "intent": 40, "outcome": 4, "user": 1_200_000}):,}')
# What: Print the count without and with a per-customer label. Why: a customer label explodes storage costs.''',
         '''def series(labels):
    # What: Define how many separate series a metric creates. Why: each combination of labels is stored and paid for separately.
    raise NotImplementedError   # ✏️ the product of the distinct counts
    # What: Your turn: multiply the number of values of each label. Why: each combination of labels is stored and paid for separately.

series = checks.check_series(series)   # What: Check your function. Why: the numbers below depend on it.
print(series({"model": 3, "intent": 40, "outcome": 4}), "vs with a user label:",
      f'{series({"model": 3, "intent": 40, "outcome": 4, "user": 1_200_000}):,}')
# What: Print the count without and with a per-customer label. Why: a customer label explodes storage costs.'''),
    md(f"""
480 series is fine; 576 million is a broken monitoring bill. Per-customer detail belongs in traces.

## Part C · Where the team looks at traces {concept_tag(14, 15)}

**Langfuse** and **Opik** are open-source platforms that store traces, attach scores to them and run experiments on
datasets. ExampleBank self-hosts Langfuse as the system of record and trials Opik on a 10 % fan-out of the same
OpenTelemetry traces.
"""),
    code('''display(pd.DataFrame(trace.PLATFORMS).set_index(""))
# What: Compare tracing platforms. Why: choose one that fits your needs and budget.
print(trace.langfuse_storage())   # What: Print Langfuse's storage needs. Why: a cost to plan for.
print(trace.opik_online())
# What: Print how Opik scores replies as they happen. Why: catch problems in live traffic, not just in tests.'''),
    md("""
Langfuse keeps 90 days in about 63 GB. Opik's online rule judges 2 % of replies (20,000 a day, $48); a 500-case
experiment costs $1.20. The code, with each library's public API (check your version's docs):
"""),
    code('''print(trace.LANGFUSE_CODE)   # What: Print example code for Langfuse. Why: see a real platform's setup.
print()   # What: Print a blank line. Why: keeps the two apart.
print(trace.OPIK_CODE)   # What: Print example code for Opik. Why: compare the two.'''),
    *playground("🔭 6 · Trace", "See the waterfall, change the sampling, add a label and watch the series count."),
    md("""
## Questions to take back
1. If a customer complains about one reply, can we find exactly what happened inside it?
2. Which traces do we keep, and do our dashboards correct for that choice?
3. If we changed tracing tools tomorrow, would our data come with us?
"""),
    *quick_check(6),
]

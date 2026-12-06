# Lab 6 · Trace · a 10-minute guide for managers

**Concepts covered:** 13 Tracing · 28 OpenTelemetry for LLMs · 14 Langfuse · 15 Opik
**You need:** the playground link. No key needed.

## Why this matters to you
Asha's reply took 9.1 s: 6.2 in model calls, 2.1 in tools. A trace shows that in one picture. Keeping every trace would store 28 GB a day; keeping the errors, slow and low-scoring ones plus a random slice keeps about 10 % and still gives honest averages.

## 1 · The waterfall (3 min) · concept 13
Open **🔭 6 · Trace** and click **Trace Asha's reply**.

## 2 · Sampling (3 min) · concept 13
Move **Random share kept**: watch storage and the weighted average.

## 3 · Labels (2 min) · concept 28
Tick **Add a user ID label to metrics**: 480 series become 576 million. User detail belongs in traces.

## 4 · Tools (2 min) · concepts 14, 15
Read the Langfuse vs Opik table: an open standard keeps the data portable.

> **Takeaway:** trace every step, keep the interesting traces, and stay on an open standard.

## Questions to take back to your team
1. Can we see where the seconds went in one slow reply?
2. What do we keep, and what does it cost?
3. Could we switch tracing tools without re-instrumenting?

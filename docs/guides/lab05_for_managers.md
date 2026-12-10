# Lab 5 · Run reliably · a 10-minute guide for managers

**Concepts covered:** 17 Repeat runs · 18 Failure handling · 19 Regression evals in CI · 20 Prompt drift checks
**You need:** the playground link. No key needed.

## Why this matters to you
The same suite gives a different pass rate each run. A pull request that broke 12 cases looked fine on the headline number; a **paired test** blocked it (p = 0.016). During a tool outage, a harness that counts errors as passes reported **94 %**.

## 1 · Noise (3 min) · concept 17
Open **🔁 5 · Run reliably**, move **Runs per case**: more runs, less wobble, more cost.

## 2 · Outage (3 min) · concept 18
Tick **Tool outage tonight**, then **Harness counts errors as passes**: the run should be invalid, not green.

## 3 · The gate and the live prompt (4 min) · concepts 19, 20
Set how many cases the PR broke and fixed; read the verdict. Tick **Someone edited the live prompt**: the hash check alarms.

> **Takeaway:** compare pairs, count errors as errors, and check the live prompt is the reviewed one.

## Questions to take back to your team
1. Does our CI compare a change case by case with main?
2. What does our eval report when a tool is down?
3. Could someone change the live prompt without a review?

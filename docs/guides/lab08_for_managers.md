# Lab 8 · Experiment · a 10-minute guide for managers

**Concepts covered:** 11 A/B testing prompts · 12 A/B testing models · 30 Interleaving · 31 Multi-armed bandits
**You need:** the playground link. No key needed.

## Why this matters to you
Offline evals can't prove customers are better off. A 7-day A/B test showed v13 resolves **4 points** more disputes (74 % → 78 %). Peeking every day would have found a "winner" in 19 % of tests where there was none.

## 1 · Size it (3 min) · concept 11
Open **🧫 8 · Experiment**, set the two rates: 1,780 users per arm; CUPED cuts that.

## 2 · Peeking (3 min) · concept 11
Move **Looks at the result**: false winners rise from 5 %.

## 3 · Models and bandits (4 min) · concepts 12, 31
Read the model switch (no worse than 2 points, $400 a day saved) and move **Bandit days**: the bandit sends traffic to the best wording as it learns.

> **Takeaway:** decide the horizon before you start, and let the bandit spare customers from the weak option.

## Questions to take back to your team
1. Do we test changes on real users before full rollout?
2. Do we fix the test length in advance?
3. When we switch models, what margin of quality loss is acceptable?

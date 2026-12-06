# Lab 1 · Test set · a 10-minute guide for managers

**Concepts covered:** 2 Error analysis · 26 Human labeling · 1 Golden datasets · 5 Synthetic test data
**You need:** the playground link. No key needed.

## Why this matters to you
A score is only as good as the cases behind it. Counting 200 random conversations shows **15.5 %** of dispute replies get the refund time wrong; a golden set of 800 trusted cases, weighted like live traffic, turns that into one honest headline number.

## 1 · Count failures (3 min) · concept 2
Open **🧪 1 · Test set**, set the failure count and sample size, click **Count**. Watch the interval narrow as the sample grows.

## 2 · Trust the labels (3 min) · concept 26
Two people agree 88 % of the time, but 58 % is chance: κ = 0.71. About 46 hours of labelling buys a tighter number.

## 3 · Weight it like traffic (4 min) · concepts 1, 5
Move **Disputes' share of live traffic**: disputes are over-sampled in the golden set on purpose, and the headline rate is weighted back (0.879, not 0.886). Generated cases lift coverage from 72 % to 91 %.

> **Takeaway:** read before you score; weight the test set like the traffic it stands for.

## Questions to take back to your team
1. When did someone last read 200 of our conversations and count the failures?
2. Who labels our test cases, and how often do two of them agree?
3. Does our test set look like this month's traffic?

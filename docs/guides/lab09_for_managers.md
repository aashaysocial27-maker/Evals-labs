# Lab 9 · Monitor · a 10-minute guide for managers

**Concepts covered:** 31 User feedback loops · 32 Data drift · 33 Model drift
**You need:** the playground link. No key needed.

## Why this matters to you
After release, customers change what they ask and providers change the model. On 3 Dec disputes went from 3 % to 21 % of questions (PSI 0.39, a major shift). A weekly canary caught a sudden model change at once, and a slow slide eight weeks in.

## 1 · Feedback (3 min) · concept 31
Open **📡 9 · Monitor** and read the feedback loop: 500 thumbs-downs read a week become about 38 new golden cases.

## 2 · Question drift (3 min) · concept 32
Move **Disputes' share today**: PSI goes from stable to major.

## 3 · Model drift (4 min) · concept 33
Move **Model starts sliding in week** and **Slide**: see when CUSUM fires and why the 3-sd limit never does.

> **Takeaway:** close the loop from complaints to tests, and watch both the questions and the model.

## Questions to take back to your team
1. Does customer feedback reach our test set, and how fast?
2. Would we notice this month's questions differ from the ones we test?
3. Do we pin our model version?

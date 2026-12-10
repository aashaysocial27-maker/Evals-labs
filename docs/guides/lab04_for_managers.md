# Lab 4 · Agents · a 10-minute guide for managers

**Concepts covered:** 13 Tool call accuracy · 14 Trajectory evals · 15 Multi-turn evals · 16 Multi-session evals
**You need:** the playground link. No key needed.

## Why this matters to you
An agent that's 96 % right per tool call gets Asha's four calls all right only **85 %** of the time. Fixing one error type (dates) lifts it to 89 %. Grading the path, not just the end state, catches the run that refunds directly: forbidden, scored 0.

## 1 · Compounding (3 min) · concept 13
Open **🛠️ 4 · Agents**, move **Accuracy per tool call** and **Tool calls**: small per-call errors multiply.

## 2 · Grade a path (4 min) · concept 14
Add `issue_refund` to the trajectory and click **Grade**: score 0, whatever the end state.

## 3 · Conversations (3 min) · concepts 15, 16
Switch **Prompt version** between v12 and v13: v13 resolves 93 % of simulated conversations in 4.0 turns, v12 87 % in 4.7.

> **Takeaway:** grade what the agent did and how, across the whole conversation.

## Questions to take back to your team
1. Do we measure tool calls per call or per task?
2. Which actions must our agent never take, and is that tested?
3. Do our tests span several turns and sessions?

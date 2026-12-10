"""The Evals Playground: Asha's conversation, measured every way. Change a number and watch what the eval catches.

    from evallab.playground import launch
    launch()            # in Colab: prints a public link to share; elsewhere http://127.0.0.1:7860

Tabs follow the ten steps of the Evals decks, plus Lab 0 and the capstone. Each tab names the Evals concepts it
covers and links (one line each) only the earlier LLM, RAG, System Design and Agents concepts it uses: no
re-teaching.
"""
from __future__ import annotations

import os
import sys
import warnings

import pandas as pd

from llmlab import keys, models, providers

from . import (agenteval, bridge, capstone, concepts, cost, experiment, grounding, metrics, monitor, reliability,
               score, testset, trace, world)

warnings.filterwarnings("ignore", message=".*IProgress not found.*")
CSS = ".gradio-container {max-width: 1250px !important}"


def _df(rows) -> pd.DataFrame:
    return pd.DataFrame(rows) if rows else pd.DataFrame({"": ["(nothing)"]})


def _kv(d: dict) -> pd.DataFrame:
    return pd.DataFrame([{"": k, "value": str(v)} for k, v in d.items()])


def header(lab: int) -> str:
    title, q, ids, _ = concepts.LABS[lab]
    col = concepts.LAB_COLOURS[lab]
    chips_ = "".join(f"<span style='font:600 11px system-ui;padding:1px 6px;border-radius:8px;background:{col};"
                     f"color:white;margin-right:4px'>Evals {i} · {concepts.CONCEPTS[i][0]}</span>" for i in ids)
    return (f"<div style='font:600 15px system-ui'>Step {lab} · {title} <i style='font-weight:400;color:#555'>"
            f"{q}</i></div><div>{chips_}</div>")


def back(*ids: int) -> str:
    """The back-link box for a tab: only the earlier concepts these Evals concepts use."""
    return concepts.back_box(*ids) or "> Nothing from earlier tracks here: these concepts are new."


# ------------------------------------------------------------------ views (plain functions: tested without a browser)
def metric_view(reply: str, output: str, has_reference: bool, risk: str, budget: float):
    """Lab 10: every metric on one reply, the 8-case scorecard, and a metric plan for the situation picked."""
    reply = (reply or "").strip() or metrics.REFERENCE
    r, b, d = metrics.rouge(reply, metrics.REFERENCE), metrics.bertscore(reply, metrics.REFERENCE), metrics.dag(reply)
    one = [{"metric": "34 Exact match", "score": metrics.exact_match(reply, metrics.REFERENCE)},
           {"metric": "35 BLEU", "score": metrics.bleu(reply, metrics.REFERENCE)},
           {"metric": "36 ROUGE-L", "score": r["rougeL"]},
           {"metric": "37 BERTScore F1 (toy vectors)", "score": b["f1"]},
           {"metric": "38 Embedding similarity", "score": metrics.embedding_similarity(reply, metrics.REFERENCE)},
           {"metric": "44 Answer correctness", "score": metrics.answer_correctness(reply)["score"]},
           {"metric": "42 Rule checks", "score": "pass" if metrics.rule_checks(reply)["pass"] else
            "fail: " + "; ".join(metrics.rule_checks(reply)["failed"])},
           {"metric": "39 G-Eval (offline rules)", "score": metrics.g_eval(reply)["score"]},
           {"metric": "40 Jury votes", "score": ", ".join(f"{k}: {'pass' if v else 'fail'}"
                                                         for k, v in metrics.jury_vote(reply)["votes"].items())},
           {"metric": "41 DAG", "score": f"{d['score']}/5 · {d['reason']}"}]
    info = (f"**Reference:** {metrics.REFERENCE}\n\n**DAG path:** " + " → ".join(d["path"]))
    plan = metrics.choose(output, has_reference, risk, 1_000_000, budget)
    return (info, _df(one), _df([{k: v for k, v in row.items() if k != "why"} for row in metrics.scorecard()]),
            _df(metrics.separation()), _df(plan), _df(metrics.THREE_QUESTIONS and
                                                  [{"what could go wrong": a, "how to catch it": b_, "evidence": c}
                                                   for a, b_, c in metrics.THREE_QUESTIONS]))



def bridge_view():
    return (f"**Draft (v12):** {world.DRAFT}\n\n**Final (v13):** {world.FINAL}", _df(bridge.eyeball()),
            _df(bridge.journey()), _df(bridge.WHAT_CHANGES), _kv(bridge.eval_share()))


def testset_view(k, n, disputes_share):
    w = testset.wilson(int(k), int(n))
    info = (f"**{int(k)} of {int(n)}** = {w['rate']:.1%}, 95 % interval **{w['low']:.1%} – {w['high']:.1%}** "
            f"(± {w['half width']:.1%})")
    strata = [(s, (disputes_share if s == "disputes" else wt * (1 - disputes_share) / 0.96), p, c)
              for s, wt, p, c in testset.STRATA]
    syn = testset.synthetic_pipeline()
    return (info, _df(testset.stratified_rate()), _df(testset.priority_table()),
            _kv(testset.kappa_se(0.88, 0.58, 400)), _kv(testset.weighted_pass_rate(strata)),
            _df(testset.contamination()), _df(syn["funnel"] + syn["coverage"]))


def score_view(answer, judge_model, judge_acc, flagged, session=None):
    v = score.judge(answer, judge_model, session)
    info = (f"**{'PASS' if v['pass'] else 'FAIL'}** · {v['why']} · judged by *{v['judged_by']}*"
            + (f" (${v['judge_cost_usd']:.4f})" if v["judge_cost_usd"] else "") + f"\n\n{v['reason']}")
    scores = _df([{"criterion": c, "score": v["scores"][c], "gating": g, "weight": w} for c, _, g, w in score.RUBRIC])
    jury = _kv({"one judge": judge_acc, "jury of 3 (majority)": score.jury(judge_acc),
                "jury of 5": score.jury(judge_acc, 5)})
    rg = score.rogan_gladen(flagged, 0.85, 0.93)
    return (info, scores, jury, _df(score.bradley_terry()), _df(score.position_bias()), _kv(rg),
            _df(score.threshold_tradeoff()))


def grounding_view(claims_text, verifier, true_rate, session=None):
    claims = [c.strip() for c in claims_text.splitlines() if c.strip()]
    r = grounding.verify_claims(claims, verifier, session) if claims else {"claims": [], "faithfulness": 0,
                                                                            "verified_by": "-"}
    info = f"**Faithfulness {r['faithfulness']}** · verified by *{r['verified_by']}*"
    rel = _df([{"reply": n, **{k: v for k, v in grounding.relevance(world.ASHA, a).items() if k != "regenerated questions"}}
               for n, a in [("final", world.FINAL), ("off topic", world.OFF_TOPIC)]])
    s = grounding.sprt_stream(true_rate=true_rate)
    sprt = _kv({k: v for k, v in s.items() if k != "path"})
    return (info, _df(r["claims"]), rel, _df(grounding.asha_chunks()), _kv(grounding.ranking_metrics([2, 2, 0, 1, 0])),
            sprt, pd.DataFrame(s["path"]))


def agents_view(path_text, accuracy, calls, version):
    path = [p.strip() for p in path_text.replace("→", ",").split(",") if p.strip()]
    t = agenteval.trajectory(path) if path else {"score": 0}
    info = (f"**Trajectory score {t['score']}** · end-to-end with {int(calls)} calls at {accuracy:.1%}: "
            f"**{agenteval.end_to_end(accuracy, int(calls))}**")
    sim = [{k: v for k, v in agenteval.simulate(v).items() if k != "turns"} for v in ("v12", "v13")]
    return (info, _kv(t), _df(agenteval.trajectory_table()), _df(agenteval.asha_calls()),
            _df(agenteval.turn_checks(version)), _df(sim),
            _kv({k: v for k, v in agenteval.sessions().items() if k != "example"}))


def reliability_view(b, c, k, outage, errors_as_pass, edited):
    m = reliability.mcnemar(int(b), int(c))
    info = (f"**PR vs main:** b = {int(b)}, c = {int(c)} → χ² {m['χ²']}, p {m['p']}: **{m['verdict']}** · noise at "
            f"k = {int(k)}: ± {reliability.score_sd(int(k))} points")
    h = reliability.harness(outage=outage, errors_count_as_pass=errors_as_pass)
    live = reliability.LIVE_3_DEC if edited else reliability.RELEASE_V13
    return (info, _df(reliability.sd_table()), _kv(h), _df(reliability.holm(reliability.PR_4412)),
            _kv(reliability.drift_check(live=live)), _df(reliability.canary_table()))


def trace_view(random_share, user_label):
    labels = {"model": 3, "intent": 40, "outcome": 4}
    if user_label:
        labels["user"] = 1_200_000
    return (trace.waterfall_html(), _df(trace.breakdown()), _df(trace.gen_ai_attributes()),
            _kv(trace.tail_sampling(random_share=random_share)), _kv(trace.cardinality(labels)),
            _df(trace.PLATFORMS), trace.OTEL_CODE + "\n\n" + trace.LANGFUSE_CODE + "\n\n" + trace.OPIK_CODE)


def cost_view(hit, dispute_share, rho):
    rc = cost.reply_cost(cached=16_800)
    base = rc["total cents"] - cost.cached_part(1.0)
    info = (f"**Asha's reply at {hit:.0%} cache hits: {base + cost.cached_part(hit):.2f}¢** · queue wait at "
            f"{rho:.0%} utilisation: **{cost.queue_wait(rho)} × service time**")
    return (info, _df(rc["rows"]), _df(cost.cache_curve()), _kv(cost.per_resolved()),
            _kv(cost.daily_bill(dispute_share=dispute_share)), _df(cost.asha_latency()), _df(cost.queue_table()),
            _df(cost.hedging_table()))


def experiment_view(p1, p2, rho, looks, days):
    n = experiment.n_per_arm(p1, p2, rho)
    info = f"**{n:,.0f} conversations per arm** to see {p1:.0%} → {p2:.0%}" + (f" (CUPED ρ {rho})" if rho else "")
    t = experiment.thompson(days=int(days))
    return (info, _kv(experiment.srm(41_870, 42_130)), _kv(experiment.peeking(looks=int(looks), tests=600)),
            _df(experiment.pareto()), _kv(experiment.non_inferiority(-1.0, 0.8, -2.0)),
            _kv(experiment.interleave_test()), _df(t["daily"]), _df(t["beliefs"]))


def monitor_view(dispute_share, slide_from, slide):
    others = {k: v * (1 - dispute_share) / 0.97 for k, v in monitor.NORMAL.items() if k != "disputes"}
    today = {"disputes": dispute_share, **others}
    p = monitor.psi(monitor.NORMAL, today)
    info = f"**PSI {p['PSI']}: {p['band']}**"
    series = monitor.canary_series(drop_week=None, slide_from=int(slide_from), slide=slide, seed=43)
    cs = monitor.cusum(series)
    sh = monitor.shewhart(series)
    info += (f" · slide of {slide} from week {int(slide_from)}: Shewhart alarms {sh['alarm weeks'] or 'none'}, "
             f"CUSUM alarm week {cs['alarm week'] or 'none'}")
    return (info, _df(p["rows"]), _df(monitor.feedback_volume()), _kv(monitor.feedback_correction()),
            pd.DataFrame({"week": range(1, 53), "score": series, "CUSUM": cs["path"]}))


LEVERS = ["paired_gate", "ab_test", "calibration", "judge_cache", "tail_sampling"]


def design_view(levers, k, live_share, replies, symptom):
    d = capstone.Design(**{lv: lv in (levers or []) for lv in LEVERS}, repeat_runs=int(k),
                        live_judged_share=live_share, replies_per_day=int(replies))
    c = capstone.compare(d)
    info = (f"**Release: {c['release days (yours)']} days, ${c['release $ (yours)']}** (deck {c['release days (deck)']}, "
            f"${c['release $ (deck)']}) · **${c['$ a month (yours)']:,} a month** (deck ${c['$ a month (deck)']:,})")
    t = capstone.triage(symptom) if symptom.strip() else {}
    return (info, _df(capstone.release(d)), _df(capstone.monthly(d)), _df(capstone.blind_spots(d)),
            _kv(t) if t else _df([]), _df(capstone.decisions()))


def build_ui():
    import gradio as gr

    judge_choices = [("offline (rubric rules, free)", "offline")] + [(m.label, m.key) for m in models.MODELS.values()
                                                                     if m.provider == "claude"]
    with gr.Blocks(title="Evals Playground") as demo:
        gr.HTML('<div style="font:700 24px system-ui;margin:4px 0">🧪 Evals Playground</div>'
                '<div style="font:14px system-ui;color:#4b5563">ExampleBank\'s assistant and one conversation: Asha, '
                '3 Dec, "PowerCo ne ₹2,340 do baar kaat liya!" An early draft said the refund takes "3 days"; the '
                'policy says within 5 working days. Each tab is one way of catching that. Concepts are numbered as in '
                'the Evals decks; "LLM n", "RAG n", "SD n" and "Agents n" link back to the earlier tracks.</div>')
        status = gr.Markdown(f"**Answering now:** {providers.mode()}")
        session = gr.State({})
        with gr.Accordion("🔑 API keys (optional): Claude, OpenAI, Gemini, Grok", open=False):
            gr.Markdown("Keys typed here stay in **this browser tab only**, in memory. Everything runs free offline. "
                        "With a Claude key, pick a Claude model as the judge (Step 2) or the claim verifier (Step 3).")
            with gr.Row():
                boxes = {p: gr.Textbox(type="password", label=f"{keys.PROVIDERS[p][2]} key") for p in keys.PROVIDERS}
            use = gr.Button("Use these keys", variant="primary")

            def apply_keys(sess, *vals):
                sess = dict(sess or {})
                for p, v in zip(keys.PROVIDERS, vals):
                    if v and v.strip():
                        sess[p] = v.strip()
                return sess, f"**Answering now:** {providers.mode(sess)}"
            use.click(apply_keys, [session, *boxes.values()], [session, status])
        with gr.Accordion("🗺️ Bridge map: the 33 Evals concepts and the earlier concepts they build on", open=False):
            gr.HTML(concepts.map_html())
            gr.Markdown(concepts.bridge_table())

        with gr.Tab("🌉 0 · From Agents to evals"):
            b0 = gr.Button("Show the two replies", variant="primary")
            r0 = gr.Markdown()
            e0 = gr.Dataframe(label="Reading 10 vs counting 200", wrap=True)
            j0 = gr.Dataframe(label="\"3 days\", caught nine ways", wrap=True)
            w0 = gr.Dataframe(label="What changes from the earlier tracks", wrap=True)
            s0 = gr.Dataframe(label="What it costs to know")
            b0.click(bridge_view, None, [r0, e0, j0, w0, s0])

        with gr.Tab("🧪 1 · Test set"):
            gr.HTML(header(1))
            gr.Markdown(back(1, 2, 3, 4))
            with gr.Row():
                tk = gr.Number(31, label="Failures found (1)", precision=0)
                tn = gr.Number(200, label="Random traces read", precision=0)
                ts = gr.Slider(0.01, 0.30, 0.04, step=0.01, label="Disputes' share of live traffic (3)")
            tb = gr.Button("Count", variant="primary")
            ti = gr.Markdown()
            with gr.Row():
                tst = gr.Dataframe(label="Pooling vs keeping weights", wrap=True)
                tp = gr.Dataframe(label="Priority: share × severity × reach", wrap=True)
            with gr.Row():
                tka = gr.Dataframe(label="κ with an error bar (2)")
                tw = gr.Dataframe(label="Golden set, weighted by traffic (3)")
            with gr.Row():
                tc = gr.Dataframe(label="Contamination scan", wrap=True)
                tsy = gr.Dataframe(label="Synthetic cases and coverage (4)", wrap=True)
            tb.click(testset_view, [tk, tn, ts], [ti, tst, tp, tka, tw, tc, tsy])

        with gr.Tab("⚖️ 2 · Score"):
            gr.HTML(header(2))
            gr.Markdown(back(5, 6, 7, 8))
            sa = gr.Textbox(world.DRAFT, label="Reply to score (try the final: change \"3 days\" to \"within 5 working days\")",
                            lines=3)
            with gr.Row():
                sm = gr.Dropdown(judge_choices, value="offline", label="Judge (6)")
                sj = gr.Slider(0.6, 0.99, 0.85, step=0.01, label="One judge's accuracy")
                sf = gr.Slider(0.05, 0.30, 0.14, step=0.01, label="Share the judge flags (8)")
            sb = gr.Button("Score", variant="primary")
            si = gr.Markdown()
            with gr.Row():
                ssc = gr.Dataframe(label="Rubric v4 (21)")
                sjy = gr.Dataframe(label="Jury")
            with gr.Row():
                sbt = gr.Dataframe(label="Bradley–Terry from pairwise results (7)")
                spb = gr.Dataframe(label="Position bias: judge both orders")
            with gr.Row():
                srg = gr.Dataframe(label="Rogan–Gladen correction (8)")
                stt = gr.Dataframe(label="Where to cut the judge's p(fail)")
            sb.click(score_view, [sa, sm, sj, sf, session], [si, ssc, sjy, sbt, spb, srg, stt])

        with gr.Tab("📎 3 · Grounding"):
            gr.HTML(header(3))
            gr.Markdown(back(9, 10, 11, 12))
            gc = gr.Textbox("\n".join(world.DRAFT_CLAIMS), label="Claims, one per line (11)", lines=6)
            with gr.Row():
                gv = gr.Dropdown(judge_choices, value="offline", label="Claim verifier")
                gr_ = gr.Slider(0.002, 0.012, 0.006, step=0.001, label="Live hallucination rate on disputes (12)")
            gb = gr.Button("Check", variant="primary")
            gi = gr.Markdown()
            gcl = gr.Dataframe(label="Claim by claim", wrap=True)
            with gr.Row():
                grl = gr.Dataframe(label="Relevance (9)", wrap=True)
                gch = gr.Dataframe(label="Asha's top 5 chunks (10)", wrap=True)
                gm = gr.Dataframe(label="Ranking metrics")
            with gr.Row():
                gs = gr.Dataframe(label="SPRT on the dispute stream")
                gp = gr.LinePlot(x="replies", y="evidence", label="Evidence (alarm at 2.94)")
            gb.click(grounding_view, [gc, gv, gr_, session], [gi, gcl, grl, gch, gm, gs, gp])

        with gr.Tab("🛠️ 4 · Agents"):
            gr.HTML(header(4))
            gr.Markdown(back(13, 14, 15, 16))
            ap = gr.Textbox(", ".join(agenteval.ASHA_PATH), label="Trajectory: steps, comma-separated (try issue_refund)")
            with gr.Row():
                aa = gr.Slider(0.90, 1.0, 0.96, step=0.002, label="Accuracy per tool call (13)")
                ac = gr.Slider(1, 10, 4, step=1, label="Tool calls")
                av = gr.Radio(["v12", "v13"], value="v12", label="Prompt version (15)")
            ab = gr.Button("Grade", variant="primary")
            ai = gr.Markdown()
            with gr.Row():
                at = gr.Dataframe(label="Your trajectory (14)")
                att = gr.Dataframe(label="Trajectories compared", wrap=True)
            acl = gr.Dataframe(label="Asha's tool calls", wrap=True)
            atc = gr.Dataframe(label="Turn by turn", wrap=True)
            with gr.Row():
                asi = gr.Dataframe(label="Simulated customers")
                ase = gr.Dataframe(label="Sessions days apart (16)")
            ab.click(agents_view, [ap, aa, ac, av], [ai, at, att, acl, atc, asi, ase])

        with gr.Tab("🔁 5 · Run reliably"):
            gr.HTML(header(5))
            gr.Markdown(back(17, 18, 19, 20))
            with gr.Row():
                rb_ = gr.Number(12, label="Cases main ✓ PR ✗ (b)", precision=0)
                rc = gr.Number(2, label="Cases main ✗ PR ✓ (c)", precision=0)
                rk = gr.Slider(1, 10, 3, step=1, label="Runs per case (17)")
            with gr.Row():
                ro = gr.Checkbox(False, label="Tool outage tonight (18)")
                rp = gr.Checkbox(False, label="Harness counts errors as passes")
                re_ = gr.Checkbox(True, label="Someone edited the live prompt (20)")
            rbt = gr.Button("Run", variant="primary")
            ri = gr.Markdown()
            with gr.Row():
                rsd = gr.Dataframe(label="Noise vs runs")
                rh = gr.Dataframe(label="Four outcome states")
            rho_ = gr.Dataframe(label="Nine checks, Holm-corrected (19)", wrap=True)
            with gr.Row():
                rdr = gr.Dataframe(label="Manifest hash")
                rca = gr.Dataframe(label="Canary size", wrap=True)
            rbt.click(reliability_view, [rb_, rc, rk, ro, rp, re_], [ri, rsd, rh, rho_, rdr, rca])

        with gr.Tab("🔭 6 · Trace"):
            gr.HTML(header(6))
            gr.Markdown(back(21, 22, 23, 24))
            with gr.Row():
                xr = gr.Slider(0.0, 0.2, 0.02, step=0.01, label="Random share kept (21)")
                xu = gr.Checkbox(False, label="Add a user ID label to metrics (22)")
            xb = gr.Button("Trace Asha's reply", variant="primary")
            xw = gr.HTML()
            with gr.Row():
                xbd = gr.Dataframe(label="Where 9.1 s went")
                xg = gr.Dataframe(label="gen_ai attributes", wrap=True)
            with gr.Row():
                xt = gr.Dataframe(label="Tail sampling")
                xc = gr.Dataframe(label="Metric series")
            xp = gr.Dataframe(label="Langfuse and Opik (23, 24)", wrap=True)
            xcode = gr.Code(language="python", label="OpenTelemetry, Langfuse, Opik")
            xb.click(trace_view, [xr, xu], [xw, xbd, xg, xt, xc, xp, xcode])

        with gr.Tab("💰 7 · Cost & speed"):
            gr.HTML(header(7))
            gr.Markdown(back(25, 26))
            with gr.Row():
                ch = gr.Slider(0.0, 1.0, 1.0, step=0.05, label="Cache hit rate (25)")
                cd = gr.Slider(0.01, 0.40, 0.03, step=0.01, label="Disputes' share of traffic")
                cr = gr.Slider(0.3, 0.95, 0.7, step=0.01, label="Provider utilisation (26)")
            cb = gr.Button("Price it", variant="primary")
            ci = gr.Markdown()
            with gr.Row():
                crw = gr.Dataframe(label="Asha's reply, line by line", wrap=True)
                ccc = gr.Dataframe(label="Cache curve")
            with gr.Row():
                cpr = gr.Dataframe(label="Per resolved dispute")
                cbl = gr.Dataframe(label="Daily bill from the mix")
            with gr.Row():
                cla = gr.Dataframe(label="Asha's 9.1 s")
                cq = gr.Dataframe(label="Queueing")
                chg = gr.Dataframe(label="Hedging slow tool calls")
            cb.click(cost_view, [ch, cd, cr], [ci, crw, ccc, cpr, cbl, cla, cq, chg])

        with gr.Tab("🧫 8 · Experiment"):
            gr.HTML(header(8))
            gr.Markdown(back(27, 28, 29, 30))
            with gr.Row():
                e1 = gr.Slider(0.5, 0.95, 0.74, step=0.01, label="Control resolution rate")
                e2 = gr.Slider(0.5, 0.99, 0.78, step=0.01, label="Variant resolution rate")
                er = gr.Slider(0.0, 0.9, 0.0, step=0.1, label="CUPED correlation ρ")
            with gr.Row():
                el = gr.Slider(1, 20, 10, step=1, label="Looks at the result (peeking)")
                ed = gr.Slider(2, 7, 3, step=1, label="Bandit days (30)")
            eb = gr.Button("Run", variant="primary")
            ei = gr.Markdown()
            with gr.Row():
                esr = gr.Dataframe(label="Sample ratio check")
                epk = gr.Dataframe(label="A/A tests with peeking")
            with gr.Row():
                epa = gr.Dataframe(label="Models: quality, cost, speed (28)")
                eni = gr.Dataframe(label="Non-inferiority")
            eil = gr.Dataframe(label="Interleaving (29)")
            with gr.Row():
                eda = gr.Dataframe(label="Bandit: traffic by day")
                ebe = gr.Dataframe(label="Beliefs", wrap=True)
            eb.click(experiment_view, [e1, e2, er, el, ed], [ei, esr, epk, epa, eni, eil, eda, ebe])

        with gr.Tab("📡 9 · Monitor"):
            gr.HTML(header(9))
            gr.Markdown(back(31, 32, 33))
            with gr.Row():
                md_ = gr.Slider(0.01, 0.40, 0.21, step=0.01, label="Disputes' share today (32)")
                ms = gr.Slider(5, 50, 30, step=1, label="Model starts sliding in week (33)")
                mz = gr.Slider(0.0, 3.0, 1.0, step=0.1, label="Slide (points)")
            mb = gr.Button("Monitor", variant="primary")
            mi = gr.Markdown()
            with gr.Row():
                mp = gr.Dataframe(label="PSI by intent")
                mf = gr.Dataframe(label="Feedback (31)", wrap=True)
                mc = gr.Dataframe(label="Weighting the thumbs-down")
            mpl = gr.LinePlot(x="week", y="CUSUM", label="CUSUM (alarm above 4)")
            mb.click(monitor_view, [md_, ms, mz], [mi, mp, mf, mc, mpl])

        with gr.Tab("🎯 10 · Pick the metric"):
            gr.HTML(header(10))
            gr.Markdown(back(*concepts.LABS[10][2]))
            xr = gr.Textbox(metrics.CASES[3][1], label="A reply to Asha (try changing one word)", lines=2)
            with gr.Row():
                xo = gr.Dropdown(["free text", "label", "summary", "agent"], value="free text", label="What it outputs")
                xh = gr.Checkbox(True, label="We have reference answers")
                xk = gr.Dropdown(["high", "low"], value="high", label="Risk if wrong")
                xb = gr.Slider(0, 20, 10, step=1, label="Budget, $ per 1,000 replies")
            xbtn = gr.Button("Score it and plan", variant="primary")
            xi = gr.Markdown()
            xone = gr.Dataframe(label="Every metric on this reply", wrap=True)
            xsc = gr.Dataframe(label="Scorecard: 8 replies, people's label vs each metric", wrap=True)
            with gr.Row():
                xse = gr.Dataframe(label="Which metrics agree with people", wrap=True)
                xpl = gr.Dataframe(label="Your metric plan", wrap=True)
            xtq = gr.Dataframe(label="What could go wrong? How would I catch it? Where is the evidence?", wrap=True)
            xbtn.click(metric_view, [xr, xo, xh, xk, xb], [xi, xone, xsc, xse, xpl, xtq])

        with gr.Tab("🏁 Capstone · Your platform"):
            gr.Markdown("Pick your levers. The release budget for v13 and the monthly plan run on your design.")
            dl = gr.CheckboxGroup(LEVERS, value=LEVERS, label="Levers on")
            with gr.Row():
                dk = gr.Slider(1, 5, 3, step=1, label="Nightly runs per case (17)")
                dls = gr.Slider(0.0, 0.05, 0.02, step=0.005, label="Share of replies judged live (12)")
                dr = gr.Number(1_000_000, label="Replies a day", precision=0)
            ds = gr.Textbox("quality drops and nobody deployed", label="Incident symptom (playbook)")
            dbtn = gr.Button("Evaluate my design", variant="primary")
            do = gr.Markdown()
            with gr.Row():
                drl = gr.Dataframe(label="One release, PR to 100 %", wrap=True)
                dmo = gr.Dataframe(label="$ a month", wrap=True)
            dbs = gr.Dataframe(label="Blind spots", wrap=True)
            dtr = gr.Dataframe(label="Playbook: where to look first", wrap=True)
            dde = gr.Dataframe(label="Decision register: 33 decisions", wrap=True)
            dbtn.click(design_view, [dl, dk, dls, dr, ds], [do, drl, dmo, dbs, dtr, dde])
        gr.Markdown("<sub>ExampleBank, Asha, PowerCo and every number are invented for teaching. The simulators use "
                    "the decks' illustrative numbers: they show the direction and size of each effect, not "
                    "production measurements.</sub>")
    return demo


def launch(share: bool | None = None, port: int | None = None, password: str | None = None, **kw):
    """Start the playground. In Colab, share=True by default and a public link is printed."""
    import gradio as gr
    demo = build_ui()
    if os.environ.get("LLMLAB_NO_LAUNCH") == "1":        # CI: build the app to test it, don't serve it
        print("Playground built (not launched: LLMLAB_NO_LAUNCH=1).")
        return demo
    if share is None:
        share = "google.colab" in sys.modules
    auth = ("learner", password) if password else None
    from llmlab.guide import HEAD
    demo.launch(share=share, server_port=port, auth=auth, prevent_thread_lock=True, css=CSS, head=HEAD,
                theme=gr.themes.Soft(), quiet=True, **kw)
    if not share:
        print(f"Playground running at http://127.0.0.1:{port or os.environ.get('GRADIO_SERVER_PORT', 7860)}")
    return demo

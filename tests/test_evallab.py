"""The eval engines, the numbers the notebooks teach, the back-links, the exercise checks and the playground, all
offline."""
import os

os.environ.setdefault("LLMLAB_OFFLINE", "1")
os.environ["LLMLAB_NO_PROMPT"] = "1"
os.environ["LLMLAB_NO_LAUNCH"] = "1"

import inspect  # noqa: E402
import json  # noqa: E402

from evallab import (agenteval, bridge, capstone, checks, concepts, cost, experiment, grounding, metrics,  # noqa: E402
                     monitor, quiz, reliability, score, testset, trace, world)


# ------------------------------------------------------------------ the course itself
def test_concepts_and_back_links():
    concepts.check()
    assert sorted(i for lab in concepts.LABS.values() for i in lab[2]) == list(range(1, 45))
    new_in_track = {1, 2, 7, 22, 23, 24, 27, 30}
    for i in range(1, 34):
        assert bool(concepts.BACK.get(i)) == (i not in new_in_track), i
    box = concepts.back_box(6)
    assert "From earlier tracks" in box and "colab.research.google.com" in box
    assert concepts.back_box(1) == ""           # nothing earlier: no box, no re-teaching


def test_back_links_point_only_at_earlier_tracks():
    for rows in concepts.BACK.values():
        for track, cid, why in rows:
            assert track in ("LLM", "RAG", "SD", "Agents")
            e = concepts.earlier(track, cid)
            assert e["url"].endswith(".ipynb") and not why.endswith(".")


def test_quiz():
    for lab in range(0, 12):
        assert len(quiz.QUIZ[lab]) == 3
        assert quiz.check(lab, quiz.answers(lab)) == 3


def test_exercise_checks_accept_the_reference_and_reject_a_stub():
    for name, fn in inspect.getmembers(checks, inspect.isfunction):
        if not name.startswith("check_"):
            continue
        ref = getattr(checks, "ref_" + name[len("check_"):])
        assert fn(ref) is ref

        def stub(*a, **k):
            raise NotImplementedError
        assert fn(stub) is ref


def test_story():
    assert "₹2,340" in world.FINAL and "5 working days" in world.FINAL and "3 days" in world.DRAFT
    assert testset.asha_case()["id"] == "GD-0412"


# ------------------------------------------------------------------ Step 1 · test set
def test_test_set_numbers():
    assert checks.ref_wilson(31, 200) == (0.111, 0.212)
    assert testset.weighted_pass_rate()["traffic-weighted pass rate"] == 0.879
    assert round(testset.kappa(0.88, 0.58), 2) == 0.71
    assert [row["cases"] for row in testset.synthetic_pipeline()["funnel"]] == [1000, 820, 700, 640]


# ------------------------------------------------------------------ Step 2 · score
def test_rubric_gates_the_draft_and_judge_is_corrected():
    assert not score.judge(world.DRAFT)["pass"]
    assert score.judge(world.FINAL)["pass"]
    assert round(score.jury(0.85), 3) == 0.939
    assert round(score.elo_expected(1580, 1500), 3) == 0.613
    assert score.rogan_gladen(0.14, 0.85, 0.93)["true fail rate"] == "9.0%"


# ------------------------------------------------------------------ Step 3 · grounding
def test_grounding():
    assert grounding.faithfulness(world.DRAFT_CLAIMS)["faithfulness"] == 0.83
    assert grounding.faithfulness(world.FINAL_CLAIMS)["faithfulness"] == 1.0
    assert checks.ref_ndcg([2, 2, 0, 1, 0]) == 0.99
    assert grounding.sample_size(0.003, 0.006) == 7813
    surge = grounding.sprt_stream()
    assert surge["alarm time"] == "11:44"
    assert grounding.sprt_stream(true_rate=0.003)["alarm time"] == "no alarm today"


# ------------------------------------------------------------------ Step 4 · agents
def test_agent_evals():
    assert round(agenteval.end_to_end(0.96, 4), 3) == 0.849
    rows = {r["trajectory"]: r for r in agenteval.trajectory_table()}
    assert rows["Asha, v13 (one retry)"]["score"] == 0.98
    assert rows["Refunds directly (forbidden)"]["score"] == 0
    assert agenteval.simulate("v13")["goal success"] > agenteval.simulate("v12")["goal success"]
    assert agenteval.runs_needed() == 278


# ------------------------------------------------------------------ Step 5 · run reliably
def test_reliability():
    assert checks.ref_mcnemar(12, 2) == 5.79
    assert reliability.family_error()["chance of a false alarm somewhere"] == 0.37
    assert not reliability.drift_check()["match"]
    gate = reliability.ci_gate()
    assert gate[-1]["decision"] == "block"


# ------------------------------------------------------------------ Steps 6-7 · trace, cost
def test_trace_and_cost():
    spans = trace.asha_trace()
    assert len(spans) == 12 and len(spans[0]["trace_id"]) == 32
    assert trace.breakdown()[-1]["seconds"] == 9.1
    assert round(cost.reply_cost()["total cents"], 2) == 3.96
    assert round(cost.fan_out(6), 2) == 0.74


# ------------------------------------------------------------------ Steps 8-9 · experiment, monitor
def test_experiment_and_monitor():
    assert experiment.n_per_arm(0.74, 0.78) == 1780
    assert experiment.ips()["IPS estimate"] == 0.779
    assert monitor.psi(monitor.NORMAL, monitor.DEC_3)["band"] == "major shift"
    assert checks.ref_psi(monitor.NORMAL, monitor.DEC_3) == 0.387
    rows = {r["story"]: r for r in monitor.drift_table()}
    assert rows["slow slide from week 30"]["CUSUM alarm"] == 38


# ------------------------------------------------------------------ capstone and playground
def test_capstone(tmp_path):
    d = capstone.Design()
    rel = capstone.release(d)
    assert rel[-1]["days"] == 8.5 and rel[-1]["eval $"] == 523
    assert capstone.monthly(d)[-1]["$ a month"] == 16310
    assert len(capstone.decisions()) == 33 and len(capstone.playbook()) == 12
    p = capstone.save(d, tmp_path / "d.json")
    assert json.loads(p.read_text())["design"]["ab_test"]
    assert bridge.eval_share()


def test_playground_views_and_ui():
    from evallab import playground as P
    P.bridge_view()
    P.metric_view(metrics.CASES[4][1], "free text", True, "high", 10)
    P.testset_view(31, 200, 0.04)
    P.score_view(world.DRAFT, "offline", 0.85, 0.14)
    P.grounding_view("\n".join(world.DRAFT_CLAIMS), "offline", 0.006)
    P.agents_view(", ".join(agenteval.ASHA_PATH), 0.96, 4, "v12")
    P.reliability_view(12, 2, 3, True, True, True)
    P.trace_view(0.02, True)
    P.cost_view(1.0, 0.21, 0.78)
    P.experiment_view(0.74, 0.78, 0.5, 10, 3)
    P.monitor_view(0.21, 30, 1.0)
    P.design_view(P.LEVERS, 3, 0.02, 1_000_000, "quality drops and nobody deployed")
    P.build_ui()


# ------------------------------------------------------------------ Lab 10 · Pick the metric
def test_lexical_metrics():
    assert metrics.exact_match("The refund, of ₹2,340!", "the refund of ₹2,340") is True
    assert metrics.bleu(metrics.REFERENCE, metrics.REFERENCE) == 1.0
    assert metrics.rouge(metrics.REFERENCE, metrics.REFERENCE)["rougeL"] == 1.0
    assert metrics.bertscore(metrics.REFERENCE, metrics.REFERENCE)["f1"] == 1.0
    assert metrics.field_match("in five working days", metrics.REFERENCE)


def test_overlap_and_meaning_miss_a_changed_number():
    wrong = metrics.CASES[3][1]
    assert metrics.bleu(wrong, metrics.REFERENCE) > metrics.bleu(metrics.CASES[1][1], metrics.REFERENCE)
    assert metrics.embedding_similarity(wrong, metrics.REFERENCE) > 0.95
    assert metrics.answer_correctness(wrong)["score"] == 0 and not metrics.rule_checks(wrong)["pass"]


def test_judges_and_scorecard():
    assert metrics.dag(metrics.CASES[7][1])["score"] == 0
    assert metrics.dag(metrics.CASES[1][1])["score"] == 5
    assert metrics.jury_vote(metrics.CASES[4][1])["send to a person"]
    sep = {r["metric"]: r for r in metrics.separation()}
    assert sep["BLEU"]["right replies failed"] > 0 and sep["embedding sim"]["wrong replies passed"] > 0
    assert sep["DAG (0, 1, 3, 4, 6, 18)"]["agrees with people"] == "8/8"
    assert metrics.safety_suite(1)["unsafe"] > metrics.safety_suite(2)["unsafe"] == 0
    names = [r["metric"] for r in metrics.choose("label", risk="low")]
    assert "Exact match" in names and "Safety suite" not in names

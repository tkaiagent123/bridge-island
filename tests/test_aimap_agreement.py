"""Sample agreement as a review flag: fingerprints, a(e), and the two flags on the same entries."""

from tests.test_aimap_run import Scripted, oracle_text

from bridge_island.aimap import agreement, run
from bridge_island.aimap import providers as P
from bridge_island.aimap.task import Task, plain_task

LAT = "PlanningDisplay.nav_lat_deg"


def _trials(pattern: list[bool], task: Task) -> list[run.Trial]:
    """One sample per item: True gives the right mapping, False drops a range transform."""
    out = []
    for i, good in enumerate(pattern):
        text = oracle_text(task, "high", drop_range=not good)
        prov = Scripted(lambda t, r, text=text: text, task)
        out.append(run.run_model_trial(task, prov, i, repairs=0))
    return out


def test_the_same_answer_has_the_same_fingerprint_and_a_different_one_does_not() -> None:
    task = plain_task("aviation")
    good, bad, good2 = _trials([True, False, True], task)
    mark = {
        t.index: {r.entry: r.behaviour for r in t.evaluation.results} for t in (good, bad, good2)
    }
    assert mark[0] == mark[2]
    assert mark[0][LAT] != mark[1][LAT]
    assert all(mark[0][e] == mark[1][e] for e in mark[0] if e != LAT)


def test_agreement_flags_a_wrong_entry_that_stated_confidence_misses() -> None:
    task = plain_task("aviation")
    trials = _trials([False, False, False, True, True], task)
    a = agreement.entry_agreement(trials)
    key = ("scripted", "test-model", task.variant, task.id, LAT)
    assert a[key] == 0.6
    rows = {r["metric"]: r for r in agreement.flag_rows(trials, seed=1, tau=0.8)}
    assert rows["escape_rate_confidence"]["value"] == 1.0  # every wrong entry was marked high
    assert rows["escape_rate_agreement"]["value"] == 0.0  # disagreement caught all three
    assert rows["escape_rate_either"]["value"] == 0.0
    assert rows["escape_rate_agreement"]["wrong_accepted_entries"] == 3


def test_unanimous_wrong_answers_are_not_flagged_by_agreement() -> None:
    task = plain_task("aviation")
    trials = _trials([False] * 4, task)
    rows = {r["metric"]: r["value"] for r in agreement.flag_rows(trials, seed=1, tau=0.8)}
    assert rows["escape_rate_agreement"] == 1.0  # a model can be consistently wrong
    assert rows["review_load_agreement"] == 0.0


def test_one_sample_gives_no_agreement_rows_and_controls_never_count() -> None:
    task = plain_task("aviation")
    assert agreement.agreement_rows(_trials([True], task)) == []
    assert agreement.agreement_rows([run.run_control("oracle", task)] * 3) == []


def test_temperature_is_part_of_the_cassette_key_and_is_range_checked() -> None:
    req = P.Request("t", 0, 0, "prompt")
    try:
        P.set_temperature(0)
        cold = P.request_key("p", "m", req)
        P.set_temperature(1)
        assert P.request_key("p", "m", req) != cold
    finally:
        P.set_temperature(0)
    for bad in (-0.1, 2.5):
        try:
            P.set_temperature(bad)
        except ValueError:
            continue
        raise AssertionError("an out-of-range temperature was accepted")


def test_the_experiment_writes_the_agreement_files_for_several_samples(
    tmp_path, monkeypatch
) -> None:
    task = plain_task("aviation")
    calls = {"n": 0}

    def reply(t: Task, r: P.Request) -> str:
        calls["n"] += 1
        return oracle_text(t, "high", drop_range=r.trial % 2 == 0)

    class Live(Scripted):
        def __init__(self, *a, **k) -> None:
            super().__init__(reply, task)

    monkeypatch.setattr(run, "live_provider", lambda name, model: Live())
    files = run.ai_mapping(
        tmp_path,
        1,
        "aviation",
        provider="anthropic",
        model="x",
        trials=3,
        cassettes=tmp_path / "c",
        temperature=1,
    )
    assert {"agreement", "flags"} <= set(files)
    assert files["flags"].read_text().count("escape_rate_agreement") == 1
    P.set_temperature(0)

"""Sample agreement as a review flag, compared with the model's stated confidence.

Run the same prompt k times at a temperature above 0 (``--trials k --temperature T``). For each
hand-written entry of a case, ``a(e)`` is the share of the k samples whose proposed entry behaves
like the most common answer (same wiring, same outputs on fixed test values). An entry is flagged
by agreement when ``a(e) < tau``. Both flags are then judged on the same wrong, accepted entries:

* escape rate: the share of wrong, accepted entries the flag does not mark;
* review load: the share of scored entries in accepted proposals the flag marks.

Only model trials count; the controls are deterministic and would agree with themselves.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from typing import Any

from bridge_island.aimap import score
from bridge_island.aimap.evaluate import ACCEPTED
from bridge_island.aimap.stats import bootstrap, ratio

WRONG = (score.WRONG_FLAGGED, score.WRONG_UNFLAGGED)
SCORED = (
    score.CORRECT,
    score.WRONG_FLAGGED,
    score.WRONG_UNFLAGGED,
    score.REMOVED_HANDLED,
    score.REMOVED_GUESSED,
    score.EXTRA,
)
DEFAULT_TAU = 0.8


def _groups(trials: Sequence[Any]) -> dict[tuple[str, str, str, str], list[Any]]:
    groups: dict[tuple[str, str, str, str], list[Any]] = {}
    for t in trials:
        if t.model == "control":
            continue
        groups.setdefault((t.source, t.model, t.task.variant, t.task.id), []).append(t)
    return groups


def entry_agreement(trials: Sequence[Any]) -> dict[tuple[str, str, str, str, str], float]:
    """``a(e)`` for every (provider, model, variant, case, entry) with two or more samples."""
    out: dict[tuple[str, str, str, str, str], float] = {}
    for key, items in _groups(trials).items():
        if len(items) < 2:
            continue
        marks: dict[str, list[str]] = {}
        for t in items:
            for r in t.evaluation.results:
                marks.setdefault(r.entry, []).append(r.behaviour or r.cls)
        for entry, seen in marks.items():
            modal = Counter(seen).most_common(1)[0][1]
            entry_key = (*key, entry)
            out[entry_key] = modal / len(items)
    return out


def agreement_rows(trials: Sequence[Any]) -> list[dict[str, Any]]:
    """One row per entry: how many samples, and the share that agree with the modal answer."""
    counts = {k: len(v) for k, v in _groups(trials).items()}
    return [
        {
            "provider": p,
            "model": m,
            "variant": v,
            "case": c,
            "entry": e,
            "samples": counts[(p, m, v, c)],
            "agreement": round(a, 4),
        }
        for (p, m, v, c, e), a in sorted(entry_agreement(trials).items())
    ]


def _case_rows(trials: Sequence[Any], tau: float) -> list[dict[str, Any]]:
    """Per case and model: counts the flag measures are built from."""
    agree = entry_agreement(trials)
    rows: list[dict[str, Any]] = []
    for key, items in sorted(_groups(trials).items()):
        if len(items) < 2:
            continue
        c: Counter[str] = Counter()
        for t in items:
            if t.evaluation.status != ACCEPTED:
                continue
            for r in t.evaluation.results:
                if r.cls not in SCORED:
                    continue
                by_conf = r.confidence in score.FLAGGED
                by_agree = agree.get((*key, r.entry), 1.0) < tau
                c["scored"] += 1
                c["review_conf"] += by_conf
                c["review_agree"] += by_agree
                if r.cls in WRONG:
                    c["wrong"] += 1
                    c["missed_conf"] += not by_conf
                    c["missed_agree"] += not by_agree
                    c["missed_both"] += not (by_conf or by_agree)
        rows.append({"provider": key[0], "model": key[1], "variant": key[2], **c})
    return rows


def _total(rows: Sequence[dict[str, Any]], name: str) -> int:
    return sum(int(r.get(name, 0)) for r in rows)


STATS = {
    "escape_rate_confidence": lambda rows: ratio(
        _total(rows, "missed_conf"), _total(rows, "wrong")
    ),
    "escape_rate_agreement": lambda rows: ratio(
        _total(rows, "missed_agree"), _total(rows, "wrong")
    ),
    "escape_rate_either": lambda rows: ratio(_total(rows, "missed_both"), _total(rows, "wrong")),
    "review_load_confidence": lambda rows: ratio(
        _total(rows, "review_conf"), _total(rows, "scored")
    ),
    "review_load_agreement": lambda rows: ratio(
        _total(rows, "review_agree"), _total(rows, "scored")
    ),
}
DESCRIBE = {
    "escape_rate_confidence": "wrong accepted entries not marked low or medium",
    "escape_rate_agreement": "wrong accepted entries whose sample agreement is at or above tau",
    "escape_rate_either": "wrong accepted entries neither flag marks",
    "review_load_confidence": "scored entries in accepted proposals marked low or medium",
    "review_load_agreement": "scored entries in accepted proposals with agreement below tau",
}


def flag_rows(trials: Sequence[Any], seed: int, tau: float = DEFAULT_TAU) -> list[dict[str, Any]]:
    """Both flags per provider, model and variant, with seeded 95% intervals over cases."""
    by: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for r in _case_rows(trials, tau):
        by.setdefault((r["provider"], r["model"], r["variant"]), []).append(r)
    out: list[dict[str, Any]] = []
    for (p, m, v), items in sorted(by.items()):
        for name, (value, lo, hi) in bootstrap(items, STATS, seed).items():
            out.append(
                {
                    "provider": p,
                    "model": m,
                    "variant": v,
                    "metric": name,
                    "value": "" if value is None else round(value, 4),
                    "ci95_low": "" if lo is None else round(lo, 4),
                    "ci95_high": "" if hi is None else round(hi, 4),
                    "cases": len(items),
                    "wrong_accepted_entries": _total(items, "wrong"),
                    "tau": tau,
                    "meaning": DESCRIBE[name],
                }
            )
    return out

"""Longitudinal opportunity records with three comparators (directive §5). Records only; no retrieval, fusion or
adaptive weighting.

  A  CONVENTIONAL_MARKET_ANALYSIS          derived mechanically from the radar population (no judgment)
  B  FRESH_AI_INTERPRETATION                manually supplied; no Sentinel history references allowed
  C  HISTORY_INFORMED_AI_INTERPRETATION     manually supplied; must cite the Sentinel research history it used

Each assessment is a per-member stance (FAVOR | NEUTRAL | AVOID) with a rationale, committed (hashed) at a
recorded time. An assessment counts PROSPECTIVELY for a horizon only if committed BEFORE that horizon matures
(observed + h); otherwise it is LATE for that horizon. All comparators are scored against ONE shared set of
hypothetical outcomes (opportunity.observe_outcomes), so no comparator sees a different future.

No comparator is claimed superior. Tallies are DESCRIPTIVE ONLY until the Founder freezes horizons, a metric and a
minimum prospective sample. Same-scan members are correlated; n counts members, not independent trials.
"""
import hashlib, json

from .opportunity import HORIZONS_MIN, HORIZON_STATUS, NS, _canon

COMPARATORS = {"A": "CONVENTIONAL_MARKET_ANALYSIS", "B": "FRESH_AI_INTERPRETATION",
               "C": "HISTORY_INFORMED_AI_INTERPRETATION"}
STANCES = ("FAVOR", "NEUTRAL", "AVOID")
PROPOSED_METRIC = ("per comparator and horizon: mean net-of-estimated-cost hypothetical return of FAVOR members minus "
                   "the mean over all assessed members (PROPOSED, NOT FROZEN)")


def _digest(x):
    return hashlib.sha256(_canon(x)).hexdigest()


def conventional_assessment(pop_record):
    """A: RANKED -> FAVOR (with rank); EXCLUDED -> AVOID (with its reasons); others not assessed."""
    st = {}
    for m in pop_record["members"]:
        if m["status"] == "RANKED":
            st[m["symbol"]] = {"stance": "FAVOR", "rationale": f"radar rank {m['rank']}; setups {'+'.join(m['setups'])}"}
        elif m["status"] == "EXCLUDED":
            st[m["symbol"]] = {"stance": "AVOID", "rationale": "; ".join(m["reasons"])}
    body = {"comparator": "A", "kind": COMPARATORS["A"], "assessor": pop_record["ranking_method"],
            "committed_ns": pop_record["observed_ns"], "informed_by": [], "history_refs": [], "stances": st}
    return dict(body, assessment_digest=_digest(body))


def manual_assessment(comparator, assessor, committed_ns, stances, informed_by=(), history_refs=(), model=None):
    """B or C, supplied by hand (for example a pasted AI assessment). Validated, then hashed."""
    if comparator not in ("B", "C"):
        raise ValueError("manual assessments are comparator B or C")
    if comparator == "B" and history_refs:
        raise ValueError("B is a FRESH interpretation: it may not cite Sentinel research history")
    if comparator == "C" and not history_refs:
        raise ValueError("C must cite the Sentinel research history it used (history_refs)")
    for r in history_refs:
        if not isinstance(r, dict) or not r.get("ref") or not r.get("digest"):
            raise ValueError("each history_ref needs 'ref' (path/ID) and 'digest' (commit or sha256)")
    if set(informed_by) - {"A", "B"} or comparator in informed_by:
        raise ValueError("informed_by may list only earlier comparators A/B")
    clean = {}
    for sym, s in stances.items():
        if s.get("stance") not in STANCES:
            raise ValueError(f"{sym}: stance must be one of {STANCES}")
        clean[sym] = {"stance": s["stance"], "rationale": str(s.get("rationale", ""))}
    body = {"comparator": comparator, "kind": COMPARATORS[comparator], "assessor": assessor,
            "committed_ns": str(int(committed_ns)), "informed_by": sorted(informed_by),
            "history_refs": [dict(r) for r in history_refs], "model": model or {"identity": None}, "stances": clean}
    return dict(body, assessment_digest=_digest(body))


def longitudinal_record(pop_record, assessments):
    members = {m["symbol"] for m in pop_record["members"]}
    obs = int(pop_record["observed_ns"])
    comps = {}
    for a in assessments:
        body = {k: v for k, v in a.items() if k != "assessment_digest"}
        if _digest(body) != a["assessment_digest"]:
            raise ValueError(f"assessment {a['comparator']} altered after commitment")
        if a["comparator"] in comps:
            raise ValueError(f"duplicate comparator {a['comparator']}")
        unknown = set(a["stances"]) - members
        if unknown:
            raise ValueError(f"stances for non-members: {sorted(unknown)}")
        t = int(a["committed_ns"])
        comps[a["comparator"]] = dict(a, horizon_eligibility={
            str(h): ("PROSPECTIVE" if t < obs + h * 60 * NS else "LATE_NOT_PROSPECTIVE") for h in HORIZONS_MIN})
    if "A" not in comps:
        raise ValueError("comparator A (conventional) is required as the baseline")
    core = {"population_record_id": pop_record["record_id"], "data_class": pop_record["data_class"],
            "observed_ns": pop_record["observed_ns"], "information_cutoff_ns": pop_record["information_cutoff_ns"],
            "members": sorted(members), "comparators": comps}
    return dict(core, longitudinal_id=_digest(core), horizons_min=list(HORIZONS_MIN), horizon_status=HORIZON_STATUS,
                proposed_metric=PROPOSED_METRIC,
                evaluation={"status": "NOT_EVALUATED", "superiority_claim": "NONE",
                            "requires": "Founder-frozen horizons, metric and minimum prospective sample"},
                independence_note="members of one scan share an instant and a market: correlated, not independent")


def descriptive_tally(long_rec, outcome_record):
    """Per comparator/horizon: counts and mean net hypothetical return by stance, PROSPECTIVE horizons only.
    DESCRIPTIVE ONLY: not an evaluation, not a superiority finding."""
    if outcome_record.get("parent_record_id") != long_rec["population_record_id"]:
        raise ValueError("outcomes belong to a different population record")
    out_by = {m["symbol"]: m["outcomes"] for m in outcome_record["members"]}
    res = {}
    for c, a in sorted(long_rec["comparators"].items()):
        res[c] = {}
        for h in map(str, HORIZONS_MIN):
            if a["horizon_eligibility"][h] != "PROSPECTIVE":
                res[c][h] = {"status": "LATE_NOT_PROSPECTIVE"}; continue
            by = {s: [] for s in STANCES}
            for sym, st in a["stances"].items():
                o = out_by.get(sym, {}).get(h, {})
                if o.get("status") == "OBSERVED":
                    by[st["stance"]].append(o["net_of_estimated_cost"])
            res[c][h] = {s: {"n": len(v), "mean_net": round(sum(v) / len(v), 6) if v else None} for s, v in by.items()}
    return {"longitudinal_id": long_rec["longitudinal_id"], "outcome_record_id": outcome_record["record_id"],
            "kind": "DESCRIPTIVE_ONLY", "superiority_claim": "NONE", "tally": res}


# ------------------------------------------------------------------ CLI (local files only; no network)
def main(argv=None):
    """attach: add a manually supplied B or C assessment to a scan's longitudinal record. The commitment time is the
    moment this command runs (not self-reported), so an assessment cannot be backdated.
    tally:  descriptive per-comparator tallies from an outcome report."""
    import argparse, os, sys, time
    ap = argparse.ArgumentParser(prog="sl_pt_001i.longitudinal")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("attach"); a.add_argument("--scan-report", required=True); a.add_argument("--assessment", required=True)
    a.add_argument("--longitudinal", help="existing longitudinal_record.json to extend (default: the scan's A-only record)")
    a.add_argument("--out", required=True)
    t = sub.add_parser("tally"); t.add_argument("--longitudinal", required=True); t.add_argument("--outcome-report", required=True)
    args = ap.parse_args(argv)
    def load(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    if args.cmd == "attach":
        rep = load(args.scan_report); pop = rep["population_record"]
        prior = load(args.longitudinal) if args.longitudinal else rep["longitudinal_record"]
        spec = load(args.assessment)
        new = manual_assessment(spec["comparator"], spec["assessor"], time.time_ns(), spec["stances"],
                                spec.get("informed_by", ()), spec.get("history_refs", ()), spec.get("model"))
        rec = longitudinal_record(pop, [{k: v for k, v in c.items() if k != "horizon_eligibility"}
                                        for c in prior["comparators"].values()] + [new])
        os.makedirs(args.out, exist_ok=True)
        path = os.path.join(args.out, f"longitudinal_{rec['longitudinal_id'][:12]}.json")
        with open(path, "w", newline="\n") as f:
            json.dump(rec, f, indent=2, sort_keys=True)
        print(f"{path}\n  {new['comparator']} committed; eligibility {rec['comparators'][new['comparator']]['horizon_eligibility']}")
    else:
        print(json.dumps(descriptive_tally(load(args.longitudinal), load(args.outcome_report)["outcome_record"]), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Longitudinal opportunity records with three comparators (directive I-3S §5, corrected in Strike I-4 §5).
Records only; no retrieval, fusion or adaptive weighting.

  A  CONVENTIONAL_MARKET_ANALYSIS          derived mechanically from the radar population (deterministic)
  B  FRESH_AI_INTERPRETATION                manually supplied; common package only, no Sentinel history supplied
  C  HISTORY_INFORMED_AI_INTERPRETATION     manually supplied; common package plus recorded Sentinel references

ADMISSIBILITY (Strike I-4 §5). Committing before an outcome matures does NOT show the assessor lacked intervening
market information. So every comparison shares:
  - one common INFORMATION CUTOFF (the scan's), and one common INFORMATION PACKAGE (hashed) given to B and C;
  - one explicit DECISION DEADLINE; the forward evaluation period for ALL comparators begins AT the deadline, with
    reference prices taken from the last bar completed by the deadline (not from the scan instant);
  - a record of the information supplied to each comparator, and a disclosure of uncontrolled model exposure.
An assessment committed after the deadline, or without the common package, or without an exposure disclosure, is
RETAINED but INADMISSIBLE for the prospective comparison. Hashes establish record integrity, not informational
independence: the absence of history citations in B does not prove B was isolated from Sentinel context.

No comparator is claimed superior. Tallies are DESCRIPTIVE ONLY until the Founder freezes horizons, a metric and a
minimum prospective sample. Same-scan members are correlated; n counts members, not independent trials.
"""
import hashlib, json

from .opportunity import HORIZONS_MIN, HORIZON_STATUS, NS, _canon, observe_outcomes

COMPARATORS = {"A": "CONVENTIONAL_MARKET_ANALYSIS", "B": "FRESH_AI_INTERPRETATION",
               "C": "HISTORY_INFORMED_AI_INTERPRETATION"}
STANCES = ("FAVOR", "NEUTRAL", "AVOID")
DECISION_WINDOW_S = 300                     # PROPOSED: deadline = information cutoff + 5 min
PROPOSED_METRIC = ("per admissible comparator and horizon, measured from the decision deadline: mean net-of-estimated-"
                   "cost hypothetical return of FAVOR members minus the mean over all assessed members (PROPOSED)")


def _digest(x):
    return hashlib.sha256(_canon(x)).hexdigest()


def information_package(pop_record, scan=None):
    """The COMMON market information every comparator receives: the population (statuses, reasons, scores,
    reference prices, costs) and, when available, each member's metrics, all as of the information cutoff."""
    metrics = {m["symbol"]: m.get("metrics") for m in (scan or {}).get("population", [])}
    pkg = {"population_record_id": pop_record["record_id"], "information_cutoff_ns": pop_record["information_cutoff_ns"],
           "members": [dict(m, metrics=metrics.get(m["symbol"])) for m in pop_record["members"]],
           "task": "for each member: FAVOR / NEUTRAL / AVOID for a long entry at the decision deadline, held 5/15/30 "
                   "min, net of the estimated round-trip cost; one-line rationale"}
    return dict(pkg, package_digest=_digest(pkg))


def conventional_assessment(pop_record, package_digest):
    """A: RANKED -> FAVOR (with rank); EXCLUDED -> AVOID (with its reasons); others not assessed."""
    st = {}
    for m in pop_record["members"]:
        if m["status"] == "RANKED":
            st[m["symbol"]] = {"stance": "FAVOR", "rationale": f"radar rank {m['rank']}; setups {'+'.join(m['setups'])}"}
        elif m["status"] == "EXCLUDED":
            st[m["symbol"]] = {"stance": "AVOID", "rationale": "; ".join(m["reasons"])}
    body = {"comparator": "A", "kind": COMPARATORS["A"], "assessor": pop_record["ranking_method"],
            "committed_ns": pop_record["information_cutoff_ns"],
            "information_supplied": [{"kind": "COMMON_PACKAGE", "digest": package_digest}], "history_refs": [],
            "uncontrolled_exposure": "none: deterministic function of the common package", "stances": st}
    return dict(body, assessment_digest=_digest(body))


def manual_assessment(comparator, assessor, committed_ns, stances, information_supplied, uncontrolled_exposure,
                      history_refs=(), model=None):
    """B or C, supplied by hand (e.g. a pasted AI assessment). Structurally validated and hashed; admissibility is
    decided by longitudinal_record against the common cutoff, package and deadline."""
    if comparator not in ("B", "C"):
        raise ValueError("manual assessments are comparator B or C")
    if comparator == "B" and history_refs:
        raise ValueError("B is a FRESH interpretation: Sentinel history may not be supplied to it")
    if comparator == "C" and not history_refs:
        raise ValueError("C must record the Sentinel references supplied to it (history_refs)")
    for r in history_refs:
        if not isinstance(r, dict) or not r.get("ref") or not r.get("digest"):
            raise ValueError("each history_ref needs 'ref' (path/ID) and 'digest' (commit or sha256)")
    for i in information_supplied:
        if not isinstance(i, dict) or not i.get("kind") or not i.get("digest"):
            raise ValueError("each information_supplied item needs 'kind' and 'digest'")
    clean = {}
    for sym, s in stances.items():
        if s.get("stance") not in STANCES:
            raise ValueError(f"{sym}: stance must be one of {STANCES}")
        clean[sym] = {"stance": s["stance"], "rationale": str(s.get("rationale", ""))}
    body = {"comparator": comparator, "kind": COMPARATORS[comparator], "assessor": assessor,
            "committed_ns": str(int(committed_ns)), "information_supplied": [dict(i) for i in information_supplied],
            "history_refs": [dict(r) for r in history_refs], "uncontrolled_exposure": str(uncontrolled_exposure or ""),
            "model": model or {"identity": None}, "stances": clean}
    return dict(body, assessment_digest=_digest(body))


def _admissibility(a, package_digest, deadline_ns):
    why = []
    if int(a["committed_ns"]) > deadline_ns:
        why.append("committed after the common decision deadline")
    kinds = [i["kind"] for i in a["information_supplied"]]
    if {"kind": "COMMON_PACKAGE", "digest": package_digest} not in a["information_supplied"]:
        why.append("common information package not recorded as supplied")
    extra = [k for k in kinds if k not in ("COMMON_PACKAGE", "SENTINEL_HISTORY")]
    if extra:
        why.append(f"additional market information supplied: {extra}")
    if a["comparator"] == "B" and "SENTINEL_HISTORY" in kinds:
        why.append("Sentinel history supplied to B")
    if a["comparator"] in ("B", "C") and not a["uncontrolled_exposure"].strip():
        why.append("uncontrolled model exposure not disclosed")
    return ("ADMISSIBLE" if not why else "INADMISSIBLE"), why


def longitudinal_record(pop_record, assessments, package_digest, decision_deadline_ns=None):
    members = {m["symbol"] for m in pop_record["members"]}
    cutoff = int(pop_record["information_cutoff_ns"])
    deadline = cutoff + DECISION_WINDOW_S * NS if decision_deadline_ns is None else int(decision_deadline_ns)
    if deadline < cutoff:
        raise ValueError("decision deadline precedes the information cutoff")
    comps = {}
    for a in assessments:
        body = {k: v for k, v in a.items() if k not in ("assessment_digest", "admissibility", "inadmissible_reasons")}
        if _digest(body) != a["assessment_digest"]:
            raise ValueError(f"assessment {a['comparator']} altered after commitment")
        if a["comparator"] in comps:
            raise ValueError(f"duplicate comparator {a['comparator']}")
        unknown = set(a["stances"]) - members
        if unknown:
            raise ValueError(f"stances for non-members: {sorted(unknown)}")
        adm, why = _admissibility(a, package_digest, deadline)
        comps[a["comparator"]] = dict(body, assessment_digest=a["assessment_digest"], admissibility=adm,
                                      inadmissible_reasons=why)
    if "A" not in comps:
        raise ValueError("comparator A (conventional) is required as the baseline")
    core = {"population_record_id": pop_record["record_id"], "data_class": pop_record["data_class"],
            "common_information_cutoff_ns": str(cutoff), "common_information_package_digest": package_digest,
            "decision_deadline_ns": str(deadline), "evaluation_start_ns": str(deadline),
            "members": sorted(members), "comparators": comps}
    return dict(core, longitudinal_id=_digest(core), horizons_min=list(HORIZONS_MIN), horizon_status=HORIZON_STATUS,
                decision_window_status="PROPOSED", proposed_metric=PROPOSED_METRIC,
                evaluation={"status": "NOT_EVALUATED", "superiority_claim": "NONE",
                            "requires": "Founder-frozen horizons, metric and minimum prospective sample"},
                integrity_note="hashes establish record integrity, not informational independence",
                independence_note="members of one scan share an instant and a market: correlated, not independent")


def comparison_outcomes(pop_record, feed, start_ns):
    """Forward outcomes for the comparison, measured FROM the decision deadline: each member's reference price is the
    close of the last bar completed by start_ns (within one minute). Rejected members included."""
    base = json.loads(json.dumps(pop_record))
    for m in base["members"]:
        if m["reference_close"] is None:
            continue
        done = [b for b in feed.bars(m["symbol"]) if b[0] + 60 * NS <= start_ns]
        if done and start_ns - (done[-1][0] + 60 * NS) < 60 * NS:
            m["reference_close"] = done[-1][4]
            m["reference_provenance"] = "DEADLINE_BAR_CLOSE"         # raw bar close; never a legacy display value
        else:
            m["reference_close"] = None; m["outcomes"] = {str(h): {"status": "NO_REFERENCE_AT_START"} for h in HORIZONS_MIN}
    out = observe_outcomes(base, feed, start_ns)
    out["evaluation_start_ns"] = str(start_ns)
    out.pop("record_id"); out["record_id"] = _digest(out)
    return out


def descriptive_tally(long_rec, comparison_record):
    """Per ADMISSIBLE comparator and horizon: counts and mean net hypothetical return by stance, from the comparison
    outcomes (forward period starting at the deadline). DESCRIPTIVE ONLY: not an evaluation or superiority finding."""
    if comparison_record.get("parent_record_id") != long_rec["population_record_id"]:
        raise ValueError("outcomes belong to a different population record")
    if comparison_record.get("evaluation_start_ns") != long_rec["evaluation_start_ns"]:
        raise ValueError("comparison outcomes must start at the common decision deadline")
    out_by = {m["symbol"]: m["outcomes"] for m in comparison_record["members"]}
    res = {}
    for c, a in sorted(long_rec["comparators"].items()):
        if a["admissibility"] != "ADMISSIBLE":
            res[c] = {"status": "INADMISSIBLE", "reasons": a["inadmissible_reasons"]}; continue
        res[c] = {}
        for h in map(str, HORIZONS_MIN):
            by = {s: [] for s in STANCES}
            for sym, st in a["stances"].items():
                o = out_by.get(sym, {}).get(h, {})
                if o.get("status") == "OBSERVED":
                    by[st["stance"]].append(o["net_of_estimated_cost"])
            res[c][h] = {s: {"n": len(v), "mean_net": round(sum(v) / len(v), 6) if v else None} for s, v in by.items()}
    return {"longitudinal_id": long_rec["longitudinal_id"], "outcome_record_id": comparison_record["record_id"],
            "kind": "DESCRIPTIVE_ONLY", "superiority_claim": "NONE", "tally": res}


# ------------------------------------------------------------------ CLI (local files only; no network)
def main(argv=None):
    """package: write the common information package a B/C assessor must be given (and its digest).
    attach:  add a manually supplied B or C assessment. The commitment time is when this command runs (never
             self-reported), so it cannot be backdated.
    tally:   descriptive per-comparator tallies from an outcome report's comparison outcomes."""
    import argparse, os, time
    ap = argparse.ArgumentParser(prog="sl_pt_001i.longitudinal")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("package"); p.add_argument("--scan-report", required=True); p.add_argument("--out", required=True)
    a = sub.add_parser("attach"); a.add_argument("--scan-report", required=True); a.add_argument("--assessment", required=True)
    a.add_argument("--longitudinal", help="existing longitudinal record to extend (default: the scan's A-only record)")
    a.add_argument("--out", required=True)
    t = sub.add_parser("tally"); t.add_argument("--longitudinal", required=True); t.add_argument("--outcome-report", required=True)
    args = ap.parse_args(argv)

    def load(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)

    def save(obj, d, name):
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, name)
        with open(path, "w", newline="\n", encoding="utf-8") as f:
            json.dump(obj, f, indent=2, sort_keys=True)
        return path

    if args.cmd == "package":
        rep = load(args.scan_report)
        pkg = information_package(rep["population_record"], rep.get("scan"))
        lr = rep["longitudinal_record"]
        print(save(pkg, args.out, f"information_package_{pkg['package_digest'][:12]}.json"))
        print(f"  package_digest {pkg['package_digest']}\n  decision deadline (ns) {lr['decision_deadline_ns']}")
    elif args.cmd == "attach":
        rep = load(args.scan_report); pop = rep["population_record"]
        prior = load(args.longitudinal) if args.longitudinal else rep["longitudinal_record"]
        spec = load(args.assessment)
        new = manual_assessment(spec["comparator"], spec["assessor"], time.time_ns(), spec["stances"],
                                spec.get("information_supplied", ()), spec.get("uncontrolled_exposure", ""),
                                spec.get("history_refs", ()), spec.get("model"))
        rec = longitudinal_record(pop, list(prior["comparators"].values()) + [new],
                                  prior["common_information_package_digest"], int(prior["decision_deadline_ns"]))
        c = rec["comparators"][new["comparator"]]
        print(save(rec, args.out, f"longitudinal_{rec['longitudinal_id'][:12]}.json"))
        print(f"  {new['comparator']} {c['admissibility']} {c['inadmissible_reasons']}")
    else:
        print(json.dumps(descriptive_tally(load(args.longitudinal), load(args.outcome_report)["comparison_outcome_record"]),
                         indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""MARKET-008-I founder-local runner: outcome-blind census of asymmetric IEX quote disturbances.

  py -3.12 -m market002.census_run run --archive DIR --ledgers DIR --out DIR --expect-seal HEX
         --expect-ledger-a HEX [--expect-ledger-b HEX] [--expect-ledger-c HEX]

Never touches the network, credentials or any broker. Order of operations:
  1. archive digests and seal (= --expect-seal);
  2. MARKET-005 ledgers A/B/C: chain, header date/seed, declared policy, A = reference SHA-256, B/C = given
     SHA-256 or re-derived byte for byte (MARKET-007-I rule);
  3. MARKET-007 integrity: the reconstruction reproduces every RESOLVED frozen ledger outcome;
  4. phase 1 detection (data at or before each update only) -> detections.json written, SHA-256 recorded in
     DETECTIONS.sha256 and GATE.json;
  5. phase 2 reads detections.json back, checks its SHA-256, and only then evaluates outcomes, controls,
     IEX-displayed economics and MARKET-007 measurement contamination.
Any failure in 1-3 writes GATE.json (STOP) only (exit 3). detections.json and events_outcomes.jsonl.gz contain
IEX prices: keep them local. GATE.json, results.json and RESULTS.md hold aggregates.
"""
import argparse
import gzip
import hashlib
import json
import os
import sys
import time

from . import alloc, census, hist, recon, recon_run
from .engine import Replay
from .hist_run import peak_rss_mb

STOP, PASS = "STOP", "PASS"


def _json(obj):
    return json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=True, default=str) + "\n"


def _write(out, name, text):
    with open(os.path.join(out, name), "w", encoding="ascii", newline="\n") as f:
        f.write(text)


def run(archive, ledgers_dir, out, expect_seal, expect_a, expect_b=None, expect_c=None, log=print):
    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        raise SystemExit("refusing: output directory is not empty: " + out)
    t0 = time.monotonic()
    gate = {"classification": "RETROSPECTIVE_EXPLORATORY", "label": census.LABEL, "expected_seal": expect_seal,
            "ledgers": {}}

    def stop(reason, **kw):
        gate.update(status=STOP, reason=reason, **kw)
        _write(out, "GATE.json", _json(gate))
        return gate, None

    if not expect_a:
        return stop("--expect-ledger-a is required")
    try:
        m = hist.verify_archive(archive)
    except Exception as e:                                          # noqa: BLE001 - any archive failure stops
        return stop("archive verification failed: %s" % e)
    gate["archive_seal"] = m["seal"]
    if m["seal"] != expect_seal:
        return stop("archive seal differs from the expected seal")
    fx = hist.HistFixture(archive)
    log("archive verified; records %d" % fx.n_records)
    why, objs = recon_run.verify_ledgers(fx, ledgers_dir, {"A": expect_a, "B": expect_b, "C": expect_c}, gate, log)
    if why:
        return stop(why)
    rp = Replay(fx)
    rp._apply_until(fx.end)                    # quote and trade state only; no scoring, no decisions
    recs = [recon.reconstruct(rp.syms, e)[0] for pol in ("A", "B", "C")
            for e in recon_run.events_from_ledger(objs[pol], pol, fx.et_date)]
    con = {"checked": sum(r["consistency"]["checked"] for r in recs),
           "mismatch": sum(r["consistency"]["mismatch"] for r in recs)}
    gate["market007_consistency"] = con
    if con["mismatch"]:
        return stop("MARKET-007 reconstruction does not reproduce %d frozen ledger outcomes" % con["mismatch"])
    log("integrity verified; phase 1 detection")
    window = alloc.decision_window(fx)
    ctx = census.Context(rp, window)
    cands, opp = census.detect(ctx)
    frozen = census.freeze(cands, opp, window, {"et_date": fx.et_date, "archive_seal": fx.archive_seal})
    text = census.canonical(frozen)
    _write(out, "detections.json", text)
    sha = hashlib.sha256(text.encode("ascii")).hexdigest()
    _write(out, "DETECTIONS.sha256", sha + "  detections.json\n")
    gate.update(detections_sha256=sha, status=PASS,
                reason="archive seal, MARKET-005 ledger integrity and MARKET-007 outcome reproduction verified; "
                       "detection lists frozen before outcome evaluation")
    _write(out, "GATE.json", _json(gate))
    log("phase 1 frozen (%s); phase 2 outcomes" % sha[:16])
    with open(os.path.join(out, "detections.json"), encoding="ascii") as f:
        text2 = f.read()
    if hashlib.sha256(text2.encode("ascii")).hexdigest() != sha:
        raise SystemExit("detections.json changed between phases")
    frozen2 = json.loads(text2)
    evs = census.outcomes(ctx, frozen2)
    eps = {d: census.episodes(evs[d][census.PRIMARY]["widening"]) for d in census.DETECTORS}
    results = {"classification": "RETROSPECTIVE_EXPLORATORY", "label": census.LABEL, "gate": gate,
               "parameters": frozen2["parameters"], "opportunities": frozen2["opportunities"],
               "iex_vs_consolidated": ("IEX top of book only. Disturbances are changes in IEX's displayed quote; "
                                       "consolidated (NBBO) behaviour, executability and the reason a quote changed "
                                       "are unknown and not inferred."),
               "detectors": {}, "calibration": census.calibration(evs),
               "contamination_market007": census.contamination(recs, eps)}
    for d in census.DETECTORS:
        for c in census.CELLS:
            for cl in census.CLASSES:
                L = frozen2["lists"][d][c][cl]
                s = census.summarize_list(evs[d][c][cl], frozen2["opportunities"][d], c, cl, c == census.PRIMARY)
                s.update(candidates=L["candidates"],
                         evidentiary_events_refractory_300s=L["events_refractory_300s_evidentiary"])
                results["detectors"].setdefault(d, {}).setdefault(c, {})[cl] = s
    results["resources"] = {"records": fx.n_records, "seconds": round(time.monotonic() - t0, 1),
                            "peak_rss_mb": peak_rss_mb(), "note": "unbound observations of this run"}
    _write(out, "results.json", _json(results))
    _write(out, "RESULTS.md", summary_md(results))
    with gzip.open(os.path.join(out, "events_outcomes.jsonl.gz"), "wt", encoding="ascii", newline="\n") as f:
        for d in census.DETECTORS:
            for cl in census.CLASSES:
                for e in evs[d][census.PRIMARY][cl]:
                    f.write(json.dumps(e, sort_keys=True, ensure_ascii=True, default=str) + "\n")
    return gate, results


def summary_md(res):
    g = res["gate"]
    L = ["# MARKET-008-I census of asymmetric IEX quote disturbances (RETROSPECTIVE_EXPLORATORY)", "",
         "Gate: **%s** - %s" % (g["status"], g["reason"]),
         "Detection lists SHA-256 (frozen before outcomes): `%s`" % g["detections_sha256"], "",
         "**%s.** %s" % (res["label"], res["iex_vs_consolidated"]),
         "D1 and D2 are reported separately and never selected between. Motivating-event windows are excluded "
         "from every figure below and appear only in the calibration table of results.json.", "",
         "## Event counts (evidentiary, 60 s refractory) per cell", "",
         "| Detector | Cell | Widening events | Clusters | per 10k evaluable | Contraction events | Contraction "
         "opportunities |", "|---|---|---|---|---|---|---|"]
    for d, cells in res["detectors"].items():
        for c, x in cells.items():
            w, k = x["widening"], x["contraction"]
            L.append("| %s | %s | %d | %d | %s | %d | %s |" % (d, c, w["evidentiary_events"], w["evidentiary_clusters"],
                                                             w["events_per_10k_opportunities"],
                                                             k["evidentiary_events"], k["opportunities"]))
    L += ["", "## Primary cell (k4_f10), widening", ""]
    for d in res["detectors"]:
        w = res["detectors"][d][census.PRIMARY]["widening"]
        ev = w.get("evolution_event_level", {})
        L += ["### %s" % d, "",
              "- events %d, clusters %d, by side %s" % (w["evidentiary_events"], w["evidentiary_clusters"], w["by_side"]),
              "- first recovery s %s; sustained recovery s %s; no recovery in 300 s: %s; repeated displacement "
              "after recovery: %s" % (ev.get("first_recovery_s"), ev.get("sustained_recovery_s"),
                                       ev.get("no_recovery_within_300s"),
                                       ev.get("events_with_repeated_displacement_after_recovery")),
              "- horizon classes (event level): " + "; ".join(
                  "%ss %s" % (h, v["class_precedence"]) for h, v in w["horizons_event_level"].items()),
              "- controls: %s" % w.get("controls"), ""]
    L += ["MARKET-007 measurement contamination and IEX-displayed economics are in results.json "
          "(contamination_market007; economics_iex_displayed).", ""]
    return "\n".join(L)


def main(argv=None):
    if sys.version_info < (3, 12):
        raise SystemExit("Python 3.12 or later is required")
    ap = argparse.ArgumentParser(description="MARKET-008-I asymmetric IEX quote-disturbance census")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    for a in ("--archive", "--ledgers", "--out", "--expect-seal", "--expect-ledger-a"):
        r.add_argument(a, required=True)
    r.add_argument("--expect-ledger-b", default=None)
    r.add_argument("--expect-ledger-c", default=None)
    a = ap.parse_args(argv)
    low = lambda x: x.lower() if x else None
    gate, res = run(a.archive, a.ledgers, a.out, low(a.expect_seal), low(a.expect_ledger_a), low(a.expect_ledger_b),
                    low(a.expect_ledger_c))
    print("gate      :", gate["status"], "-", gate["reason"])
    if gate["status"] != PASS:
        return 3
    print("detections:", gate["detections_sha256"])
    print("results   :", os.path.join(a.out, "RESULTS.md"))
    print("resources :", res["resources"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""MARKET-012 founder-local execution (retrospective exploratory; aggregates only leave the machine).

Called by market012_local.py at the repository root, which verifies MARKET-012.sha256 first. Order:
  1. archive seal (= SEAL) and detections.json SHA-256 (= DETECTIONS);
  2. reference/market011_local.py SHA-256 (= M011_SCRIPT), loaded for the reproduction check;
  3. cases (first recovery via census.evolve), prior features, episode intervals;
  4. C0 = MARKET-011 controls reproduced; reproduction compared with the original match() and the MARKET-011
     review counts (recorded; a mismatch is flagged, never hidden);
  5. C1 / C2 matching, measurements at all delays, contrasts, strata, adequacy, overlap diagnostics.
Raw quotes never leave the archive; the review contains aggregates and basis-point statistics only.
"""
import gzip
import hashlib
import importlib.util
import json
import os
import time

from . import alloc, census, hist, m012, recon
from .engine import Replay, S
from .hist_run import peak_rss_mb

SEAL = "5960405711b100df8290310d11e7f31a77cc7886fe20fa816a9e7ccf30e45390"
DETECTIONS = "5bb842a862ca1a6d352adb417882aa5f1c67f86cd34ae4067ce703ce5c79a7c9"
M011_SCRIPT = "1d57b9a9ebf7b5a17e421bfdec16b037dfb515b06a0d2982819d4f25ad7dc5d0"
SOURCE_COMMIT = "2249ae4d510c3d880dabd196a44aaa7c5fe626ad"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_m011(path):
    with open(path, "rb") as f:
        if sha(f.read()) != M011_SCRIPT:
            raise SystemExit("STOP: reference/market011_local.py differs from the pinned MARKET-011 script")
    spec = importlib.util.spec_from_file_location("market011_reference", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def analyze(ctx, frozen, raw, ref=None, n_boot=m012.BOOT_B, log=print):
    m012.BOOT_B = n_boot
    hits = {}
    for n in ctx.syms:
        hits[n] = sorted(e["r"] for d in ("D1", "D2") for e in raw[d][m012.CELL]["widening"] if e["symbol"] == n)
    feats = m012.Features(ctx, hits)
    log("building MARKET-011 control pool (C0)")
    pool = m012.m011_pool(ctx, raw)
    out = {"detectors": {}, "overlap": {}}
    anchors_by_det = {}
    for d in m012.DETECTORS:
        log("detector %s: cases" % d)
        clist, excl = m012.cases(ctx, frozen, d)
        for c in clist:
            c["features"] = feats.at(c["e"]["symbol"], c["t"])
        iv = m012.episode_intervals(ctx, frozen, d, clist)
        cases_tl = [(c["t"], c["e"]) for c in clist]
        rep = {"cases_with_first_recovery": len(clist), "excluded": excl}
        pr = {"primary": m012.m011_pairs(cases_tl, pool, ctx, False),
              "activity_matched": m012.m011_pairs(cases_tl, pool, ctx, True)}
        rep["reproduced_counts"] = {k: m012.m011_counts(ctx, v) for k, v in pr.items()}
        rep["expected_from_market011_review"] = m012.M011_EXPECTED[d]
        if ref is not None:
            orig = {}
            for flag, name in ((False, "primary"), (True, "activity_matched")):
                a = ref.match(cases_tl, pool, ctx, recon.quote_state, flag)["all"]
                orig[name] = (a["matched"], a.get("5bp", {}).get("case"), a.get("5bp", {}).get("control"))
            rep["original_match_counts"] = orig
        rep["reproduced"] = all(tuple(rep["reproduced_counts"][k]) == tuple(m012.M011_EXPECTED[d][k])
                                for k in ("primary", "activity_matched"))
        log("detector %s: measuring %d cases" % (d, len(clist)))
        for c in clist:
            c["rec"], c["det"] = m012.measure_case(ctx, c)
        byid = {c["e"]["id"]: c for c in clist}
        anchors_by_det[d] = [(c["e"]["symbol"], c["t"]) for c in clist]
        det_out = {"market011_reproduction": rep, "control_sets": {}}
        for cs in m012.CONTROL_SETS:
            log("detector %s: control set %s" % (d, cs))
            if cs == "C0":
                matches = {cid: {"status": "UNMATCHED", "reason": "market011_rule"} for cid in byid}
                for n, t, u, s, a, b, cid in pr["primary"]:
                    matches[cid] = {"status": "MATCHED", "u": u, "features": feats.at(n, u)}
            else:
                matches = m012.match_new(ctx, clist, feats, iv, cs)
            pairs = []
            for cid, m in matches.items():
                if m["status"] != "MATCHED":
                    continue
                c = byid[cid]
                e = c["e"]
                pairs.append({"id": cid, "cluster": e["cluster"], "symbol": e["symbol"], "t": c["t"], "u": m["u"],
                              "case_recovery": c["rec"], "case_detection": c["det"],
                              "ctrl": m012.measure_control(ctx, e["symbol"], m["u"], e["side"], e["r"]),
                              "ctrl_features": m["features"], "nested_k8_f20": c["nested_k8_f20"],
                              "bucket": m012.cand_bucket(c["features"]["prior60s_candidates"]),
                              "sustained_at_first": c["evolve"]["sustained_recovery_s"] == c["evolve"]["first_recovery_s"]})
            co = {"adequacy": m012.adequacy(clist, pairs, matches), "recovery": {}, "detection": {},
                  "excluding_NVDA": {}, "by_symbol": {}, "strata": {}}
            for dk in map(m012.dkey, m012.DELAYS_US):
                seed = "%s|%s|%s|%s" % (m012.BOOT_SEED, d, cs, dk)
                co["recovery"][dk] = {cond: m012.contrast(pairs, "recovery", dk, cond, seed + "|" + cond)
                                      for cond in ("unconditional", "stable")}
                co["detection"][dk] = m012.contrast(pairs, "detection", dk, "unconditional", seed + "|det")
                nn = [p for p in pairs if p["symbol"] != "NVDA"]
                co["excluding_NVDA"][dk] = {cond: m012.contrast(nn, "recovery", dk, cond, seed, boot=False)
                                            for cond in ("unconditional", "stable")}
                co["by_symbol"][dk] = {s: m012.contrast([p for p in pairs if p["symbol"] == s], "recovery", dk,
                                                        "unconditional", seed, boot=False)
                                       for s in sorted(ctx.syms)}
                st = {}
                for name, f in (("nested_k8_f20", lambda p: str(p["nested_k8_f20"])),
                                ("prior60s_candidate_bucket", lambda p: p["bucket"]),
                                ("first_recovery_sustained_10s", lambda p: str(p["sustained_at_first"]))):
                    vals = sorted({f(p) for p in pairs})
                    st[name] = {v: m012.contrast([p for p in pairs if f(p) == v], "recovery", dk, "unconditional",
                                                 seed, boot=False) for v in vals}
                co["strata"][dk] = st
            det_out["control_sets"][cs] = co
            det_out.setdefault("_pairs", {})[cs] = pairs
        later = 0
        for c in clist:
            nxt = [x for x in frozen["lists"][d][m012.CELL]["widening"]["events"]
                   if x["symbol"] == c["e"]["symbol"] and c["t"] < x["r"] <= c["t"] + m012.MIN_LEAD]
            later += bool(nxt)
        det_out["cases_with_next_onset_within_61s"] = later
        det_out["effective"] = {"cases": len(clist), "clusters": len({c["e"]["cluster"] for c in clist}),
                                "symbols": len({c["e"]["symbol"] for c in clist}),
                                "by_symbol": {s: sum(1 for c in clist if c["e"]["symbol"] == s) for s in sorted(ctx.syms)}}
        det_out["decision"] = m012.verdict(det_out)
        out["detectors"][d] = det_out
    a1 = set((n, t // S) for n, t in anchors_by_det["D1"])
    a2 = anchors_by_det["D2"]
    out["overlap"]["D2_cases_sharing_D1_anchor_second"] = sum(
        1 for n, t in a2 if any((n, t // S + k) in a1 for k in (-1, 0, 1)))
    out["overlap"]["note"] = "D1 and D2 largely describe the same disturbances; they are not independent replications"
    return out


def run(archive, detections, out_dir, ref_path, n_boot=m012.BOOT_B, manifest_sha=None, log=print):
    t0 = time.monotonic()
    if hist.verify_archive(str(archive))["seal"] != SEAL:
        raise SystemExit("STOP: archive seal")
    with open(detections, "rb") as f:
        data = f.read()
    if sha(data) != DETECTIONS:
        raise SystemExit("STOP: detections.json SHA-256 differs from the pinned MARKET-008 detections")
    ref = load_m011(ref_path)
    fx = hist.HistFixture(str(archive))
    rp = Replay(fx)
    rp._apply_until(fx.end)
    ctx = census.Context(rp, alloc.decision_window(fx))
    log("archive and detections verified; reconstructing unsuppressed candidates")
    raw, _ = census.detect(ctx)
    res = analyze(ctx, json.loads(data), raw, ref, n_boot, log)
    return finish(res, out_dir, manifest_sha, fx, t0)


def finish(res, out_dir, manifest_sha, fx, t0):
    os.makedirs(out_dir, exist_ok=True)
    pairs = {d: res["detectors"][d].pop("_pairs") for d in res["detectors"]}
    review = {"study": "MARKET-012 temporal decay and mechanism falsification", "classification":
              "RETROSPECTIVE_EXPLORATORY (one IEX session; no inference beyond it)",
              "label": "IEX_TOP_OF_BOOK (not consolidated NBBO)", "seal": SEAL, "detections": DETECTIONS,
              "market011_script": M011_SCRIPT, "source_commit": SOURCE_COMMIT, "manifest_sha256": manifest_sha,
              "protocol": {"delays_s": [d / S for d in m012.DELAYS_US], "window_s": 1, "thresholds_bp": m012.THRESHOLDS,
                           "primary_threshold_bp": m012.PRIMARY_THR, "cell": m012.CELL,
                           "control_sets": {"C0": "MARKET-011 controls (reference; quiet by construction)",
                                            "C1": "unrestricted nearest earlier, same dollar spread, outside episodes, "
                                                  "follow-up ends >= 1 s before case onset",
                                            "C2": "C1 + prior-instability bucket, prior-5 s activity, spread "
                                                  "excursion and prior midrange within x2"},
                           "bootstrap": {"B": m012.BOOT_B, "unit": "MARKET-008 cluster", "seed": m012.BOOT_SEED}},
              "results": res}
    review["resources"] = {"records": getattr(fx, "n_records", None), "seconds": round(time.monotonic() - t0, 1),
                           "peak_rss_mb": peak_rss_mb()}
    text = json.dumps(review, indent=1, sort_keys=True, allow_nan=False, default=str)
    path = os.path.join(out_dir, "MARKET012_review.json")
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    with open(os.path.join(out_dir, "MARKET012_REVIEW.md"), "w", encoding="ascii", newline="\n") as f:
        f.write(review_md(review))
    with gzip.open(os.path.join(out_dir, "pairs_local.jsonl.gz"), "wt", encoding="ascii", newline="\n") as f:
        for d, cs in pairs.items():
            for name, ps in cs.items():
                for p in ps:
                    f.write(json.dumps({"detector": d, "control_set": name, **{k: v for k, v in p.items()
                                        if k != "ctrl_features"}}, sort_keys=True, default=str) + "\n")
    return path, sha(text.encode("ascii")), review


def review_md(r):
    L = ["# MARKET-012 review (RETROSPECTIVE_EXPLORATORY, one IEX session)", "",
         "Seal `%s`; detections `%s`; manifest `%s`." % (r["seal"][:16], r["detections"][:16], r["manifest_sha256"]),
         "IEX top of book only; associations, not mechanisms. D1 and D2 overlap heavily.", ""]
    for d, x in r["results"]["detectors"].items():
        rep = x["market011_reproduction"]
        L += ["## %s" % d, "",
              "**Decision (protocol rule): %s**" % x["decision"]["verdict"], "",
              "MARKET-011 reproduction: %s (reproduced %s; expected %s)." % (
                  "OK" if rep["reproduced"] else "MISMATCH", rep["reproduced_counts"],
                  rep["expected_from_market011_review"]),
              "Effective: %s cases, %s clusters, %s symbols; next onset within 61 s for %s cases." % (
                  x["effective"]["cases"], x["effective"]["clusters"], x["effective"]["symbols"],
                  x["cases_with_next_onset_within_61s"]), ""]
        for cs, co in x["control_sets"].items():
            a = co["adequacy"]
            L += ["### %s (matched %d of %d; unmatched %s)" % (cs, a["matched"], a["cases"], a["unmatched_reasons"]),
                  "", "| delay | n uncond | case % | ctrl % | delta pp | 95% cluster boot | n stable | delta pp stable |"
                  " excl. NVDA delta | detection-anchored delta |", "|---|---|---|---|---|---|---|---|---|---|"]
            for dk, v in co["recovery"].items():
                u, s = v["unconditional"], v["stable"]
                g = lambda z: z.get("same", {}).get("5bp", {})
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    dk, u["usable_pairs"], g(u).get("case_pct"), g(u).get("control_pct"), g(u).get("delta_pp"),
                    g(u).get("cluster_bootstrap_95"), s["usable_pairs"], g(s).get("delta_pp"),
                    g(co["excluding_NVDA"][dk]["unconditional"]).get("delta_pp"),
                    g(co["detection"][dk]).get("delta_pp")))
            L.append("")
    L += ["Same-side outward >= 5 bp within each 1 s window. Full detail (opposite side, midpoint, spread, 2 and 10 bp,"
          " censoring, strata, per-symbol, adequacy, oscillation) is in MARKET012_review.json.", ""]
    return "\n".join(L)

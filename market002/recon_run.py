"""MARKET-007-I founder-local runner: temporal price and liquidity reconstruction (retrospective exploratory).

  py -3.12 -m market002.recon_run run --archive DIR --ledgers DIR --out DIR --expect-seal HEX --expect-ledger-a HEX
         [--expect-ledger-b HEX] [--expect-ledger-c HEX] [--no-paths]

--ledgers holds the MARKET-005-E outputs ledger_A.jsonl, ledger_B.jsonl, ledger_C.jsonl.
Never touches the network, credentials or any broker. Release gate, in order:
  1. archive file digests and seal verified; seal equals --expect-seal;
  2. each ledger: hash chain valid; HEADER date and seed equal the archive's; declared policy matches the file;
     A's SHA-256 equals --expect-ledger-a; B and C equal their expected SHA-256 if given, otherwise they are
     re-derived from the archive with the MARKET-005-I policy replay and must match byte for byte;
  3. the reconstruction reproduces every RESOLVED frozen outcome in the ledgers (selected and placebo legs,
     both latencies) to the ledger's 4-decimal precision.
Any failure writes GATE.json (STOP) only and releases no derived result (exit 3).
Outputs: GATE.json, summary.json, SUMMARY.md (aggregates only) and events.jsonl.gz, paths.jsonl.gz (contain
IEX quote prices: keep them local, like the raw archive).
"""
import argparse
import gzip
import hashlib
import json
import os
import sys
import time

from . import alloc, hist, recon
from .engine import Replay
from .hist_run import peak_rss_mb
from .ledger import verify_chain

STOP, PASS = "STOP", "PASS"
FILES = {"A": "ledger_A.jsonl", "B": "ledger_B.jsonl", "C": "ledger_C.jsonl"}


def _json(obj):
    return json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=True, default=str) + "\n"


def _write(out, name, text):
    with open(os.path.join(out, name), "w", encoding="ascii", newline="\n") as f:
        f.write(text)


def read_ledger(path):
    with open(path, encoding="ascii", newline="") as f:
        text = f.read()
    return text, [json.loads(x) for x in text.splitlines()]


def events_from_ledger(objs, policy, et_date):
    out_ = {}
    for o in objs:
        if o["type"] == "OUTCOME":
            d = out_.setdefault(o["ref"], {"selected": {}, "placebo": {}})
            d["selected"][str(o["ell_s"])] = {"status": o["status"], "signed_bp": o["signed_bp"]}
            if "placebo_outcome" in o:
                po = o["placebo_outcome"]
                d["placebo"][str(o["ell_s"])] = {"status": po["status"], "signed_bp": po["signed_bp"]}
    evs = []
    for o in objs:
        if o["type"] != "ALERT":
            continue
        p = recon.local_from_epoch_us(o["t_us"], et_date)
        lo = out_.get(o["seq"], {"selected": {}, "placebo": {}})
        base = {"policy": policy, "observer": o["arm"], "seq": o["seq"], "p": p, "time": o["time"]}
        evs.append(dict(base, leg="selected", symbol=o["symbol"],
                        decision={k: o.get(k) for k in recon.DECISION_KEYS}, ledger_outcome=lo["selected"]))
        if o["placebo"] != "NONE":
            evs.append(dict(base, leg="placebo", symbol=o["placebo"], decision={}, ledger_outcome=lo["placebo"]))
    return evs


def verify_ledgers(fx, ledgers_dir, expect, gate, log):
    texts = {}
    for pol, name in FILES.items():
        path = os.path.join(ledgers_dir, name)
        if not os.path.exists(path):
            return "missing ledger file: " + name, None
        text, objs = read_ledger(path)
        sha = hashlib.sha256(text.encode("ascii")).hexdigest()
        info = {"file": name, "sha256": sha, "chain_valid": verify_chain(text.splitlines())}
        gate["ledgers"][pol] = info
        if not info["chain_valid"]:
            return "ledger hash chain invalid: " + name, None
        h = objs[0]
        if h.get("type") != "HEADER" or h.get("et_date") != fx.et_date or h.get("header_seed") != fx.header_seed:
            return "ledger header does not match the archive (date or seed): " + name, None
        declared = objs[1].get("policy") if len(objs) > 1 and objs[1].get("type") == "POLICY" else "A"
        if declared != pol:
            return "ledger %s declares policy %s" % (name, declared), None
        if expect.get(pol):
            info["check"] = "expected_sha256"
            if sha != expect[pol]:
                return "ledger %s SHA-256 differs from the expected value" % name, None
        else:
            log("re-deriving policy %s ledger from the archive" % pol)
            info["check"] = "rederived_byte_for_byte"
            if alloc.AllocReplay(fx, pol).run().ledger.text() != text:
                return "ledger %s differs from its deterministic re-derivation" % name, None
        texts[pol] = objs
    return None, texts


def run(archive, ledgers_dir, out, expect_seal, expect_a, expect_b=None, expect_c=None, keep_paths=True, log=print):
    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        raise SystemExit("refusing: output directory is not empty: " + out)
    t0 = time.monotonic()
    gate = {"classification": "RETROSPECTIVE_EXPLORATORY", "label": recon.LABEL, "expected_seal": expect_seal,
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
    why, objs = verify_ledgers(fx, ledgers_dir, {"A": expect_a, "B": expect_b, "C": expect_c}, gate, log)
    if why:
        return stop(why)
    log("ledgers verified; reconstructing quote state")
    rp = Replay(fx)
    rp._apply_until(fx.end)                    # quote and trade state only; no scoring, no decisions
    evs = [e for pol in ("A", "B", "C") for e in events_from_ledger(objs[pol], pol, fx.et_date)]
    recs, paths = [], []
    for e in evs:
        rec, pth = recon.reconstruct(rp.syms, e, keep_path=keep_paths)
        recs.append(rec)
        if keep_paths:
            paths.append({"policy": rec["policy"], "observer": rec["observer"], "seq": rec["seq"],
                          "leg": rec["leg"], "symbol": rec["symbol"], "time": rec["time"],
                          "columns": ["offset_s", "state", "bid", "ask", "age_s"], "path": pth})
    con = {"checked": sum(r["consistency"]["checked"] for r in recs),
           "mismatch": sum(r["consistency"]["mismatch"] for r in recs),
           "ledger_excluded": sum(r["consistency"]["ledger_excluded"] for r in recs)}
    gate["consistency"] = con
    if con["mismatch"]:
        bad = [dict(recon._ident(r), leg=r["leg"], details=r["consistency"]["details"]) for r in recs
               if r["consistency"]["mismatch"]][:20]
        return stop("reconstruction does not reproduce %d frozen ledger outcomes" % con["mismatch"], mismatches=bad)
    gate.update(status=PASS, reason="archive seal, ledger integrity and frozen-outcome reproduction verified")
    _write(out, "GATE.json", _json(gate))
    summary = {"classification": "RETROSPECTIVE_EXPLORATORY", "label": recon.LABEL, "gate": gate,
               "offsets_s": list(recon.OFFSETS), "entries_s": list(recon.ENTRIES), "exits_s": list(recon.EXITS),
               "path_s": list(recon.PATH), "events": len(recs),
               "iex_vs_consolidated": ("All quotes are IEX top of book from the sealed archive. Spreads, quote ages "
                                       "and unusable intervals describe IEX quoting, not consolidated (NBBO) "
                                       "liquidity; modeled executions assume fills at IEX bid/ask, which may be "
                                       "worse or better than the consolidated market."),
               "feature_separation": ("decision_time holds ledger features and quotes at p-300 and p (observable "
                                      "at decision); retrospective holds every later quote, return, excursion and "
                                      "outcome. No retrospective quantity is used to define an event."),
               "results": recon.summarize(recs)}
    summary["resources"] = {"records": fx.n_records, "seconds": round(time.monotonic() - t0, 1),
                            "peak_rss_mb": peak_rss_mb(), "note": "unbound observations of this run"}
    _write(out, "summary.json", _json(summary))
    _write(out, "SUMMARY.md", summary_md(summary))
    with gzip.open(os.path.join(out, "events.jsonl.gz"), "wt", encoding="ascii", newline="\n") as f:
        for r in recs:
            f.write(json.dumps(r, sort_keys=True, ensure_ascii=True) + "\n")
    if keep_paths:
        with gzip.open(os.path.join(out, "paths.jsonl.gz"), "wt", encoding="ascii", newline="\n") as f:
            for x in paths:
                f.write(json.dumps(x, sort_keys=True, ensure_ascii=True) + "\n")
    return gate, summary


def summary_md(s):
    L = ["# MARKET-007-I temporal reconstruction (RETROSPECTIVE_EXPLORATORY)", "",
         "Gate: **%s** - %s" % (s["gate"]["status"], s["gate"]["reason"]),
         "Frozen outcomes reproduced: %d checked, %d mismatches." % (s["gate"]["consistency"]["checked"],
                                                                     s["gate"]["consistency"]["mismatch"]), "",
         "**%s.** %s" % (s["label"], s["iex_vs_consolidated"]), "",
         "Grid is fixed (entries 30/60 s, exits 330/360 s); no cell is selected or ranked. Long side; "
         "log-bp components add exactly: log mid - entry half-spread - exit half-spread = log long touch.", ""]
    for pol, wins in s["results"].items():
        for win in ("matched_1030_1530", "full_session"):
            L += ["## Policy %s - %s - selected leg" % (pol, win), "",
                  "| Weighting | n | Cell | Usable | Mid bp | Long touch bp | Net 1c | Net 2c | Log mid | Entry half-spr | "
                  "Exit half-spr | Spread chg |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
            for wname in ("observer_weighted", "unique_instrument_time"):
                a = wins[win]["selected"][wname]
                for k, g in a["grid"].items():
                    L.append("| %s | %d | %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                        wname, a["n_events"], k, g["n_usable"], g["mean_mid_bp"], g["mean_long_touch_bp"],
                        g["mean_long_touch_net_1c_bp"], g["mean_long_touch_net_2c_bp"], g["mean_log_mid_bp"],
                        g["mean_log_entry_half_spread_bp"], g["mean_log_exit_half_spread_bp"],
                        g["mean_spread_change_bp"]))
            L.append("")
            for wname in ("observer_weighted", "unique_instrument_time"):
                a = wins[win]["selected"][wname]
                for dn in ("decomposition_mid", "decomposition_long_touch"):
                    d = a[dn]
                    st = d["sensitivity_total"] or {}
                    L.append("- %s %s: n=%d total %s = entry %s + exit %s (exit share %s); drop largest 1/2/3: %s; "
                             "LOO range [%s, %s]" % (wname, dn, d["n_complete"], d["mean_total_bp"],
                                                     d["mean_entry_effect_bp"], d["mean_exit_effect_bp"],
                                                     d["exit_share_of_total"], st.get("drop_largest_k"),
                                                     st.get("loo_min"), st.get("loo_max")))
            L.append("")
    L += ["Full detail (offset quote states, excursions, stale runs, spread contraction/expansion, by-observer, "
          "placebo leg, leave-one-symbol-out, largest events, concentration) is in summary.json.", ""]
    return "\n".join(L)


def main(argv=None):
    if sys.version_info < (3, 12):
        raise SystemExit("Python 3.12 or later is required")
    ap = argparse.ArgumentParser(description="MARKET-007-I temporal reconstruction (retrospective exploratory)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--archive", required=True)
    r.add_argument("--ledgers", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--expect-seal", required=True)
    r.add_argument("--expect-ledger-a", required=True)
    r.add_argument("--expect-ledger-b", default=None)
    r.add_argument("--expect-ledger-c", default=None)
    r.add_argument("--no-paths", action="store_true")
    a = ap.parse_args(argv)
    low = lambda x: x.lower() if x else None
    gate, s = run(a.archive, a.ledgers, a.out, low(a.expect_seal), low(a.expect_ledger_a), low(a.expect_ledger_b),
                  low(a.expect_ledger_c), keep_paths=not a.no_paths)
    print("gate     :", gate["status"], "-", gate["reason"])
    if gate["status"] != PASS:
        return 3
    print("ledgers  :", {k: v["check"] for k, v in gate["ledgers"].items()})
    print("outcomes :", gate["consistency"])
    print("summary  :", os.path.join(a.out, "SUMMARY.md"))
    print("resources:", s["resources"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

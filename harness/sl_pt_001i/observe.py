"""Strike I-7: bounded, persistent READ-ONLY market observation (no order authority).

A fixed 60-second grid of complete, independent scans (`preflight.run_scan`, unchanged), at T+0 ... T+duration.
Every scheduled slot is either run once or recorded as MISSED; a missed slot is never caught up with extra requests.
Each snapshot has its own information cutoff, population record and result, and is preserved as its own artifact.
The session record only BOOKKEEPS what the snapshots measured: per-instrument states, transitions between
consecutive scheduled slots, and how long ranked (qualifying) conditions were observed to persist.

Time limits (I6-G02):
  observation window      T .. T+duration_s; the last slot is scheduled at T+duration_s;
  acquisition allowance   each slot's requests stop at slot + allowance_s (< interval: no overlapping cycles);
  final allowance         the last slot's allowance is the ONLY time spent past the window; hard end =
                          T + duration_s + allowance_s. No request is sent after its slot's deadline.

Nothing here ranks, weights or trades. Thresholds are radar.LIMITS, unchanged. Consecutive snapshots of the same
instrument are NOT independent samples; persistence is observed at the grid's resolution only, and unobserved
intermediate states are never inferred.
"""
from . import radar as RD
from .preflight import NS, VALID, _iso, attribute, run_scan
from .transport import PoliteTransport

VERSION = "sl_pt_001i-observe-1"
ECON_REASONS = (("spread", "spread above"), ("liquidity", "top-of-book liquidity"), ("cost_burden", "cost burden"))
NOT_INDEPENDENT = ("consecutive observations of the same instrument are serially dependent; they are NOT independent "
                   "samples, and persistence is resolved only to the observation interval")


def instrument_state(m):
    """Observed state of one eligible instrument in one snapshot (measured fields only; nothing inferred)."""
    st, why = m["status"], m.get("reasons") or []
    valid = st in ("EXCLUDED", "RANKED")
    econ_fail = [k for k, frag in ECON_REASONS if any(frag in r for r in why)]
    x = m.get("metrics") or {}
    pick = lambda k, n=4: round(x[k], n) if isinstance(x.get(k), (int, float)) and x[k] == x[k] else None
    return {"data": "VALID" if valid else "INVALID",
            "economic": None if not valid else ("ELIGIBLE" if not econ_fail else "EXCLUDED"),
            "economic_failures": econ_fail,
            "setup": None if not valid else (list(m.get("setups") or []) or None),
            "ranked": st == "RANKED", "rank": m.get("rank"), "score": m.get("score"),
            "status": st, "reasons": why,
            "cost_burden": pick("cost_burden"), "spread_bps": pick("spread_bps", 2),
            "top_liquidity_usd": None if pick("top_liquidity_usd", 0) is None else int(pick("top_liquidity_usd", 0)), "quote_age_s": pick("quote_age_s", 2)}


def economic_constraints(sc):
    valid = [m for m in sc["population"] if m["status"] in ("EXCLUDED", "RANKED")]
    burdens = sorted(m["metrics"]["cost_burden"] for m in valid if (m.get("metrics") or {}).get("cost_burden") is not None)
    fails = {k: sum(1 for m in valid if any(f in r for r in m.get("reasons") or [])) for k, f in ECON_REASONS}
    btc = next((m for m in sc["population"] if m["symbol"] == "BTC/USD"), {})
    bm = btc.get("metrics") or {}
    low = min(valid, key=lambda m: m["metrics"]["cost_burden"], default=None) if burdens else None
    return {"valid": len(valid), "failing": fails,
            "cost_burden": {"min": round(burdens[0], 3), "median": round(burdens[len(burdens) // 2], 3),
                            "max": round(burdens[-1], 3), "lowest": low["symbol"]} if burdens else None,
            "btc": {"status": btc.get("status"), "spread_bps": bm.get("spread_bps") and round(bm["spread_bps"], 2),
                    "cost_bps": bm.get("cost_bps_roundtrip") and round(bm["cost_bps_roundtrip"], 2),
                    "cost_burden": bm.get("cost_burden") and round(bm["cost_burden"], 3),
                    "top_liquidity_usd": bm.get("top_liquidity_usd") and round(bm["top_liquidity_usd"])}}


def transitions(prev, cur):
    """Changes between two CONSECUTIVE scheduled slots, both completed. Returns [] when either is missing: a change
    across a gap is not attributed to any particular moment, and no intermediate state is inferred."""
    if prev is None or cur is None or prev.get("instruments") is None or cur.get("instruments") is None:
        return []
    out = []
    both_rankable = prev["rankable"] and cur["rankable"]
    for s in sorted(set(prev["instruments"]) | set(cur["instruments"])):
        a, b = prev["instruments"].get(s), cur["instruments"].get(s)
        if a is None or b is None:
            continue
        if a["data"] != b["data"]:
            out.append({"symbol": s, "kind": f"DATA_{a['data']}_TO_{b['data']}"})
        if a["economic"] and b["economic"] and a["economic"] != b["economic"]:
            out.append({"symbol": s, "kind": f"ECONOMIC_{a['economic']}_TO_{b['economic']}",
                        "failures_before": a["economic_failures"], "failures_after": b["economic_failures"]})
        if a["data"] == b["data"] == "VALID" and bool(a["setup"]) != bool(b["setup"]):
            out.append({"symbol": s, "kind": "SETUP_GAINED" if b["setup"] else "SETUP_LOST",
                        "setups": b["setup"] or a["setup"]})
        if both_rankable and a["ranked"] != b["ranked"]:
            out.append({"symbol": s, "kind": "QUALIFIED" if b["ranked"] else "QUALIFICATION_LOST",
                        "reasons_after": [] if b["ranked"] else b["reasons"]})
    return out


def persistence(snaps, interval_s):
    """Runs of consecutive scheduled slots in which an instrument was RANKED. A run ends at a non-ranked rankable
    slot, or is CENSORED by an unobserved / non-rankable slot or the window edge (its true length is unknown)."""
    runs, open_ = [], {}
    for k, sn in enumerate(snaps):
        obs = sn.get("instruments") is not None and sn.get("rankable")
        ranked = {s for s, st in (sn.get("instruments") or {}).items() if st["ranked"]} if obs else set()
        for s in list(open_):
            if not obs or s not in ranked:
                r = open_.pop(s)
                r["censored_end"] = not obs
                runs.append(r)
        for s in ranked:
            if s not in open_:
                prev = snaps[k - 1] if k else None
                open_[s] = {"symbol": s, "first_slot": k, "last_slot": k,
                            "censored_start": k == 0 or not (prev.get("instruments") is not None and prev.get("rankable"))}
            open_[s]["last_slot"] = k
    for r in open_.values():
        r["censored_end"] = True
        runs.append(r)
    for r in runs:
        k = r["last_slot"] - r["first_slot"] + 1
        r["observations"] = k
        r["persisted_at_least_s"] = (k - 1) * interval_s
        r["persisted_less_than_s"] = None if (r["censored_start"] or r["censored_end"]) else (k + 1) * interval_s
    return sorted(runs, key=lambda r: (r["first_slot"], r["symbol"]))


def render(sn, prev_changes, n_slots, duration_s, source, top=5):
    """Concise per-observation display. '-' marks information that was not measured."""
    el = sn["elapsed_s"]
    lines = ["=" * 72, f" SENTINEL MARKET OBSERVATION  |  READ_ONLY  |  {source}",
             f" Elapsed: {int(el // 60):02d}:{int(el % 60):02d} / {duration_s // 60:02d}:{duration_s % 60:02d}"
             f"   Observation: {sn['slot'] + 1} / {n_slots}   scheduled {_iso(int(sn['scheduled_ns']))}"]
    if sn["status"] == "MISSED":
        lines += [f" MISSED: {sn['why']}  (no catch-up requests)", " Order authority: NONE", "=" * 72]
        return "\n".join(lines)
    cov = sn.get("coverage") or {}
    btc = sn.get("btc_state") or "-"
    lines += [f" Result: {sn['result']}   origin: {sn['origin']}   started +{sn['delay_s']:.1f} s late",
              f" Eligible instruments: {cov.get('eligible', '-')}   Valid instruments: {cov.get('valid', '-')}"
              f"   BTC reference: {btc}",
              f" Qualifying opportunities: {sn['qualifying'] if sn['rankable'] else '- (not rankable)'}"]
    if prev_changes is None:
        lines.append(" Changes since preceding observation: - (no completed preceding slot)")
    else:
        c = lambda kind: sum(1 for t in prev_changes if t["kind"] == kind)
        lines += [(f" NEW QUALIFICATIONS: {c('QUALIFIED')}   PERSISTING QUALIFICATIONS: {sn['persisting']}"
                   f"   LOST QUALIFICATIONS: {c('QUALIFICATION_LOST')}") if sn.get("rank_comparable") else
                  " Qualification changes: - (not comparable: this or the preceding snapshot was not rankable)",
                  f" data INVALID->VALID {c('DATA_INVALID_TO_VALID')}  VALID->INVALID {c('DATA_VALID_TO_INVALID')}"
                  f"   economic ->ELIGIBLE {c('ECONOMIC_EXCLUDED_TO_ELIGIBLE')}  ->EXCLUDED {c('ECONOMIC_ELIGIBLE_TO_EXCLUDED')}"
                  f"   setup +{c('SETUP_GAINED')} -{c('SETUP_LOST')}"]
    ec = sn.get("economic_constraints") or {}
    cb = ec.get("cost_burden")
    if cb:
        lines.append(f" cost burden min {cb['min']} ({cb['lowest']})  median {cb['median']}   failing: "
                     + ", ".join(f"{k} {v}" for k, v in ec["failing"].items()))
    if sn.get("top"):
        lines.append(" # symbol      setup        score   burden  spread_bp  liq$")
        for r in sn["top"][:top]:
            lines.append(f" {r['rank']:<2} {r['symbol']:<11} {','.join(r['setup'] or []):<12} {r['score']:<7} "
                         f"{r['cost_burden'] if r['cost_burden'] is not None else '-':<7} "
                         f"{r['spread_bps'] if r['spread_bps'] is not None else '-':<10} "
                         f"{r['top_liquidity_usd'] if r['top_liquidity_usd'] is not None else '-'}")
    lines += [" Order authority: NONE   Next scheduled observation: 60-second grid" if sn["slot"] + 1 < n_slots
              else " Order authority: NONE   Final scheduled observation", "=" * 72]
    return "\n".join(lines)


def _snapshot(k, sched, start, rep, sc, interval_s, t0):
    origin, ev = attribute(rep)
    res = (rep.get("scan") or {}).get("result", rep.get("result"))
    pop = rep.get("population_record") or {}
    sn = {"slot": k, "status": "COMPLETED", "scheduled_ns": str(sched), "started_ns": str(start),
          "delay_s": round((start - sched) / NS, 3), "elapsed_s": round((sched - t0) / NS, 3),
          "result": res, "rankable": res in VALID, "origin": origin, "evidence": ev,
          "coverage": (rep.get("scan") or {}).get("coverage"), "btc_reference": rep.get("btc_reference"),
          "quote_age_distribution": rep.get("quote_age_distribution"), "response_classes": rep.get("response_classes"),
          "timing": rep.get("timing"), "population_record_id": pop.get("record_id"),
          "information_cutoff_ns": pop.get("information_cutoff_ns"), "instruments": None, "qualifying": 0, "top": []}
    if sc is not None:
        elig = set(sc.get("universe") or []) or {m["symbol"] for m in sc["population"] if m["status"] != "INELIGIBLE"}
        sn["instruments"] = {m["symbol"]: instrument_state(m) for m in sc["population"] if m["symbol"] in elig}
        ranked = sorted((dict(st, symbol=s) for s, st in sn["instruments"].items() if st["ranked"]), key=lambda r: r["rank"])
        sn["qualifying"] = len(ranked) if sn["rankable"] else 0
        sn["top"] = ranked if sn["rankable"] else []
        sn["economic_constraints"] = economic_constraints(sc)
        b = sn["instruments"].get("BTC/USD")
        sn["btc_state"] = "VALID" if b and b["data"] == "VALID" else ("UNAVAILABLE: " + "; ".join((b or {}).get("reasons") or ["?"]))
        if sn["top"]:
            from .economics import analyse
            sn["economics"] = analyse(rep, symbols=[r["symbol"] for r in sn["top"]])
    return sn


def run_observation(inner, clock, sleeper, duration_s=600, interval_s=60, allowance_s=45, late_s=15,
                    on_snapshot=None, say=print, source="UNLABELLED"):
    """Run the fixed grid. on_snapshot(slot_index, scan_report_or_None, scan_or_None, snapshot, display_text) is
    called after EVERY slot (completed or missed), so evidence is written as it is produced."""
    if not (0 < allowance_s < interval_s and late_s + allowance_s <= interval_s):
        raise ValueError("allowance and lateness must leave each slot inside its interval (no overlapping cycles)")
    n_slots = duration_s // interval_s + 1
    t0 = clock()
    hard_end = t0 + duration_s * NS + allowance_s * NS
    pt = PoliteTransport(inner, clock, sleeper, deadline_ns=None)
    snaps, changes, interrupted = [], [], None
    try:
        for k in range(n_slots):
            sched = t0 + k * interval_s * NS
            now = clock()
            if now < sched:
                sleeper((sched - now) / NS)                       # idle until the grid point: no requests
                now = clock()
            lag = (now - sched) / NS
            prev = snaps[-1] if snaps else None
            if lag > late_s:
                sn = {"slot": k, "status": "MISSED", "scheduled_ns": str(sched), "elapsed_s": round((sched - t0) / NS, 3),
                      "why": f"slot reached {lag:.1f} s late (> {late_s} s); skipped, not compressed into catch-up",
                      "instruments": None, "rankable": False, "qualifying": 0}
                snaps.append(sn); changes.append(None)
                txt = render(sn, None, n_slots, duration_s, source)
                say(txt)
                if on_snapshot:
                    on_snapshot(k, None, None, sn, txt)
                continue
            pt.deadline_ns = min(sched + allowance_s * NS, hard_end)    # checked before every request (I6-G02)
            ev0 = len(pt.events)
            try:
                rep, sc = run_scan(pt, now, clock=clock)
            except Exception as e:                                   # one bad snapshot never ends the session
                rep, sc = {"kind": "READ_ONLY_SCAN", "result": "SNAPSHOT_ERROR", "why": f"{type(e).__name__}: {e}",
                           "responses": []}, None
            sn = _snapshot(k, sched, now, rep, sc, interval_s, t0)
            sn["transport_events"] = pt.events[ev0:]
            ch = transitions(prev if prev and prev["slot"] == k - 1 and prev["status"] == "COMPLETED" else None, sn)
            have_prev = bool(prev and prev["slot"] == k - 1 and prev["status"] == "COMPLETED")
            sn["persisting"] = (sum(1 for s, st in sn["instruments"].items() if st["ranked"]
                                    and (prev["instruments"] or {}).get(s, {}).get("ranked"))
                                if have_prev and sn["rankable"] and prev["rankable"] and sn["instruments"] else 0)
            sn["transitions"] = ch if have_prev else None
            sn["rank_comparable"] = bool(have_prev and sn["rankable"] and prev["rankable"])
            snaps.append(sn); changes.append(ch if have_prev else None)
            txt = render(sn, ch if have_prev else None, n_slots, duration_s, source)
            say(txt)
            if on_snapshot:
                on_snapshot(k, rep, sc, sn, txt)
    except KeyboardInterrupt:
        interrupted = f"interrupted by the operator after {len(snaps)} of {n_slots} slots"
    return summarise(snaps, n_slots, duration_s, interval_s, allowance_s, late_s, t0, hard_end, pt.events,
                     interrupted, clock()), snaps


def summarise(snaps, n_slots, duration_s, interval_s, allowance_s, late_s, t0, hard_end, events, interrupted, t_end):
    done = [s for s in snaps if s["status"] == "COMPLETED"]
    cov = [s["coverage"]["fraction"] for s in done if s.get("coverage")]
    allch = [dict(t, slot=s["slot"]) for s in done for t in (s.get("transitions") or [])]
    origins = {}
    for s in done:
        origins[s["origin"]] = origins.get(s["origin"], 0) + 1
    quals = sorted({t["symbol"] for s in done if s["rankable"] for t in s["top"]})
    return {
        "kind": "OBSERVATION_SESSION", "version": VERSION, "order_authority": "NONE",
        "started_utc": _iso(t0), "ended_utc": _iso(t_end), "interrupted": interrupted,
        "limits": {"observation_window_s": duration_s, "interval_s": interval_s, "scheduled_slots": n_slots,
                   "acquisition_allowance_s": allowance_s, "late_tolerance_s": late_s,
                   "final_acquisition_allowance_s": allowance_s,
                   "hard_end_utc": _iso(hard_end), "thresholds": dict(RD.LIMITS)},
        "scheduled_observations": n_slots,
        "completed_observations": len(done),
        "missed_observations": [{"slot": s["slot"], "why": s["why"]} for s in snaps if s["status"] == "MISSED"],
        "not_reached": n_slots - len(snaps),
        "valid_snapshots": sum(1 for s in done if s["rankable"]),
        "invalid_snapshots": [{"slot": s["slot"], "result": s["result"], "origin": s["origin"]} for s in done if not s["rankable"]],
        "coverage_distribution": {"per_slot": {s["slot"]: s["coverage"]["fraction"] for s in done if s.get("coverage")},
                                  "min": min(cov) if cov else None, "median": sorted(cov)[len(cov) // 2] if cov else None,
                                  "max": max(cov) if cov else None},
        "qualifying_per_observation": {s["slot"]: (s["qualifying"] if s.get("rankable") else None) for s in snaps},
        "unique_qualifying_instruments": quals,
        "entries_into_qualifying": [t for t in allch if t["kind"] == "QUALIFIED"],
        "departures_from_qualifying": [t for t in allch if t["kind"] == "QUALIFICATION_LOST"],
        "other_transitions": [t for t in allch if t["kind"] not in ("QUALIFIED", "QUALIFICATION_LOST")],
        "observed_persistence": persistence(snaps, interval_s),
        "economic_constraints_per_slot": {s["slot"]: s.get("economic_constraints") for s in done},
        "acquisition_failures": {"origins": origins,
                                 "slots": [{"slot": s["slot"], "origin": s["origin"], "evidence": s["evidence"]}
                                           for s in done if s["origin"] not in ("NONE", "MARKET_CONDITIONS")],
                                 "transport_events": events},
        "population_record_ids": {s["slot"]: s.get("population_record_id") for s in done},
        "snapshots": snaps,
        "independence_note": NOT_INDEPENDENT,
        "note": "each snapshot is an independent scan with its own cutoff; nothing is merged across snapshots",
    }


__all__ = ["run_observation", "instrument_state", "transitions", "persistence", "render", "summarise"]

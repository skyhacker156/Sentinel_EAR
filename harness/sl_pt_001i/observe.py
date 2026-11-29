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


NOT_EVALUATED = "NOT_EVALUATED"


def instrument_state(m, evaluated=True):
    """Observed state of one eligible instrument in one snapshot (measured fields only; nothing inferred).
    In a snapshot that is not rankable the radar applies no economic gate and detects no setup, so those states are
    NOT_EVALUATED, never "eligible" or "no setup" (I8-G01/G02)."""
    st, why = m["status"], m.get("reasons") or []
    valid = st in ("EXCLUDED", "RANKED")
    econ_fail = [k for k, frag in ECON_REASONS if any(frag in r for r in why)]
    if valid and not evaluated:
        econ, setup, econ_fail = NOT_EVALUATED, NOT_EVALUATED, None
    else:
        econ = None if not valid else ("ELIGIBLE" if not econ_fail else "EXCLUDED")
        setup = None if not valid else list(m.get("setups") or [])
    x = m.get("metrics") or {}
    pick = lambda k, n=4: round(x[k], n) if isinstance(x.get(k), (int, float)) and x[k] == x[k] else None
    return {"data": "VALID" if valid else "INVALID",
            "economic": econ, "economic_failures": econ_fail,
            "setup": setup,
            "ranked": st == "RANKED", "rank": m.get("rank"), "score": m.get("score"),
            "status": st, "reasons": why,
            "cost_burden": pick("cost_burden"), "spread_bps": pick("spread_bps", 2),
            "vol_max_single_share": (x.get("vol_concentration") or {}).get("max_single_share"),   # descriptive only
            "top_liquidity_usd": None if pick("top_liquidity_usd", 0) is None else int(pick("top_liquidity_usd", 0)), "quote_age_s": pick("quote_age_s", 2)}


def economic_constraints(sc, evaluated=True):
    valid = [m for m in sc["population"] if m["status"] in ("EXCLUDED", "RANKED")]
    burdens = sorted(m["metrics"]["cost_burden"] for m in valid if (m.get("metrics") or {}).get("cost_burden") is not None)
    fails = ({k: sum(1 for m in valid if any(f in r for r in m.get("reasons") or [])) for k, f in ECON_REASONS}
             if evaluated else None)                     # I8-G01: not evaluated is not "zero failures"
    btc = next((m for m in sc["population"] if m["symbol"] == "BTC/USD"), {})
    bm = btc.get("metrics") or {}
    low = min(valid, key=lambda m: m["metrics"]["cost_burden"], default=None) if burdens else None
    return {"valid": len(valid), "gates_evaluated": evaluated, "failing": fails,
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
        evaluated = lambda x: x in ("ELIGIBLE", "EXCLUDED")              # I8-G02: only evaluated -> evaluated
        if evaluated(a["economic"]) and evaluated(b["economic"]) and a["economic"] != b["economic"]:
            out.append({"symbol": s, "kind": f"ECONOMIC_{a['economic']}_TO_{b['economic']}",
                        "failures_before": a["economic_failures"], "failures_after": b["economic_failures"]})
        if (isinstance(a["setup"], list) and isinstance(b["setup"], list) and bool(a["setup"]) != bool(b["setup"])):
            out.append({"symbol": s, "kind": "SETUP_GAINED" if b["setup"] else "SETUP_LOST",
                        "setups": b["setup"] or a["setup"]})
        if both_rankable and a["ranked"] != b["ranked"]:
            if a["ranked"] and b["data"] != "VALID":                     # I8-G07: not observed, not "lost"
                out.append({"symbol": s, "kind": "QUALIFICATION_UNOBSERVED", "reasons_after": b["reasons"]})
            elif b["ranked"] and a["data"] != "VALID":                # I9-G04: prior state unobserved, not emergence
                out.append({"symbol": s, "kind": "QUALIFIED_AFTER_UNOBSERVED", "reasons_after": []})
            else:
                out.append({"symbol": s, "kind": "QUALIFIED" if b["ranked"] else "QUALIFICATION_LOST",
                            "reasons_after": [] if b["ranked"] else b["reasons"]})
    return out


def persistence(snaps, interval_s):
    """Runs of consecutive scheduled slots in which an instrument was RANKED (I7-G05). Reported as a COUNT of
    consecutive qualifying observations plus the actual span between their information cutoffs; nothing is claimed
    about the market between observations, so continuous persistence is always UNVERIFIED. A run is CENSORED at a
    window edge, a missed / rejected / non-rankable slot (the state there was not observed)."""
    runs, open_ = [], {}
    for k, sn in enumerate(snaps):
        obs = sn.get("instruments") is not None and sn.get("rankable")
        broken = bool(sn.get("clock_discontinuity_s"))                    # time since the last slot is not known
        ranked = {s for s, st in (sn.get("instruments") or {}).items() if st["ranked"]} if obs else set()
        for s in list(open_):
            if not obs or broken or s not in ranked:
                seen = obs and not broken and (sn["instruments"].get(s) or {}).get("data") == "VALID"
                r = open_.pop(s)
                r["censored_end"] = not seen                              # I8-G07: unobserved -> censored
                runs.append(r)
        for s in ranked:
            if s not in open_:
                prev = snaps[k - 1] if k else None
                prev_seen = (prev is not None and prev.get("instruments") is not None and prev.get("rankable")
                             and not broken and (prev["instruments"].get(s) or {}).get("data") == "VALID")
                open_[s] = {"symbol": s, "first_slot": k, "last_slot": k, "first_cutoff_ns": sn["information_cutoff_ns"],
                            "censored_start": not prev_seen}
            open_[s]["last_slot"] = k
            open_[s]["last_cutoff_ns"] = sn["information_cutoff_ns"]
    for r in open_.values():
        r["censored_end"] = True
        runs.append(r)
    for r in runs:
        r["consecutive_qualifying_observations"] = r["last_slot"] - r["first_slot"] + 1
        r["cutoff_span_s"] = round((int(r["last_cutoff_ns"]) - int(r["first_cutoff_ns"])) / NS, 3)
        r["grid_interval_s"] = interval_s
        r["continuous_persistence"] = "UNVERIFIED"
    return sorted(runs, key=lambda r: (r["first_slot"], r["symbol"]))


def contributing(rep, events):
    """Every acquisition problem in a snapshot, independent of the single termination label (I7-G06)."""
    classes = rep.get("response_classes") or {}
    qa = rep.get("quote_age_distribution") or {}
    return {"non_ok_responses": {k: v for k, v in classes.items() if k != "OK"},
            "held_requests": {k: v for k, v in classes.items() if k.startswith("NOT_SENT")},
            "incomplete_pagination": [a["pagination"] for a in rep.get("acquisition") or [] if a.get("pagination") != "COMPLETE"],
            "future_quotes": qa.get("future"), "quotes_over_age_limit": qa.get("over_limit"), "missing_quotes": qa.get("missing"),
            "btc_reference_refresh": (rep.get("btc_reference") or {}).get("refresh_class"),
            "transport_events": events}


def render(sn, prev_changes, n_slots, duration_s, source, top=5):
    """Concise per-observation display. '-' marks information that was not measured."""
    el = sn["elapsed_s"]
    lines = ["=" * 72, f" SENTINEL MARKET OBSERVATION  |  READ_ONLY  |  {source}",
             f" Elapsed: {int(el // 60):02d}:{int(el % 60):02d} / {duration_s // 60:02d}:{duration_s % 60:02d}"
             f"   Observation: {sn['slot'] + 1} / {n_slots}   scheduled {_iso(int(sn['scheduled_ns']))}"]
    if sn["status"] == "MISSED":
        lines += [f" MISSED: {sn['why']}  (no catch-up requests)", " Order authority: NONE", "=" * 72]
        return "\n".join(lines)
    if sn["status"] == "REJECTED_TEMPORALLY_AMBIGUOUS":
        lines += [f" REJECTED (temporally ambiguous): {sn['why']}", " Order authority: NONE", "=" * 72]
        return "\n".join(lines)
    if sn["status"] == "REJECTED_OVERDUE":
        lines += [f" REJECTED (overdue): {sn['why']}; kept as evidence, not used", " Order authority: NONE", "=" * 72]
        return "\n".join(lines)
    cov = sn.get("coverage") or {}
    btc = sn.get("btc_state") or "-"
    lines += [f" Result: {sn['result']}   termination: {sn['termination_reason']}   started +{sn['delay_s']:.1f} s late"
              + (f"   CLOCK DISCONTINUITY {sn['clock_discontinuity_s']:+.1f} s" if sn.get("clock_discontinuity_s") else ""),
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
                  + (f"   economic ->ELIGIBLE {c('ECONOMIC_EXCLUDED_TO_ELIGIBLE')}  ->EXCLUDED {c('ECONOMIC_ELIGIBLE_TO_EXCLUDED')}"
                     f"   setup +{c('SETUP_GAINED')} -{c('SETUP_LOST')}" if sn.get("rank_comparable") else
                     "   economic/setup changes: - (not comparable)")
                  + (f"   unobserved {c('QUALIFICATION_UNOBSERVED')}" if c("QUALIFICATION_UNOBSERVED") else "")]
    ec = sn.get("economic_constraints") or {}
    cb = ec.get("cost_burden")
    if cb:
        lines.append(f" cost burden min {cb['min']} ({cb['lowest']})  median {cb['median']}   failing: "
                     + (", ".join(f"{k} {v}" for k, v in ec["failing"].items()) if ec.get("failing") is not None
                        else "- (gates not evaluated: snapshot not rankable)"))
    if sn.get("top"):
        lines.append(" # symbol      setup        score   burden  spread_bp  liq$")
        for r in sn["top"][:top]:
            lines.append(f" {r['rank']:<2} {r['symbol']:<11} {','.join(r['setup'] if isinstance(r['setup'], list) else []):<12} {r['score']:<7} "
                         f"{r['cost_burden'] if r['cost_burden'] is not None else '-':<7} "
                         f"{r['spread_bps'] if r['spread_bps'] is not None else '-':<10} "
                         f"{r['top_liquidity_usd'] if r['top_liquidity_usd'] is not None else '-'}")
    lines += [" Order authority: NONE   Next scheduled observation: 60-second grid" if sn["slot"] + 1 < n_slots
              else " Order authority: NONE   Final scheduled observation", "=" * 72]
    return "\n".join(lines)


def _snapshot(k, sched, start, rep, sc, interval_s, t0, admissible_until, events):
    origin, ev = attribute(rep)
    res = (rep.get("scan") or {}).get("result", rep.get("result"))
    pop = rep.get("population_record") or {}
    cut = pop.get("information_cutoff_ns") or (rep.get("timing") or {}).get("information_cutoff_ns")
    overdue = cut is not None and int(cut) > admissible_until           # I7-G03: observation ended past its window
    sn = {"slot": k, "status": "COMPLETED", "scheduled_ns": str(sched), "started_ns": str(start),
          "delay_s": round((start - sched) / NS, 3), "elapsed_s": round((sched - t0) / NS, 3),
          "admissible_until_ns": str(admissible_until), "result": res,
          "rankable": res in VALID and not overdue,
          "termination_reason": "OVERDUE_REJECTED" if overdue else origin, "origin": origin, "evidence": ev,
          "contributing_failures": contributing(rep, events),
          "coverage": (rep.get("scan") or {}).get("coverage"), "btc_reference": rep.get("btc_reference"),
          "quote_age_distribution": rep.get("quote_age_distribution"), "response_classes": rep.get("response_classes"),
          "timing": rep.get("timing"), "population_record_id": pop.get("record_id"),
          "information_cutoff_ns": cut, "instruments": None, "qualifying": 0, "top": []}
    if overdue:
        sn["status"] = "REJECTED_OVERDUE"
        sn["why"] = f"information cutoff {(int(cut) - admissible_until) / NS:.1f} s after the admissible window"
        return sn                                                      # kept as evidence; not used for any state
    if sc is not None:
        elig = set(sc.get("universe") or []) or {m["symbol"] for m in sc["population"] if m["status"] != "INELIGIBLE"}
        sn["instruments"] = {m["symbol"]: instrument_state(m, evaluated=sn["rankable"]) for m in sc["population"]
                             if m["symbol"] in elig}
        ranked = sorted((dict(st, symbol=s) for s, st in sn["instruments"].items() if st["ranked"]), key=lambda r: r["rank"])
        sn["qualifying"] = len(ranked) if sn["rankable"] else 0
        sn["top"] = ranked if sn["rankable"] else []
        sn["economic_constraints"] = economic_constraints(sc, evaluated=sn["rankable"])
        b = sn["instruments"].get("BTC/USD")
        sn["btc_state"] = "VALID" if b and b["data"] == "VALID" else ("UNAVAILABLE: " + "; ".join((b or {}).get("reasons") or ["?"]))
        if sn["top"]:
            from .economics import analyse
            sn["economics"] = analyse(rep, symbols=[r["symbol"] for r in sn["top"]])
    return sn


def run_observation(inner, clock, sleeper, duration_s=600, interval_s=60, allowance_s=45, late_s=15,
                    on_snapshot=None, say=print, source="UNLABELLED", mono=None, discontinuity_s=2.0):
    """Run the fixed grid. on_snapshot(slot_index, scan_report_or_None, scan_or_None, snapshot, display_text) is
    called after EVERY slot (completed, missed or rejected), so evidence is written as it is produced.

    Three time limits (I7-G03):
      request-start deadline  slot + allowance_s: no request starts after it (PoliteTransport);
      admissible cutoff       the same instant: a snapshot whose information cutoff falls later is REJECTED_OVERDUE;
      absolute limit          duration + allowance + interval of MONOTONIC time: no new slot starts after it,
                              whatever the wall clock says (a socket already blocked is bounded only by its timeout).
    Scheduling (I7-G04): every deadline is anchored to the SCHEDULED slot, never to a late actual start. Wall time
    gives the schedule and cutoffs (what quotes are compared with); monotonic time detects a sleep or clock
    adjustment (a wall/monotonic divergence beyond discontinuity_s is recorded on the slot). Late slots are MISSED,
    never caught up; idle waits are at most one interval at a time, re-checked against both clocks."""
    if not (0 < allowance_s < interval_s and late_s + allowance_s <= interval_s):
        raise ValueError("allowance and lateness must leave each slot inside its interval (no overlapping cycles)")
    mono = mono or clock
    n_slots = duration_s // interval_s + 1
    t0, m0 = clock(), mono()
    hard_end = t0 + duration_s * NS + allowance_s * NS
    mono_limit = m0 + (duration_s + allowance_s + interval_s) * NS
    pt = PoliteTransport(inner, clock, sleeper, deadline_ns=None, mono=mono)
    snaps, interrupted, stopped = [], None, None
    last_skew = 0.0

    def skew():
        return ((clock() - t0) - (mono() - m0)) / NS

    def emit(k, rep, sc, sn, prev):
        ch = transitions(prev, sn) if prev is not None else None
        if sn["status"] == "COMPLETED":
            sn["transitions"] = ch
            sn["rank_comparable"] = bool(prev is not None and sn["rankable"] and prev["rankable"])
            sn["persisting"] = (sum(1 for s, st in sn["instruments"].items() if st["ranked"]
                                    and (prev["instruments"] or {}).get(s, {}).get("ranked"))
                                if sn["rank_comparable"] and sn["instruments"] else 0)
        snaps.append(sn)
        txt = render(sn, ch, n_slots, duration_s, source)
        say(txt)
        if on_snapshot:
            on_snapshot(k, rep, sc, sn, txt)

    try:
        for k in range(n_slots):
            sched = t0 + k * interval_s * NS
            while clock() < sched:                                    # idle: no requests
                if mono() > mono_limit:
                    break
                sleeper(min((sched - clock()) / NS, interval_s))
            if mono() > mono_limit:
                stopped = "ABSOLUTE_LIMIT_REACHED (monotonic); no further slots started"
                break
            now = clock()
            sk = skew()
            disc = round(sk - last_skew, 3) if abs(sk - last_skew) > discontinuity_s else None
            last_skew = sk
            lag = (now - sched) / NS
            prev = snaps[-1] if snaps and snaps[-1]["slot"] == k - 1 and snaps[-1]["status"] == "COMPLETED" else None
            if lag > late_s:
                emit(k, None, None, {"slot": k, "status": "MISSED", "scheduled_ns": str(sched),
                                     "elapsed_s": round((sched - t0) / NS, 3), "clock_discontinuity_s": disc,
                                     "why": f"slot reached {lag:.1f} s late (> {late_s} s); skipped, not compressed into catch-up",
                                     "instruments": None, "rankable": False, "qualifying": 0}, None)
                continue
            admissible = min(sched + allowance_s * NS, hard_end)           # anchored to the SCHEDULED slot
            pt.deadline_ns = admissible
            ev0 = len(pt.events)
            try:
                rep, sc = run_scan(pt, now, clock=clock)
            except Exception as e:                                   # one bad snapshot never ends the session
                rep, sc = {"kind": "READ_ONLY_SCAN", "result": "SNAPSHOT_ERROR", "why": f"{type(e).__name__}: {e}",
                           "responses": []}, None
            sn = _snapshot(k, sched, now, rep, sc, interval_s, t0, admissible, pt.events[ev0:])
            sn["clock_discontinuity_s"] = disc
            sk_after = skew()                                       # I9-G02: re-check AFTER acquisition
            if abs(sk_after - sk) > discontinuity_s and sn["status"] == "COMPLETED":
                sn.update(status="REJECTED_TEMPORALLY_AMBIGUOUS", rankable=False, instruments=None, qualifying=0, top=[],
                          in_flight_discontinuity_s=round(sk_after - sk, 3),
                          why=f"wall/monotonic divergence of {sk_after - sk:+.1f} s during acquisition; "
                              "the cutoff and quote ages are temporally ambiguous; kept as evidence, not compared")
            last_skew = sk_after
            emit(k, rep, sc, sn, prev if sn["status"] == "COMPLETED" and not disc else None)   # no change across a gap
    except KeyboardInterrupt:
        interrupted = f"interrupted by the operator after {len(snaps)} of {n_slots} slots"
    t_end = clock()
    summ = summarise(snaps, n_slots, duration_s, interval_s, allowance_s, late_s, t0, hard_end, pt.events,
                     interrupted, t_end)
    summ["stopped"] = stopped
    summ["hard_end_exceeded_s"] = round((t_end - hard_end) / NS, 3) if t_end > hard_end else 0.0
    cd = pt.cooldown_until_ns
    summ["cooldown_at_end"] = {"until_ns": str(cd), "why": pt.cooldown_why} if cd and cd > clock() else None
    return summ, snaps


def summarise(snaps, n_slots, duration_s, interval_s, allowance_s, late_s, t0, hard_end, events, interrupted, t_end):
    done = [s for s in snaps if s["status"] == "COMPLETED"]
    cov = [s["coverage"]["fraction"] for s in done if s.get("coverage")]
    allch = [dict(t, slot=s["slot"]) for s in done for t in (s.get("transitions") or [])]
    reasons = {}
    for s in snaps:
        key = s.get("termination_reason") or s["status"]
        reasons[key] = reasons.get(key, 0) + 1
    quals = sorted({t["symbol"] for s in done if s["rankable"] for t in s["top"]})
    return {
        "kind": "OBSERVATION_SESSION", "version": VERSION, "order_authority": "NONE",
        "started_utc": _iso(t0), "ended_utc": _iso(t_end), "interrupted": interrupted,
        "limits": {"observation_window_s": duration_s, "interval_s": interval_s, "scheduled_slots": n_slots,
                   "acquisition_allowance_s": allowance_s, "late_tolerance_s": late_s,
                   "final_acquisition_allowance_s": allowance_s,
                   "hard_end_utc": _iso(hard_end), "thresholds": dict(RD.LIMITS),
                   "deadline_semantics": "request-start deadline and admissible cutoff = scheduled slot + allowance; "
                                         "absolute limit on monotonic time; socket timeouts bound each operation only"},
        "scheduled_observations": n_slots,
        "completed_observations": len(done),
        "missed_observations": [{"slot": s["slot"], "why": s["why"]} for s in snaps if s["status"] == "MISSED"],
        "rejected_overdue_observations": [{"slot": s["slot"], "why": s["why"]} for s in snaps if s["status"] == "REJECTED_OVERDUE"],
        "rejected_temporally_ambiguous_observations": [{"slot": s["slot"], "why": s["why"]} for s in snaps
                                                       if s["status"] == "REJECTED_TEMPORALLY_AMBIGUOUS"],
        "clock_discontinuities": [{"slot": s["slot"], "seconds": s["clock_discontinuity_s"]} for s in snaps
                                  if s.get("clock_discontinuity_s")],
        "not_reached": n_slots - len(snaps),
        "valid_snapshots": sum(1 for s in done if s["rankable"]),
        "invalid_snapshots": [{"slot": s["slot"], "result": s["result"], "termination_reason": s["termination_reason"]}
                              for s in done if not s["rankable"]],
        "coverage_distribution": {"per_slot": {s["slot"]: s["coverage"]["fraction"] for s in done if s.get("coverage")},
                                  "min": min(cov) if cov else None, "median": sorted(cov)[len(cov) // 2] if cov else None,
                                  "max": max(cov) if cov else None},
        "qualifying_per_observation": {s["slot"]: (s["qualifying"] if s.get("rankable") else None) for s in snaps},
        "unique_qualifying_instruments": quals,
        "entries_into_qualifying": [t for t in allch if t["kind"] == "QUALIFIED"],
        "departures_from_qualifying": [t for t in allch if t["kind"] == "QUALIFICATION_LOST"],
        "qualified_after_unobserved": [t for t in allch if t["kind"] == "QUALIFIED_AFTER_UNOBSERVED"],
        "other_transitions": [t for t in allch if t["kind"] not in ("QUALIFIED", "QUALIFICATION_LOST",
                                                                     "QUALIFIED_AFTER_UNOBSERVED")],
        "observed_persistence": persistence(snaps, interval_s),
        "economic_constraints_per_slot": {s["slot"]: s.get("economic_constraints") for s in done},
        "acquisition": {"termination_reasons": reasons,
                        "slots": [{"slot": s["slot"], "termination_reason": s.get("termination_reason") or s["status"],
                                   "contributing_failures": s.get("contributing_failures")} for s in snaps],
                        "transport_events": events},
        "population_record_ids": {s["slot"]: s.get("population_record_id") for s in done},
        "snapshots": snaps,
        "independence_note": NOT_INDEPENDENT,
        "note": "each snapshot is an independent scan with its own cutoff; nothing is merged across snapshots",
    }


__all__ = ["run_observation", "instrument_state", "transitions", "persistence", "render", "summarise", "contributing"]

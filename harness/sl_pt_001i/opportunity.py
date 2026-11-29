"""Structured opportunity records (longitudinal accretion) and a no-future-access replay feed.

DATA CLASSES are kept strictly separate: SYNTHETIC_TEST, HISTORICAL_REPLAY, PROSPECTIVE_REALTIME, BROKER_EXECUTION.
Evaluation horizons are PROPOSED (5, 15, 30 min) and must be frozen by the Founder before prospective outcome
evaluation. Records of one scan share an observation_group: they are correlated, not independent experiments.
"""
import hashlib, json

NS = 1_000_000_000
DATA_CLASSES = ("SYNTHETIC_TEST", "HISTORICAL_REPLAY", "PROSPECTIVE_REALTIME", "BROKER_EXECUTION")
HORIZONS_MIN = (5, 15, 30)
HORIZON_STATUS = "PROPOSED - NOT FROZEN"
REFERENCE_SOURCE = "RAW_CLOSE"          # I7-G07; records without it carry a 6-decimal-place display-rounded reference
LEGACY_MAX_REF_ERROR = 1e-4             # 1 bp: a legacy reference whose rounding error may exceed this is not used


def legacy_reference_error(ref):
    """Worst-case relative error of a legacy reference rounded to 6 decimal places (half a unit in the last place).
    Callers reject non-positive references first; for them this returns infinity, never None."""
    return 5e-7 / ref if ref and ref > 0 else float("inf")


def _canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), default=str).encode()


def opportunity_record(scan_result, candidate, data_class, info_cutoff_ns, founder_decision="NONE",
                       sitf=None, execution=None, model=None, limitations=()):
    if data_class not in DATA_CLASSES:
        raise ValueError(data_class)
    core = {
        "observed_ns": scan_result["now_ns"], "information_cutoff_ns": str(info_cutoff_ns), "data_class": data_class,
        "eligible_universe": scan_result["universe"], "instrument": candidate["symbol"],
        "indicators": candidate["metrics"], "setups": candidate["setups"], "rank_score": candidate["score"],
        "rank_components": candidate["components"], "ranking_method": scan_result["version"],
        "rank_position": [c["symbol"] for c in scan_result["shortlist"]].index(candidate["symbol"]) + 1,
    }
    rid = hashlib.sha256(_canon(core)).hexdigest()
    group = hashlib.sha256(_canon({"t": scan_result["now_ns"], "u": scan_result["universe"]})).hexdigest()[:16]
    return dict(core, opportunity_id=rid, observation_group=group,
                independence_note="same-scan and overlapping-window records are correlated; not independent trials",
                sitf_assessment=sitf or {"status": "NOT_AVAILABLE"},
                model={"identity": None, "corpus_version": None} if model is None else model,
                competing_interpretations=[], uncertainty="not assessed (fast path is deterministic)",
                founder_decision=founder_decision,
                execution_outcome=execution or {"status": "NOT_EXECUTED"},
                evaluation_horizons_min=list(HORIZONS_MIN), horizon_status=HORIZON_STATUS,
                outcomes={str(h): {"status": "PENDING", "hypothetical_return": None} for h in HORIZONS_MIN},
                estimated_costs={"roundtrip_bps": candidate["metrics"]["cost_bps_roundtrip"],
                                 "basis": "spread + 2 x tier-1 taker (25 bps); live-equivalent estimate"},
                result_kind="HYPOTHETICAL" if not execution else "PAPER_EXECUTED",
                evidence_limitations=list(limitations), verification_status="UNVERIFIED")


class FutureAccess(LookupError):
    pass


class ReplayFeed:
    """Historical replay: at cursor time T only bars COMPLETED by T (t + 60 s <= T) are visible."""

    def __init__(self, bars_by_symbol, quotes_by_symbol_time=None):
        self._bars = bars_by_symbol
        self._quotes = quotes_by_symbol_time or {}
        self.cursor_ns = None

    def advance(self, t_ns):
        if self.cursor_ns is not None and t_ns < self.cursor_ns:
            raise ValueError("replay cursor cannot move backwards")
        self.cursor_ns = t_ns

    def bars(self, symbol):
        T = self.cursor_ns
        return [b for b in self._bars.get(symbol, []) if b[0] + 60 * NS <= T]

    def bars_until(self, symbol, t_ns):
        if t_ns > self.cursor_ns:
            raise FutureAccess("requested bars beyond replay cursor")
        return [b for b in self.bars(symbol) if b[0] + 60 * NS <= t_ns]

    def quote(self, symbol):
        qs = [q for q in self._quotes.get(symbol, []) if q["t_ns"] <= self.cursor_ns]
        return qs[-1] if qs else None


def population_record(scan_result, data_class, info_cutoff_ns, limitations=()):
    """I1-G10 / dispatch I-2 §6: the COMPLETE scan population (ranked, excluded, no-valid-data, ineligible) as one
    record. Thresholds are exploratory; this record must not be used both to tune them and to claim effectiveness."""
    if data_class not in DATA_CLASSES:
        raise ValueError(data_class)
    members = []
    for m in scan_result["population"]:
        ref = m.get("reference_close")              # I7-G07: the unrounded close; display-rounded metrics are never used
        members.append({"symbol": m["symbol"], "status": m["status"], "rank": m.get("rank"), "reasons": m["reasons"],
                        "score": m.get("score"), "setups": m.get("setups", []), "reference_close": ref,
                        "roundtrip_cost_bps": (m.get("metrics") or {}).get("cost_bps_roundtrip"),
                        "outcomes": {str(h): {"status": "PENDING" if ref else "NOT_APPLICABLE"} for h in HORIZONS_MIN}})
    core = {"observed_ns": scan_result["now_ns"], "information_cutoff_ns": str(info_cutoff_ns), "data_class": data_class,
            "ranking_method": scan_result["version"], "result": scan_result["result"], "coverage": scan_result["coverage"],
            "reference_source": REFERENCE_SOURCE, "members": members}
    return dict(core, record_id=hashlib.sha256(_canon(core)).hexdigest(), horizons_min=list(HORIZONS_MIN),
                horizon_status=HORIZON_STATUS, threshold_status="EXPLORATORY",
                independence_note="members share one observation instant and market; correlated, not independent",
                evidence_limitations=list(limitations), verification_status="UNVERIFIED")


def observe_outcomes(pop_record, feed, observed_ns):
    """Append forward observations for EVERY member with a reference price (rejected ones included), using only bars
    completed by the feed cursor. Results are HYPOTHETICAL gross and cost-adjusted returns; never executed P&L.
    Returns a NEW record (the original is not edited) linked by parent_record_id."""
    out = json.loads(json.dumps(pop_record))
    record_source = REFERENCE_SOURCE if pop_record.get("reference_source") == REFERENCE_SOURCE else "LEGACY_6DP"
    for m in out["members"]:
        if m["reference_close"] is None:
            continue
        prov = m.get("reference_provenance") or record_source       # I8-G08: validate the reference ACTUALLY used
        m["reference_provenance"] = prov
        if not m["reference_close"] > 0:
            m["outcomes"] = {str(h): {"status": "REFERENCE_INVALID", "reference_provenance": prov,
                                      "why": "non-positive reference price"} for h in HORIZONS_MIN}
            continue
        if prov == "LEGACY_6DP" and legacy_reference_error(m["reference_close"]) > LEGACY_MAX_REF_ERROR:
            m["outcomes"] = {str(h): {"status": "REFERENCE_PRECISION_INSUFFICIENT", "reference_provenance": prov,
                                      "max_relative_error": round(legacy_reference_error(m["reference_close"]), 6),
                                      "why": "legacy record: reference rounded to 6 decimal places"} for h in HORIZONS_MIN}
            continue
        bars = feed.bars(m["symbol"])
        for h in HORIZONS_MIN:
            t_h = observed_ns + h * 60 * NS
            done = [b for b in bars if b[0] + 60 * NS <= t_h]
            if feed.cursor_ns < t_h or not done or t_h - (done[-1][0] + 60 * NS) >= 60 * NS:   # matured, no stale gap
                m["outcomes"][str(h)] = {"status": "PENDING"}; continue
            gross = done[-1][4] / m["reference_close"] - 1.0
            cost = (m["roundtrip_cost_bps"] or 0.0) / 1e4
            m["outcomes"][str(h)] = {"status": "OBSERVED", "gross_return": round(gross, 6),
                                     "net_of_estimated_cost": round(gross - cost, 6), "kind": "HYPOTHETICAL",
                                     "reference_provenance": prov}
    out["parent_record_id"] = pop_record["record_id"]
    out["observation_cursor_ns"] = str(feed.cursor_ns)
    out.pop("record_id")
    out["record_id"] = hashlib.sha256(_canon(out)).hexdigest()
    return out

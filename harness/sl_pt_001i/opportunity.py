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

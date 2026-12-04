"""Bounded GET-only BTC/USD completed-bar observation using the pinned P2 harness."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import statistics
import sys
import time

NS = 1_000_000_000
MINUTE = 60 * NS
OFFSETS = (3, 5, 8, 12, 20)


def utc(ns):
    seconds, fraction = divmod(ns, NS)
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + f".{fraction:09d}Z"


class TimedGet:
    def __init__(self, transport):
        self.transport = transport
        self.last = {}

    def get(self, url):
        start = time.time_ns()
        timer = time.monotonic_ns()
        self.last = {"request_utc": utc(start), "request_wall_ns": start}
        try:
            result = self.transport.get(url)
            self.last.update(status=result.status, transport_class=result.cls,
                             retry_after=result.headers.get("retry-after"),
                             rate_remaining=result.headers.get("x-ratelimit-remaining"))
            return result
        finally:
            end = time.time_ns()
            self.last.update(response_utc=utc(end), response_wall_ns=end,
                             request_latency_ms=(time.monotonic_ns() - timer) / 1_000_000)


def summarize(rows):
    observed = [r["first_observed_s"] for r in rows if r.get("first_observed_s") is not None]
    return {"boundaries_recorded": len(rows), "observed": len(observed),
            "unobserved": len(rows) - len(observed),
            "observed_by_5s": sum(x <= 5 for x in observed),
            "first_seen_on_3s_or_5s_probe": sum(r.get("first_observed_slot_s", 60) <= 5 for r in rows),
            "median_s": statistics.median(observed) if observed else None,
            "maximum_s": max(observed) if observed else None,
            "range_s": [min(observed), max(observed)] if observed else None,
            "sample_sd_s": statistics.stdev(observed) if len(observed) > 1 else None}


def probe(boundary, market, transport, emit):
    result = {"type": "boundary", "boundary_utc": utc(boundary),
              "target_bar_utc": utc(boundary - MINUTE), "first_observed_s": None,
              "last_missing_response_s": None}
    for offset in OFFSETS:
        due = boundary + offset * NS
        now = time.time_ns()
        if now > due:
            emit({"type": "probe", "boundary_utc": utc(boundary),
                  "scheduled_offset_s": offset, "outcome": "slot_missed"})
            continue
        time.sleep((due - now) / NS)
        now = time.time_ns()
        if not due <= now < min(due + NS, boundary + MINUTE):
            emit({"type": "probe", "boundary_utc": utc(boundary),
                  "scheduled_offset_s": offset, "outcome": "clock_or_wake_outside_slot"})
            continue
        transport.last = {}
        seen = None
        try:
            seen = market.bar_t()
            outcome = "target_missing"
            if seen == boundary - MINUTE:
                outcome = "target_present"
            elif seen > boundary - MINUTE:
                outcome = "later_bar"
        except (ValueError, OSError) as exc:
            outcome = type(exc).__name__
        timing = transport.last
        status = timing.get("status")
        elapsed = (timing["response_wall_ns"] - boundary) / NS if timing else None
        emit({"type": "probe", "boundary_utc": utc(boundary), "scheduled_offset_s": offset,
              "outcome": outcome, "latest_completed_utc": utc(seen) if seen is not None else None,
              "response_offset_s": elapsed, **timing})
        remaining = timing.get("rate_remaining") or ""
        if status in (401, 403, 429) or timing.get("retry_after") or (
                remaining.isdecimal() and int(remaining) <= 3):
            result["stopped"] = f"HTTP {status}; access or rate-limit stop"
            return result
        if outcome == "target_present":
            result["first_observed_s"] = elapsed
            result["first_observed_slot_s"] = offset
            break
        if outcome == "target_missing":
            result["last_missing_response_s"] = elapsed
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--harness", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--released", action="store_true", help="confirm separate written founder measurement release")
    args = p.parse_args()
    if not args.released:
        p.error("written founder measurement release required")
    sys.path.insert(0, str(args.harness.resolve()))
    from sl_pt_001i.live_market import LiveMarket
    from sl_pt_001i.transport import ReadOnlyTransport

    transport = TimedGet(ReadOnlyTransport(credentials=None, timeout=4))
    market = LiveMarket(transport)
    boundary = (time.time_ns() // MINUTE + 1) * MINUTE
    rows = []
    with args.out.open("x", encoding="utf-8") as log:
        def emit(row):
            log.write(json.dumps(row, sort_keys=True) + "\n")
            log.flush()

        emit({"type": "plan", "first_boundary_utc": utc(boundary), "planned_boundaries": 12,
              "offsets_s": OFFSETS, "instrument": "BTC/USD"})
        for index in range(12):
            row = probe(boundary + index * MINUTE, market, transport, emit)
            rows.append(row)
            emit(row)
            if row.get("stopped"):
                break
        summary = {"type": "summary", "planned_boundaries": 12, **summarize(rows)}
        if rows[-1].get("stopped"):
            summary["stopped"] = rows[-1]["stopped"]
        emit(summary)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()

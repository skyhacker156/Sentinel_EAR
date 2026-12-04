"""Attended trading terminal (minimal text console). Offline: stub broker and fixtures (Strike I-2).

Fast path only: render() is pure and deterministic; no model call exists anywhere in it. SITF is shown as an
observer status line and never gates order updates or reconciliation. Execution universe is BTC/USD only; the radar
shortlist is displayed as observation without execution authority.
"""
from fractions import Fraction
import collections, datetime as dt, textwrap

from .lifecycle import HeadroomPolicy, NS, S, propose_entry
from .operational import run_mode_a

W = 96


def _ts(ns):
    return dt.datetime.fromtimestamp(ns // NS, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")


def _line(t=""):
    return t                                   # wrapped (never truncated) in _finish


def _finish(lines):
    out = []
    for t in lines:
        out += textwrap.wrap(t, W, subsequent_indent=" " * 11, drop_whitespace=False) or [""] if len(t) > W else [t]
    return "\n".join(out)


def order_cost_estimate(p, quote, taker_bps=25):
    """Estimated cost of one order: taker fee on notional plus half-spread, in USD (estimate, not booked)."""
    notional = p.q * p.L
    fee = notional * Fraction(taker_bps, 10000)
    half_spread = p.q * (quote.ask - quote.bid) / 2
    return notional, fee, half_spread


def _scan_lines(scan):
    out = []
    cov = scan["coverage"]
    out.append(_line(f"[UNIVERSE] eligible {cov['eligible']}  valid {cov['valid']} ({cov['fraction']:.0%})  "
                     f"future obs rejected {cov['rejected_future_observations']}  result: {scan['result']}"))
    if scan["result"] == "INSUFFICIENT_COVERAGE":
        out.append(_line(f"           coverage problem: {scan.get('reason')}  (not the same as 'no opportunity')"))
    out.append(_line("[OPPORTUNITIES]  top 5 shown; full population retained"))
    out.append(_line(" # symbol     setup          score  r15%  RSbtc%  relvol  rv30bp  liq$k  costbp  burden"))
    for i, c in enumerate(scan["shortlist"], 1):
        m = c["metrics"]
        out.append(_line(f" {i} {c['symbol']:<10} {'+'.join(c['setups'])[:13]:<13} {c['score']:>6.2f} {m['r15'] * 100:>5.2f}"
                         f"  {m['rs_btc'] * 100:>6.2f}  {m['relvol']:>6.2f}  {m['rv30_bps']:>6.1f}  {m['top_liquidity_usd'] / 1000:>5.0f}"
                         f"  {m['cost_bps_roundtrip']:>6.1f}  {m['cost_burden']:>6.2f}"))
    if not scan["shortlist"]:
        out.append(_line("  (none)"))
    reasons = collections.Counter()
    for m in scan["population"]:
        if m["status"] != "RANKED":
            reasons[(m["status"], m["reasons"][0].split(" above")[0].split(":")[0] if m["reasons"] else "")] += 1
    out.append(_line(f"[POPULATION] {len(scan['population'])} listed: " +
                     ", ".join(f"{st} {n}" for st, n in sorted(collections.Counter(m['status'] for m in scan['population']).items()))))
    for (st, why), n in sorted(reasons.items()):
        out.append(_line(f"    {st:<14} {n:>3}  {why}"))
    top = scan["shortlist"][0]["symbol"] if scan["shortlist"] else "none"
    out.append(_line(f"[SELECTED] execution instrument: BTC/USD  |  radar top observation: {top} (no execution authority)"))
    return out


def render_snapshot(scan, now_ns, source, mode="READ_ONLY_SCAN"):
    """Strike I-3: one complete render from an acquired snapshot, with NO engine and NO order authority."""
    out = ["=" * W, _line(f" SENTINEL INTRADAY TERMINAL  |  {mode}  |  {source}"),
           _line(f" {_ts(now_ns)}  |  order authority: NONE (read-only; no order client)"), "=" * W]
    out += _scan_lines(scan)
    out.append(_line("[POSITION] not evaluated by the scanner (see pre-flight report)"))
    out.append(_line("[SITF] observer not connected (no authority)"))
    out.append("=" * W)
    return _finish(out)


def render(engine, scan, proposal=None, mode="OPERATIONAL_TEST", sitf_status="observer not connected (no authority)"):
    led, pol, now = engine.ledger, engine.policy, engine.clock()
    out = ["=" * W, _line(f" SENTINEL INTRADAY TERMINAL  |  {mode}  |  {getattr(engine, 'venue_label', 'PAPER (STUB, OFFLINE)')}"),
           _line(f" {_ts(now)}  |  order authority: {engine.authority}"), "=" * W]
    out += _scan_lines(scan)
    pos = engine.exposure_state()
    out.append(_line(f"[POSITION] {pos}  held {S(led.held_btc)} BTC  cash ${S(led.cash)}  reserved ${S(led.reserved_usd)}"
                     f" / {S(led.reserved_btc)} BTC"))
    out.append(_line(f"           open reservations {len(led.open_reservations())}  AMBIGUOUS {len(engine.ambiguous)}"
                     f"  halted: {led.halted or 'no'}"))
    if proposal is not None:
        p = proposal; q = p.quote
        notional, fee, hs = order_cost_estimate(p, q)
        left = (p.created_ns + pol.approval_window_s * NS - now) // NS
        out.append(_line(f"[PROPOSAL] {p.side} {S(p.q)} BTC/USD @ limit {S(p.L)}  IOC  reason {p.reason}"))
        out.append(_line(f"           notional ${float(notional):.2f}  est. taker fee ${float(fee):.4f}  half-spread ${float(hs):.4f}"
                         + (f"  reservation ${S(p.R)}" if p.side == "BUY" else "")))
        out.append(_line(f"           quote bid {S(q.bid)} ask {S(q.ask)}  approval window {left}s  id {p.proposal_id[:12]}"))
        # EAR-0021 (F02): everything the Founder approves is on screen. Display only; no gate reads these lines.
        held_n = led.held_btc * q.bid
        if p.side == "BUY":
            if isinstance(pol, HeadroomPolicy):
                out.append(_line(f"[HEADROOM] {pol.proposal_bid_headroom_bps} bp; "
                                 f"minimum send bid {S(pol.minimum_send_bid(q.bid))} USD/BTC"))
            out.append(_line(f"[EXPOSURE] BTC notional after fill <= ${float(held_n + notional):.2f} (R8 cap ${S(pol.max_btc_notional)})"
                             f"  reservation ${S(p.R)} (R7 cap ${S(pol.max_buy_reservation)})  leverage none, long only"))
        else:
            out.append(_line(f"[EXPOSURE] reduces held BTC {S(led.held_btc)} by {S(p.q)}  no new exposure"))
        # EAR-0022 (F03, Founder: option A): the exact operational-test statement. No predictive, economic or
        # profitability claim follows from a Mode A order; the elapsed hold never authorizes an exit by itself.
        sig = ("SIGNAL: NONE \u2014 OPERATIONAL TEST" if p.mode == "OPERATIONAL_TEST" else f"SIGNAL: {p.mode}")
        out.append(_line(f"[SIGNAL]   {sig}  reason {p.reason}  decision bar {_ts(p.bar_t_ns)} (completed 1-min)"
                         f"  quote age at proposal {(p.created_ns - q.t_ns) / NS:.1f}s"))
        out.append(_line(f"[EXPIRY]   approval expires {_ts(p.created_ns + pol.approval_window_s * NS)}; void earlier if the decision"
                         f" bar is superseded (R21) or the send-time quote is older than {pol.freshness_s}s (R4)"))
        out.append(_line(f"[IDENTITY] proposal {p.proposal_id}"))
        out.append(_line("           order id assigned at approval: SL1I-<authorization id, 32 hex>; single use"))
        out.append(_line(f"[POLICY]   digest {pol.digest()}"))
        rec = engine.journal.of_type("RECONCILE")
        out.append(_line(f"[RECONCILE] authority {engine.authority}  AMBIGUOUS {len(engine.ambiguous)}  open reservations "
                         f"{len(led.open_reservations())}  halted: {led.halted or 'no'}  last reconciliation: "
                         + (("ok" if rec[-1]["body"].get("ok") == "yes" else "FAILED") if rec else "none yet (authority from broker resync)")))
        out.append(_line(f"[CONTROLS] type '{p.approval_token}' to approve; anything else declines"))
    st = engine.journal.of_type("CLOSURE")
    if st:
        c = st[-1]["body"]
        out.append(_line(f"[CLOSURE] operational: {c['operationally_closed']} ({c['position_state']})  "
                         f"accounting final: {c['accounting_final']} ({c['accounting_pending']})"))
    else:
        out.append(_line("[CLOSURE] operational: open cycle  accounting final: no"))
    out.append(_line(f"[SITF] {sitf_status}"))
    out.append("=" * W)
    return _finish(out)


def run_terminal_mode_a(engine, market, scan, read_input, write, hold_s=120):
    """Attended Mode A: each proposal is rendered and the Founder's typed input approves or declines it."""
    def approve(p):
        write(render(engine, scan, p))
        typed = read_input(f"approve {p.side}? > ")
        write(f"> {typed}")
        return typed
    write(render(engine, scan))
    result = run_mode_a(engine, market, approve, hold_s=hold_s)
    write(render(engine, scan))
    return result

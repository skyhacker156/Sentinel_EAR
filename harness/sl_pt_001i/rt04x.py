"""FD-RT04X-1: exit-only successor of RT04. Default-refusing Alpaca PAPER composition; developed OFFLINE; no release embedded.

    check  offline: release, code identity, policy, journal, RT04 closure and binding files. Sends, writes and uses nothing.
    exit   ONE release-bound invocation: at most ONE typed-approval BTC/USD limit IOC SELL of the whole broker-available BTC.

One new module; no accepted module is changed. Adopted bounds (FD-RT04X-1, RT04 only):
  start      |RT04 ledger cash - broker cash| < $0.01, and 0 <= RT04 ledger BTC - broker BTC <= 0.25% of the RT04 fill + 1e-9
  sell       q = broker BTC, all of it available, <= 0.000220568; q x L >= the adopted $10.03 floor; no BUY, no retry
  after      broker BTC exactly 0, and -$0.01 < (pre-sell cash + gross proceeds - broker cash) < 0.25% of gross + $0.01
Every difference is recorded as UNATTRIBUTED, never as a fee. R17/R19 (entries) are untouched; R20 realized loss runs from
RT04's own opening cash (the existing ROUND_CLOSED record, plus one record for the unattributed post-sell difference).
Release-scoped pricing: exit_limit_headroom_bps ("0" or "20") sets L = floor(bid x (1 - h)); an IOC sell fills at the bid or better,
never below L. A bid below L at send is refused before any intent. The output is a LINKED closure over RT04 and this attempt,
always certified=no. The RT04 closure is verified and never changed; RT04X marker types are not D13 attempts, so the existing
derive_closure (which would call a sell-only attempt NO_ENTRY) is never applied to this one.
"""
import argparse
import contextlib
import dataclasses
import hashlib
import json
import os
import sys
import time
from fractions import Fraction
from pathlib import Path

from sl_pt_001.evidence import jcs_bytes
from sl_pt_001.exact import floor_to, parse_rfc3339_ns
from . import binding as BD
from . import p21_paper as PP
from .broker import BrokerReadError, btc_position
from .journal import Journal, JournalError
from .ledger import Ledger
from .lifecycle import GovernanceRefusal, NS, S
from .live_market import MarketDataInvalid
from .mode_a import _AUTHORITY_LOCKS, acquire_lock, state_dir_for
from .operational import _aligned_exit_delay

GATE, SCOPE = "FD-RT04X", "RT04X_EXIT_ONLY_ONE_SELL"
RT04_CLOSURE = "8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39"
RT04_RELEASE = "76ef258077d8d7ac6f709d12d73b170f421fb0ff4cbb444df3ca5c15583885ed"
MAX_SELL = Fraction("0.000220568")
CENT, TICK, RATE = Fraction(1, 100), Fraction(1, 10**9), Fraction("0.0025")
HEADROOM = ("0", "20")
EXIT_WINDOW_S, RECONCILE_READS, RECONCILE_WAIT_S, QUERY_WAIT_S, SETTLE_WAIT_S = 600, 6, 10, 30, 5
KEYS = {"gate", "scope", "candidate_commit", "policy_digest", "d11r_report_sha256", "predecessor_closure_sha256", "max_sell_btc",
        "exit_limit_headroom_bps", "issued_utc", "expires_utc"}
KIND, FILE = "RT04X_LINKED_CLOSURE_V1", "RT04X_LINKED_CLOSURE.json"
MARK, END, ADMITTED, AFTER = "RT04X_EXIT_ATTEMPT", "RT04X_ATTEMPT_END", "RT04X_ADMITTED", "RT04X_UNATTRIBUTED_AFTER_SELL"
TRADING = {"SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AMBIGUOUS", "LEDGER_HALT", "NOT_SENT", "REJECTED"}
STATE_SUBDIR = "sl_pt_001i_state_paper"
_now = time.time_ns
refuse, require = PP.refuse, PP.require


# ---------------------------------------------------------------- offline gates (before consumption, credentials or I/O)
def check_release(path, typed, running_commit, now_ns):
    if not path or not PP.HEX64.fullmatch(typed or ""):
        refuse(f"no {GATE} release record and typed SHA-256 supplied")
    try:
        data = Path(path).read_bytes()
        rec = json.loads(data, object_pairs_hook=PP._unique)
    except (OSError, ValueError):
        refuse("release record unreadable or not JSON with unique keys")
    if hashlib.sha256(data).hexdigest() != typed:
        refuse("release record does not match the typed SHA-256")
    if not isinstance(rec, dict) or set(rec) != KEYS or not all(isinstance(v, str) for v in rec.values()) \
            or (rec["gate"], rec["scope"]) != (GATE, SCOPE):
        refuse(f"release record is not a {GATE} {SCOPE} release")
    if rec["predecessor_closure_sha256"] != RT04_CLOSURE:
        refuse("release does not name the exact RT04 closure")
    if rec["max_sell_btc"] != S(MAX_SELL) or rec["exit_limit_headroom_bps"] not in HEADROOM:
        refuse("release sell cap or headroom is not an adopted value")
    if not (PP.UTC.fullmatch(rec["issued_utc"]) and PP.UTC.fullmatch(rec["expires_utc"])) \
            or not PP._utc_ns(rec["issued_utc"]) <= now_ns < PP._utc_ns(rec["expires_utc"]):
        refuse("release is not yet valid or has expired")
    if not PP.HEX40.fullmatch(rec["candidate_commit"]) or rec["candidate_commit"] != running_commit():
        refuse("release names a different commit than the running checkout")
    return rec


def rt04_state(J, folder=None):
    """RT04 from THIS journal: its attempt range, its final ledger, its one filled BUY; nothing traded since."""
    marks = [r["seq"] for r in J if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("scope") in PP.D13_SCOPES]
    require(marks and J[marks[-1]]["body"]["release_sha256"] == RT04_RELEASE, "RT04 is not the latest D13 attempt")
    R = PP._attempt_range(J, marks[-1])
    if folder is not None:
        data, _ = PP._read(Path(folder), PP.CLOSURE_FILE)
        require(hashlib.sha256(data).hexdigest() == RT04_CLOSURE, "closure folder is not RT04's")
        doc = PP.verify_closure(folder, journal=J)
        require(doc["journal"]["anchor_seq"] == marks[-1], "RT04 closure anchors a different attempt")
    out = PP.derive_closure(R)
    intents = [r["body"] for r in R if r["type"] == "SEND_INTENT"]
    require(len(intents) == 1 and intents[0]["request"]["side"] == "buy" and not out["unresolved"]
            and Fraction(out["sold_btc"]) == 0 and 0 < Fraction(out["bought_btc"]) <= MAX_SELL
            and not [r for r in R if r["type"] == "OP_FEE_PENDING"], "RT04 is not one resolved BUY with nothing sold")
    recs = [r["body"]["ledger"] for r in R if r["type"] == "RECONCILE"]
    require(recs and Fraction(recs[-1]["held_btc"]) == Fraction(out["bought_btc"]), "RT04 final ledger unavailable")
    return {"anchor": R[0], "end": R[-1], "cash": Fraction(recs[-1]["cash"]), "btc": Fraction(recs[-1]["held_btc"]),
            "opening_cash": Fraction(intents[0]["round_open_cash"]), "coid": intents[0]["coid"]}


def preconsumption(home, journal_dir, folder, d11r_report, sha, out):
    """Read-only. Returns the reasons not to start; the release stays unused."""
    f = []
    try:
        BD.load_key(home)
        reg = BD.load_registry(home)
        paper = reg.get("paper") or {}
        if not paper or BD._norm(paper["root"]) != BD._norm(journal_dir) or any(
                BD._norm(r) == BD._norm(journal_dir) for r in reg["retired_roots"]):
            f.append("journal folder is not the registered paper state root")
        if not paper or reg["d11_receipts"].get(BD.file_sha256(d11r_report)) != paper.get("commitment"):
            f.append("D11R report receipt does not equal the registered paper commitment")
        d = os.path.join(os.path.realpath(journal_dir), STATE_SUBDIR)
        path = os.path.join(d, "journal.jsonl")
        if not os.path.isfile(path):
            return f + ["no paper journal"]
        J = Journal(path).records
        st = rt04_state(J, folder)
        if {r["type"] for r in J[st["end"]["seq"] + 1:]} & TRADING:
            f.append("trading records follow RT04")
        if any(r["type"] == "LEDGER_HALT" for r in J):
            f.append("journal holds a ledger halt")
        if BD.unresolved_in_journal(J):
            f.append("journal holds an unresolved order")
        if os.path.exists(os.path.join(d, "state.lock")) or os.path.exists(BD._paths(home)["lock"]):
            f.append("another invocation holds a lock")
        if (Path(home) / "releases" / f"{sha}.consumed").exists():
            f.append("this release was already used (one run per release)")
        if Path(out).exists():
            f.append("output folder already exists")
    except BD.BindingRefused as e:
        f += e.failures
    except (OSError, ValueError, KeyError, TypeError, JournalError) as e:
        f.append(f"{type(e).__name__}: {e}")
    return f


# ---------------------------------------------------------------- engine
class RT04XEngine(PP.P21PaperEngine):
    """The accepted paper engine restricted to one EXIT. `recovery` is structurally always on: the existing rules then
    refuse every BUY and admit only exposure not exceeding this journal's own net filled quantity."""
    recovery = property(lambda self: True, lambda self, value: None)

    def __init__(self, *args, rt04, headroom_bps, **kwargs):
        super().__init__(*args, scope="run", **kwargs)
        self.rt04, self.headroom = rt04, Fraction(int(headroom_bps), 10000)
        self.admitted, self.proposed = None, False

    def _p21_offline(self):
        return (self.scope in PP.ORDER_COMMANDS and self.send_released and self.renewed and self.admitted is not None
                and PP.is_order_capable(self.broker))

    def run(self, *a, **k):
        raise GovernanceRefusal(["RT04X has no entry or automatic run"])

    def _broker_btc(self):
        """BTC is the only position and all of it is available; otherwise the read fails closed."""
        rows = self.broker.get_positions()
        qty, self.foreign_positions = btc_position(rows)
        if self.foreign_positions:
            raise ValueError("other positions held")
        for x in rows:
            if x.get("side", "long") != "long" or x.get("qty_available") is None or Fraction(x["qty_available"]) != qty:
                raise ValueError("BTC is not all available")
        return qty

    def admit(self):
        """After resume_authority has set the ledger from the broker: the adopted start bounds, or refuse."""
        dc, db = self.rt04["cash"] - self.ledger.cash, self.rt04["btc"] - self.ledger.held_btc
        f = [] if abs(dc) < CENT else ["start cash difference is not under $0.01"]
        if not (0 <= db <= RATE * self.rt04["btc"] + TICK and 0 < self.ledger.held_btc <= MAX_SELL):
            f.append("start BTC difference is outside the adopted bound")
        f += ["account not eligible: " + x for x in PP.raw_eligibility_failures(self.broker.get_account())]
        f += self._later_orders()
        if f:
            self.journal.append("RT04X_ADMISSION_REFUSED", {"failures": f, "cash_difference": S(dc), "btc_difference": S(db)})
            raise GovernanceRefusal(f)
        self.journal.append(ADMITTED, {"broker_cash": S(self.ledger.cash), "broker_btc": S(self.ledger.held_btc),
                            "rt04_ledger_cash": S(self.rt04["cash"]), "rt04_ledger_btc": S(self.rt04["btc"]),
                            "cash_difference": S(dc), "btc_difference": S(db), "attribution": "UNATTRIBUTED"})
        self.admitted = (self.ledger.cash, self.ledger.held_btc)

    def _later_orders(self):
        rows = self.broker.list_all_orders()
        try:
            t = {o["client_order_id"]: parse_rfc3339_ns(o["submitted_at"]) for o in rows}
            later = [c for c, v in t.items() if v >= t[self.rt04["coid"]] and c != self.rt04["coid"]]
            return ["orders other than RT04's BUY at or after it"] if later or len(t) != len(rows) else []
        except (KeyError, TypeError, ValueError, AttributeError):
            return ["order history unavailable or without submission times"]

    def _proposal(self, side):
        if side != "EXIT" or self.admitted is None or self.proposed:
            raise GovernanceRefusal(["RT04X permits exactly one admitted EXIT proposal"])
        p = super()._proposal("EXIT")
        self.proposed = True
        p = dataclasses.replace(p, L=floor_to(p.quote.bid * (1 - self.headroom), self.policy.price_increment))
        f = self._bounds(p)
        if f:
            self.journal.append("P21_PROPOSAL_REFUSED", {"side": "EXIT", "failures": f, "proposal": p.body()})
            raise GovernanceRefusal(f)
        return p

    def _bounds(self, p):
        f = [] if p.side == "EXIT" else ["RT04X sells only"]
        if not (0 < p.q <= MAX_SELL and p.q == self.ledger.held_btc == self.admitted[1]):
            f.append("sell quantity is not the whole admitted broker BTC")
        if p.q * p.L < self.policy.exit_cost_floor:
            f.append("sell below the adopted $10.03 floor")
        return f

    def _rule_failures(self, p, a, quote, now):
        f = super()._rule_failures(p, a, quote, now) + self._bounds(p)
        if quote.bid < p.L:
            f.append("fresh bid is below the sell limit: nonmarketable, not sent")
        if any(r["type"] == "SEND_INTENT" for r in self.journal.records[self.attempt_seq:]):
            f.append("RT04X already sent its one order")
        return f

    def _broker_state_failures(self):
        """Exact, except once: after this attempt's SELL has sold everything, the adopted cash bound."""
        try:
            pos, opn, acct = self._broker_btc(), self.broker.list_open_orders(), self.broker.get_account()
            cash = Fraction(acct["cash"])
        except (ValueError, KeyError, TypeError) as e:
            return [f"broker position identity: {e}"]
        except BrokerReadError as e:
            return [f"broker read failed: {e}"]
        f = ["broker has open orders (R11/R16)"] if opn else []
        f += self.identity_failures(acct)
        if f or (cash, pos) == (self.ledger.cash, self.ledger.held_btc):
            return f
        mismatch = (["broker cash differs from ledger"] if cash != self.ledger.cash else []) + \
            (["broker BTC/USD position differs from ledger"] if pos != self.ledger.held_btc else [])
        R = self.journal.records[self.attempt_seq:] if self.attempt_seq is not None else []
        sold = [r["body"] for r in R if r["type"] == "FILL"]
        if not sold or self.ledger.open_reservations() or self.ledger.halted or any(r["type"] == AFTER for r in R):
            return mismatch
        gross = sum((Fraction(x["qty"]) * Fraction(x["price"]) for x in sold), Fraction(0))
        d = self.ledger.cash - cash                                   # pre-sell broker cash + gross - broker cash
        if not (pos == 0 == self.ledger.held_btc and -CENT < d < RATE * gross + CENT):
            return mismatch + ["post-sell difference is outside the adopted RT04X bound"]
        self.ledger.resync(cash, pos, "venue-reported balances; unattributed post-sell difference (FD-RT04X-1)")
        self.journal.append(AFTER, {"usd": S(d), "gross_usd": S(gross), "attribution": "UNATTRIBUTED"})
        t = self.clock()                                              # R20: realized loss equals broker cash - RT04 opening cash
        self.realized.append((t, -d))
        self.journal.append("ROUND_CLOSED", {"t_ns": str(t), "pnl": S(-d), "residual_btc": "0", "basis": "unattributed difference"})
        return []


@contextlib.contextmanager
def invocation(policy, broker, market, state_root, d11r_report, cred, folder, headroom_bps, *, home, monotonic, getter=None):
    """Same order as p21_paper.paper_invocation: account read, authority lock, binding, state lock. Resume is the caller's."""
    if type(broker) is not PP.AlpacaPaperBroker or type(policy) is not PP.EnvelopePolicy or not PP.is_order_capable(broker):
        raise GovernanceRefusal(["RT04X requires the order-capable paper broker and the adopted policy"])
    authority = lock = None
    try:
        acct = broker.get_account()
        account_id = acct.get("id")
        authority = BD.acquire_authority(home)
        BD.check_renewal_binding(home, d11r_report, account_id)      # read-only, before bind_execution can register anything
        verifier = BD.bind_execution(home, state_root, d11r_report, account_id)
        d = state_dir_for(state_root, "paper")
        lock = acquire_lock(d)
        _AUTHORITY_LOCKS[lock] = authority
        private = Path(d) / "f3_operational_provenance"
        private.mkdir(mode=0o700, exist_ok=True)
        journal = Journal(os.path.join(d, "journal.jsonl"))
        rt04 = rt04_state(journal.records, folder)                   # again, now under the locks
        require(not {r["type"] for r in journal.records[rt04["end"]["seq"] + 1:]} & TRADING, "trading records follow RT04")
        eng = RT04XEngine(Ledger(Fraction(0)), journal, broker, policy, market, adapter=PP.PaperSealedAdapter(cred, getter),
                          binding_check=lambda: not verifier(broker.get_account()), monotonic=monotonic,
                          provenance_dir=private, rt04=rt04, headroom_bps=headroom_bps)
        eng._receipt = (home, d11r_report, account_id)
        eng.journal.append("ACCOUNT_BINDING_CHECK", {"outcome": "PASS"})
    except BD.BindingRefused as e:
        PP._release(lock, authority)
        raise GovernanceRefusal(e.failures + ["(CX-02 private account binding)"]) from None
    except BaseException:
        PP._release(lock, authority)
        raise
    try:
        yield eng
    finally:
        PP._release(lock, authority)


# ---------------------------------------------------------------- linked closure
def linked(J, anchor):
    """The whole round trip, re-derived from the local journal: RT04's BUY range and this attempt's range."""
    m = J[anchor]
    require(m["type"] == MARK, "anchor is not an RT04X attempt")
    ends = [r["seq"] for r in J if r["type"] == END and r["body"]["attempt_seq"] == anchor]
    require(len(ends) == 1 and PP._chain_ok(J, J[0]["prev"]), "attempt has no single end, or the journal chain is broken")
    R, st = J[anchor:ends[0] + 1], rt04_state(J)
    require(st["end"]["seq"] < anchor and not {r["type"] for r in J[st["end"]["seq"] + 1:anchor]} & TRADING,
            "trading records lie between RT04 and this attempt")
    intents = {r["body"]["coid"]: r["body"]["request"] for r in R if r["type"] == "SEND_INTENT"}
    require(all(x["side"] == "sell" for x in intents.values()) and len(intents) <= 1, "attempt is not at most one sell")
    done = {r["body"]["coid"] for r in R if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED")}
    fills = [r for r in R if r["type"] == "FILL"]
    require(all(r["body"]["coid"] in intents for r in fills), "a fill does not belong to this attempt")
    sold = sum((Fraction(r["body"]["qty"]) for r in fills), Fraction(0))
    gross = sum((Fraction(r["body"]["qty"]) * Fraction(r["body"]["price"]) for r in fills), Fraction(0))
    adm = next((r["body"] for r in R if r["type"] == ADMITTED), None)
    after = next((r["body"] for r in R if r["type"] == AFTER), None)
    unresolved = sorted(set(intents) - done) + [r["type"] for r in R if r["type"] in ("LEDGER_HALT", "FILLS_INVALID", "FILLS_UNVERIFIED")]
    recs = [r for r in R if r["type"] == "RECONCILE"]
    changed = max([r["seq"] for r in R if r["type"] in ("FILL", AFTER)], default=-1)
    ok = bool(recs) and recs[-1]["seq"] > changed and recs[-1]["body"]["ok"] == "yes"
    led = recs[-1]["body"]["ledger"] if ok else None
    residual = [r["body"]["state"] for r in R if r["type"] == "P21_RESIDUAL"]
    if unresolved:
        cls = "UNRESOLVED"
    elif not any(r["type"] == "TERMINAL" for r in R):
        cls = "EXIT_NOT_EXECUTED"
    elif sold == 0:
        cls = "EXIT_NOT_FILLED"
    elif adm is None or sold != Fraction(adm["broker_btc"]):
        cls = "RESIDUAL"
    elif not ok or Fraction(led["held_btc"]) != 0 or residual[-1:] != ["EXACT_ZERO"] \
            or st["btc"] - Fraction(adm["btc_difference"]) - sold != 0 \
            or Fraction(adm["broker_cash"]) + gross - Fraction(after["usd"] if after else 0) != Fraction(led["cash"]):
        cls = "UNRESOLVED"
    else:
        cls = "ROUND_TRIP_COMPLETED_FLAT"
    flat = cls == "ROUND_TRIP_COMPLETED_FLAT"
    orders, events = PP.project_attempt(R)
    blockers = ["positive attributable venue fee evidence missing"] + ([] if flat else [f"classification {cls}"])
    return {"kind": KIND, "rt04": {"closure_sha256": RT04_CLOSURE, "release_sha256": RT04_RELEASE,
                                   "anchor_hash": st["anchor"]["hash"], "end_hash": st["end"]["hash"]},
            "rt04x": dict(m["body"], anchor_seq=anchor, anchor_hash=m["hash"], end_seq=ends[0], end_hash=J[ends[0]]["hash"]),
            "orders": orders, "events": events,
            "outcome": {"classification": cls, "certified": "no", "certification_blockers": blockers, "unresolved": unresolved,
                        "bought_btc": S(st["btc"]), "sold_btc": S(sold), "gross_proceeds_usd": S(gross),
                        "rt04_opening_cash": S(st["opening_cash"]), "final_broker_cash": led["cash"] if flat else "UNAVAILABLE",
                        "net_usd": S(Fraction(led["cash"]) - st["opening_cash"]) if flat else "UNAVAILABLE",
                        "unattributed": {"start_cash": adm["cash_difference"] if adm else "UNAVAILABLE",
                                         "start_btc": adm["btc_difference"] if adm else "UNAVAILABLE",
                                         "after_sell_usd": after["usd"] if after else ("0" if flat else "UNAVAILABLE")}}}


def verify_linked(folder, *, journal):
    data, _ = PP._read(Path(folder), FILE)
    doc = json.loads(data, object_pairs_hook=PP._unique)
    require(doc == linked(journal, doc["rt04x"]["anchor_seq"]), "linked closure does not re-derive from the journal")
    return doc


# ---------------------------------------------------------------- the one exit
def sell_once(eng, read_input, write):
    read_input("Press Enter when ready. A proposal then appears just after the next minute starts; you have about 45 seconds to approve it. ")
    for n in range(3):                                                # market DATA only: no proposal exists until this succeeds
        eng.market.sleep(_aligned_exit_delay(eng.clock(), 1))        # R21 binds the 1-minute bar: start of a minute
        try:
            p = eng._proposal("EXIT")
            break
        except MarketDataInvalid:
            write("market data not usable this minute" + ("; waiting for the next" if n < 2 else "; nothing sent"))
    else:
        return
    eng.record_proposal(p)
    write(f"PROPOSAL SELL {p.proposal_id[:12]} q={S(p.q)} BTC limit={S(p.L)} bid={S(p.quote.bid)} (at least ${float(p.q * p.L):.4f})")
    typed = read_input(f"Type exactly  {p.approval_token}  to sell; anything else declines > ")
    if not isinstance(typed, str) or typed.strip() != p.approval_token:
        eng.decline(p)
        write("DECLINED: nothing sent")
        return
    coid = eng.execute(p, eng.approve(p, typed), eng.market.quote)
    for _ in range(eng.policy.not_found_queries + 2):                 # GET-only resolution; never a resubmission
        if coid not in eng.ambiguous:
            break
        eng.market.sleep(QUERY_WAIT_S)
        eng.resolve_ambiguous(coid)
    for _ in range(eng.policy.fill_verify_attempts):
        if eng.orders[coid].get("state") not in ("OPEN", "SETTLING"):
            break
        eng.market.sleep(SETTLE_WAIT_S)
        with contextlib.suppress(BrokerReadError):
            eng.settle(coid)
    if eng.orders[coid].get("outcome") == "FULL":
        for _ in range(RECONCILE_READS):                              # GET-only: let the venue's balances settle
            if not eng.reconcile():
                break
            eng.market.sleep(RECONCILE_WAIT_S)


def execute(policy, broker, market, state_root, d11r_report, cred, rec, sha, candidate, folder, out, *, home, read_input, write,
            monotonic=time.monotonic_ns, getter=None):
    try:
        with invocation(policy, broker, market, state_root, str(d11r_report), cred, folder, rec["exit_limit_headroom_bps"],
                        home=home, monotonic=monotonic, getter=getter) as eng:
            eng.journal.append(MARK, {"release_sha256": sha, "predecessor_closure_sha256": RT04_CLOSURE,
                                      "candidate_commit": candidate["commit"], "candidate_tree": candidate["tree"],
                                      "policy_digest": policy.digest(), "d11r_report_sha256": rec["d11r_report_sha256"],
                                      "max_sell_btc": rec["max_sell_btc"], "exit_limit_headroom_bps": rec["exit_limit_headroom_bps"],
                                      "expires_utc": rec["expires_utc"]})
            eng.attempt_seq = anchor = eng.journal.records[-1]["seq"]
            try:
                eng.resume_authority()
                eng.admit()
                eng.deadlines = {"EXIT": min(PP._utc_ns(rec["expires_utc"]), eng.clock() + EXIT_WINDOW_S * NS)}
                eng.renewed = eng.send_released = True
                try:
                    sell_once(eng, read_input, write)
                finally:
                    eng.closure()
            except GovernanceRefusal as e:
                write("REFUSED: " + "; ".join(e.failures))
            except Exception as e:                                    # any failure: no further order; closure says what is known
                write(f"STOPPED: {type(e).__name__}")
            finally:
                eng.journal.append(END, {"attempt_seq": anchor, "unresolved_orders": eng._unresolved_orders()})
            doc = linked(eng.journal.records, anchor)
            PP._write(Path(out), {FILE: jcs_bytes(doc) + b"\n"})
            verify_linked(out, journal=eng.journal.records)
            o = doc["outcome"]
            write(f"RT04X {o['classification']}  certified={o['certified']}  sold={o['sold_btc']}  final_cash={o['final_broker_cash']}  "
                  f"net_usd={o['net_usd']}  closure_sha256={hashlib.sha256((Path(out) / FILE).read_bytes()).hexdigest()}")
            return 0 if o["classification"] == "ROUND_TRIP_COMPLETED_FLAT" else 3
    except GovernanceRefusal as e:
        raise SystemExit("refused: " + "; ".join(e.failures)) from None


def main(argv=None):
    from . import preflight as PRE
    from .live_market import LiveMarket
    from .transport import ReadOnlyTransport
    ap = argparse.ArgumentParser(prog="sl_pt_001i.rt04x")
    ap.add_argument("command", choices=("check", "exit"))
    for name in ("release-record", "release-sha256", "d11r-report", "journal-dir", "rt04-closure", "out"):
        ap.add_argument("--" + name, required=True)
    a = ap.parse_args(argv)
    harness = Path(__file__).resolve().parent.parent
    rec = check_release(a.release_record, a.release_sha256, lambda: PP.code_identity(harness)[0], _now())
    try:
        policy = PP.adopted_policy(a.d11r_report, rec["policy_digest"], rec)
    except (OSError, ValueError, KeyError) as e:
        refuse(f"adopted policy: {e}")
    home = BD.default_home()
    bad = preconsumption(home, a.journal_dir, a.rt04_closure, a.d11r_report, a.release_sha256, a.out)
    if bad:
        refuse("readiness: " + "; ".join(bad) + " -- release NOT used")
    if a.command == "check":
        print("CHECK PASS: release, code, policy, journal, RT04 closure and binding files OK; nothing sent, release unused")
        return 0
    key, sec = os.environ.get(PRE.ENV_KEY), os.environ.get(PRE.ENV_SECRET)
    if not key or not sec:
        refuse(f"set {PRE.ENV_KEY} and {PRE.ENV_SECRET} in this shell (never printed); release NOT used")
    candidate = dict(zip(("commit", "tree"), PP.code_identity(harness)))
    PP.consume_release(home, a.release_sha256)                        # before any I/O
    cred = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}
    from .order_transport import paper_broker
    return execute(policy, paper_broker(cred)[0], LiveMarket(ReadOnlyTransport()), a.journal_dir, a.d11r_report, cred, rec,
                   a.release_sha256, candidate, a.rt04_closure, Path(a.out), home=home, read_input=input, write=print)


if __name__ == "__main__":
    sys.exit(main())

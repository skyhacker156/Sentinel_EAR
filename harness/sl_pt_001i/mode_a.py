"""Strike I-4 §4: the bounded SMOKE TEST and attended MODE A, from a recorded pre-flight and an adopted policy.

    smoke: live keyless BTC/USD data + paper READS (GET-only ReadOnlyTransport) -> one real-data terminal render and
           one proposal that is DECLINED whatever is typed. No order-capable object exists in this process path.
    run:   attended Mode A on PAPER (requires --paper-orders-authorized, i.e. Founder decision D13): smallest exitable
           BTC/USD size under the frozen policy, IOC limit, typed approval of every submission, 120 s hold, 15 min
           target, exposure never abandoned (exit proposals continue; unresolved state is reported).

Both refuse to start unless: the pre-flight report says PREFLIGHT_PASS from a live read-only run (or an offline
fixture when --offline-fixture is given), the typed --adopt-policy-digest equals the report's proposed digest, and
the policy rebuilt from the report's verified account and asset metadata has that same digest. The journal goes to
a new folder outside the repository. No strategy-performance claim is made by either command.
"""
import argparse, json, os, sys, time
from fractions import Fraction

from .lifecycle import Engine, freeze_policy_from_account, propose_entry, GovernanceRefusal, NS, S, identity_failures
from .broker import BrokerReadError
from .ledger import Ledger
from .journal import Journal
from .terminal import render, run_terminal_mode_a
from .transport import ReadOnlyTransport, fixture_factory
from .broker import AlpacaPaperClient, TransportNotSent, TransportUncertain
from .order_transport import AlpacaPaperBroker, adapt
from .live_market import LiveMarket
from . import preflight as PRE

PLACEHOLDER_SCAN = {"coverage": {"eligible": 1, "valid": 1, "fraction": 1.0, "rejected_future_observations": 0},
                    "result": "NOT_RUN (execution instrument BTC/USD only; the universe scan is separate)",
                    "shortlist": [], "population": []}


MAX_PREFLIGHT_AGE_S = 24 * 3600
REGISTRY_ENV = "SL_PT_001I_STATE_REGISTRY"


def registry_path():
    return os.environ.get(REGISTRY_ENV) or os.path.join(os.path.expanduser("~"), ".sl_pt_001i_state_registry.json")


def check_registry(state_root, register=False, path=None):
    """EAR-0024 (CX-02, competing roots): ONE registered paper state root per machine user, so two folders cannot
    both claim GENESIS for the same account. The registry holds a folder PATH only, never account data. A change
    of root is refused unless re-registered deliberately (--register-state-root), which the new journal records.
    Returns the previously registered root when it changed, else None. Unreadable registry -> refused."""
    path = path or registry_path()
    real = os.path.realpath(state_root)
    cur = None
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                cur = json.load(f)["paper"]
        except (OSError, ValueError, KeyError, TypeError):
            raise GovernanceRefusal([f"state-root registry {path} unreadable: repair or remove it deliberately (CX-02)"]) from None
    if cur is not None and os.path.normcase(cur) == os.path.normcase(real):
        return None
    if cur is not None and not register:
        raise GovernanceRefusal([f"another paper state root is registered ({cur}); use that --journal-dir, or "
                                 "re-register deliberately with --register-state-root (CX-02)"])
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"paper": real}, f); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
    return cur or ""


def attest_account(broker, attested):
    """EAR-0024 (CX-02): before any state is selected, the live account number must equal what the operator typed.
    Compared in memory; neither value is written anywhere."""
    if not attested or not str(attested).strip():
        raise GovernanceRefusal(["operator account attestation required (CX-02)"])
    try:
        acct = broker.get_account()
    except BrokerReadError as e:
        raise GovernanceRefusal([f"broker read failed: {e}"]) from None
    f = identity_failures(attested, acct)
    if f:
        raise GovernanceRefusal(f)
    return acct


def load_policy(report_path, typed_digest, allow_fixture=False):
    with open(report_path, encoding="utf-8") as f:
        rep = json.load(f)
    why = []
    if rep.get("verdict") != "PREFLIGHT_PASS":
        why.append(f"pre-flight verdict {rep.get('verdict')}")
    if rep.get("source") != "LIVE_READ_ONLY_PAPER" and not (allow_fixture and rep.get("source") == "OFFLINE_FIXTURE"):
        why.append(f"pre-flight source {rep.get('source')} (a live read-only pre-flight is required)")
    pp = rep.get("proposed_policy") or {}
    if not typed_digest or typed_digest != pp.get("digest"):
        why.append("typed --adopt-policy-digest does not equal the report's proposed policy digest")
    d = rep.get("data", {})
    if rep.get("source") == "LIVE_READ_ONLY_PAPER":                    # EAR-0024 (CX-02): a live report must carry
        if (d.get("execution_readiness") or {}).get("operator_account_attested") is not True:   # the operator's
            why.append("pre-flight report lacks the operator account attestation (CX-02)")     # in-memory match
        try:
            age = time.time() - PRE.parse_rfc3339_ns(rep["observed_utc"]) / 1e9
        except (KeyError, TypeError, ValueError):
            age = None
        if age is None or age < -120 or age > MAX_PREFLIGHT_AGE_S:
            why.append(f"pre-flight report older than {MAX_PREFLIGHT_AGE_S // 3600} h or undated: run D11 again (F06)")
    pol = None
    if not why:
        pol = freeze_policy_from_account(d["account"]["cash"], d["account"]["equity"], d["asset"])
        if pol.digest() != pp["digest"]:
            why.append("policy rebuilt from the recorded account/asset does not match the proposed digest")
    if why:
        raise SystemExit("refused: " + "; ".join(why))
    return pol, rep


def _readonly_client_transport(ro):
    """AlpacaPaperClient transport over the GET-only ReadOnlyTransport: anything but GET is NOT SENT."""
    def call(method, url, headers, body, **kw):
        if method != "GET":
            raise TransportNotSent("read-only process: no order can be sent")
        r = ro.get(url)
        if r.cls == "UNREACHABLE":
            raise TransportNotSent(r.cls)
        if r.raw is None:
            raise TransportUncertain(r.cls)
        return adapt(r.status, r.raw)
    return call


def readonly_broker(ro):
    return AlpacaPaperBroker(AlpacaPaperClient(transport=_readonly_client_transport(ro)))


STATE_SOURCES = ("paper", "offline")


def state_dir_for(state_root, source):
    """I4-G02 / EAR-0022: ONE durable journal per --journal-dir and source, reused by every invocation (smoke and
    run alike), so a new terminal cannot reset risk counters, lose unresolved orders or bypass reservations. The
    folder name carries NO account-derived value (EAR-0022, F01): which account the journal belongs to is proven
    at every start by the continuity anchors (Engine.continuity_anchors) and fails closed otherwise. Offline-fixture
    state never shares a folder with paper state. Outside the repository. Use one --journal-dir per paper account."""
    if source not in STATE_SOURCES:
        raise ValueError(source)
    real = os.path.realpath(state_root)
    nr, root = os.path.normcase(real), os.path.normcase(PRE.REPO_ROOT)
    if nr == root or nr.startswith(root + os.sep):
        raise SystemExit("refused: the state folder must be OUTSIDE the repository")
    d = os.path.join(real, f"sl_pt_001i_state_{source}")
    os.makedirs(d, exist_ok=True)
    return d


class StateLocked(SystemExit):
    pass


def acquire_lock(d):
    """Step 9: ONE invocation at a time per account journal. Exclusive create; a second terminal is refused."""
    path = os.path.join(d, "state.lock")
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise StateLocked("refused: another invocation holds this account's journal (state.lock). If you are SURE "
                          "no other terminal is running Sentinel, delete state.lock and retry.") from None
    with os.fdopen(fd, "w") as f:
        f.write(f"pid {os.getpid()} at {time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
    return path


def release_lock(path):
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


def build_engine(pol, broker, market, state_root, new_session=False, lock=False, source="paper",
                 attested_account=None, register_root=False, registry=None, genesis=None):
    """EAR-0024 order: (1) attest the live account (paper), (2) the single registered state root, (3) select and lock
    state, (4) resume authority (identity and continuity before any recovery), (5) GENESIS consistency with the
    pre-flight report's balances when the journal holds no anchor yet."""
    acct, prev = None, None
    if source == "paper":
        acct = attest_account(broker, attested_account)
        prev = check_registry(state_root, register_root, registry)
    d = state_dir_for(state_root, source)
    lock_path = acquire_lock(d) if lock else None
    j = Journal(os.path.join(d, "journal.jsonl"))                     # restores everything this account has done
    eng = Engine(Ledger(Fraction(0)), j, broker, pol, market.clock, market.bar_t,
                 attested_account=attested_account if source == "paper" else None)
    try:
        if prev is not None:
            j.append("STATE_ROOT_REGISTERED", {"previous_root": prev, "deliberate": "yes" if register_root else "first use"})
        eng.resume_authority()                                         # recovers or refuses (fail-closed)
        if genesis is not None and not eng.continuity_anchors():
            cash, btc = genesis                                         # CX-02: GENESIS must be the reported account
            if Fraction(str(eng.ledger.cash)) != Fraction(str(cash)) or eng.ledger.held_btc != Fraction(str(btc)):
                eng.journal.append("AUTHORITY_REFUSED", {"failures": ["GENESIS balances differ from the pre-flight report"]})
                raise GovernanceRefusal(["GENESIS: broker cash/BTC differ from the pre-flight report: run D11 again on "
                                         "this account (CX-02)"])
    except BaseException:
        if lock_path:
            release_lock(lock_path)
        raise
    if new_session or not j.of_type("SESSION_OPEN"):
        eng.open_session(None)                                         # a new session is an explicit, journaled act
    eng.lock_path = lock_path
    return eng


def smoke(eng, market, read_input, write):
    """One real-data render, one proposal, declined regardless of input. Returns a summary dict."""
    write(render(eng, PLACEHOLDER_SCAN, sitf_status="observer not connected (no authority)"))
    q = market.quote(); bt = market.bar_t()
    p = propose_entry("OPERATIONAL_TEST", q, bt, eng.clock(), eng.ledger.cash_available, eng.policy)
    eng.record_proposal(p)
    write(render(eng, PLACEHOLDER_SCAN, p))
    typed = read_input("smoke test: this proposal will be DECLINED whatever you type > ")
    eng.decline(p, approver="founder (smoke test; declined by design)")
    st = eng.closure()
    write(render(eng, PLACEHOLDER_SCAN))
    return {"kind": "SMOKE_TEST", "proposal_id": p.proposal_id, "typed_token_matched": typed.strip() == p.approval_token,
            "declined": True, "orders_sent": 0, "closure": st, "market_log": market.log,
            "journal_types": [r["type"] for r in eng.journal.records], "journal_verified": eng.journal.verify()}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sl_pt_001i.mode_a")
    ap.add_argument("command", choices=("smoke", "run"))
    ap.add_argument("--preflight-report", required=True)
    ap.add_argument("--adopt-policy-digest", required=True, help="type the digest you adopt (Founder decision D2)")
    ap.add_argument("--journal-dir", required=True,
                    help="parent folder OUTSIDE the repository: holds the account-bound state journal (reused) and a "
                         "new artifact folder per invocation")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--live", action="store_true", help="real data and paper account")
    g.add_argument("--offline-fixture", metavar="FIXTURE.json", help="smoke only: fixture data and stub reads")
    ap.add_argument("--paper-orders-authorized", action="store_true", help="run only: Founder decision D13")
    ap.add_argument("--new-session", action="store_true", help="journal a new session (daily caps still apply)")
    ap.add_argument("--register-state-root", action="store_true",
                    help="deliberately make --journal-dir the registered paper state root (recorded in its journal)")
    args = ap.parse_args(argv)
    pol, rep = load_policy(args.preflight_report, args.adopt_policy_digest, allow_fixture=bool(args.offline_fixture))
    if args.command == "run" and not (args.live and args.paper_orders_authorized):
        raise SystemExit("refused: run requires --live and --paper-orders-authorized (Founder decision D13)")
    now = time.time_ns()
    d = PRE._out_dir(args.journal_dir, f"mode_a_{args.command}", now)
    if args.offline_fixture:
        with open(args.offline_fixture, encoding="utf-8") as f:
            fx = json.load(f)
        clock = lambda: int(fx["smoke_now_ns"])
        ro = ReadOnlyTransport({"APCA-API-KEY-ID": "OFFLINE-DUMMY-KEY", "APCA-API-SECRET-KEY": "OFFLINE-DUMMY-SECRET"},
                               connection_factory=fixture_factory(fx["fixtures"], []))
        market = LiveMarket(ro, clock=clock, sleeper=lambda s: None)
        broker = readonly_broker(ro)
    else:
        key, sec = os.environ.get(PRE.ENV_KEY), os.environ.get(PRE.ENV_SECRET)
        if not key or not sec:
            raise SystemExit(f"refused: set {PRE.ENV_KEY} and {PRE.ENV_SECRET} in this shell (never printed)")
        cred = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}
        market = LiveMarket(ReadOnlyTransport())                       # keyless data host
        if args.command == "smoke":
            broker = readonly_broker(ReadOnlyTransport(cred))
        else:
            from .order_transport import paper_broker                   # the ONLY order-capable construction
            broker, _ = paper_broker(cred)
    attested = None
    if not args.offline_fixture:                                       # EAR-0024 (CX-02): typed, compared in memory
        attested = input("Paper account number (compared in memory with the broker; never saved) > ")
    try:
        eng = build_engine(pol, broker, market, args.journal_dir, new_session=args.new_session, lock=True,
                           source="offline" if args.offline_fixture else "paper", attested_account=attested,
                           register_root=args.register_state_root,
                           genesis=None if args.offline_fixture else (rep["data"]["account"]["cash"],
                                                                      rep["data"]["positions"]["btc_qty"]))
    except GovernanceRefusal as e:
        raise SystemExit("refused: order authority not granted: " + "; ".join(e.failures)) from None
    eng.venue_label = ("OFFLINE FIXTURE (stub reads, no orders)" if args.offline_fixture else
                       "PAPER READS + LIVE DATA (no order client)" if args.command == "smoke" else "ALPACA PAPER ORDERS")
    lines = []

    def write(x):
        try:
            print(x)
        except UnicodeEncodeError:                                     # a console that cannot show the em dash
            enc = sys.stdout.encoding or "ascii"
            print(x.encode(enc, "replace").decode(enc))
        lines.append(x)                                                # the artifact keeps the exact text (UTF-8)
    try:
        if args.command == "smoke":
            res = smoke(eng, market, input, write)
        else:
            res = run_terminal_mode_a(eng, market, PLACEHOLDER_SCAN, input, write)
            res["journal_types"] = [r["type"] for r in eng.journal.records]; res["journal_verified"] = eng.journal.verify()
    finally:
        release_lock(eng.lock_path)
    with open(args.preflight_report, "rb") as f:
        res.update(policy_digest=pol.digest(), preflight_report_sha256=PRE.hashlib.sha256(f.read()).hexdigest())
    with open(eng.journal.path, encoding="utf-8") as f:
        snapshot = f.read()                                            # the account journal as of this invocation's end
    res["state_journal"] = os.path.basename(os.path.dirname(eng.journal.path))
    sums = PRE.write_artifacts(d, {f"{args.command}_result.json": res, f"{args.command}_terminal.txt": "\n".join(lines) + "\n",
                                   "journal_snapshot.jsonl": snapshot})
    print(f"{res.get('milestone', 'SMOKE_DECLINED')}  folder={d}")
    for s in sums:
        print("  " + s)
    return 0


if __name__ == "__main__":
    sys.exit(main())

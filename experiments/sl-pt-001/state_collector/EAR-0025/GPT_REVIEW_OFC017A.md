# OFC-017A independent review package for GPT

**Candidate published. Activation NONE. Run 03 HOLD.** Codex is the author. Claude offline. GPT is the requested independent technical reviewer and Gemini the methodological reviewer. The founder can relay this package unchanged.

## Exact scope and pins

| Object | Pin |
| --- | --- |
| Accepted baseline | `1f157ece60dc231979ee00f596b97c7dc17f2cc7`, tree `283626bfb2f04bbd3648a37afb39dcaf36adf388` |
| Implementation candidate | `5d4ef0412b2b25632d245c857d547330a2c29b4d`, tree `9c934fe97d833e36125294930e9db40c2c0c00bd` |
| Methodological review input | OFC-015 package `f4588217cd4d3fe71e5f9d57b006721e7b216141` |
| Prior attempt evidence | `37d646aa618ed90be6e6c579999f5b1f45f20f4c` |
| Last Claude handoff | `3ae9e6d17de31d41ad418cf9915aa52bca37aea2` |

| Changed file | Direct dependencies and role |
| --- | --- |
| harness/sl_pt_001i/lifecycle.py | Existing exact decimal/grid helpers, ledger, hash journal and broker adapter. Defines the opt-in policy, quantity, proposal recheck, acknowledgement identity and closure reporting. |
| harness/sl_pt_001i/preflight.py | GET-only transport, BTC/USD market data and asset reader, policy freeze, original private receipt. Exposes check-only profile flag. |
| harness/sl_pt_001i/mode_a.py | D11 report, policy rebuild, private binding, read-only smoke and existing manual terminal. Requires new adopted profile for order-capable Mode A. |
| harness/sl_pt_001i/operational.py | Engine, current market and broker read error. Bounds same-COID polling and prevents repeated BUY or EXIT proposals after an attempted leg in the candidate path. |
| harness/tests_i/test_ofc017_first_contact.py | Python standard library, existing preflight fixture, synthetic broker and fake clock. No new third-party dependency. |

The complete baseline-to-candidate diff follows in Appendix A. The published evidence commit is separate from the implementation pin.

## Acceptance criteria

- **CX-08:** The unconditional legacy digest remains reproducible. The opt-in `OFC-014-B` fields are explicit and digest-bound. D11 and load policy agree on the exact inputs. Reject tampering and legacy order-capable invocation before broker construction. Preserve actual venue metadata. A 10.03 USD floor per side and 1% stressed bid are hypotheses. Use exact fee-adjusted grids and the immutable approved limit. The fixture gives BUY 0.000169280 BTC, modeled EXIT 0.000168856 BTC, reservation $10.21. The previous BUY tick fails modeled EXIT eligibility. Keep cash, R7/R8/R12/R20, private binding and manual approval gates. No repeated entry after a confirmed positive BUY in the bound journal.
- **CX-09:** A nonterminal acknowledged order is queried using the existing COID. Require matching ID, symbol, side, IOC limit terms before settlement. There are at most six additional checks with default policy. A persistent or incompatible response keeps reservations and unresolved exposure. No resend. A resolved order still requires positive terminal fill evidence and distinct human EXIT approval.
- **Residual:** No extra BUY to reach a minimum. Reject a below-floor EXIT proposal, keep partial exposure and actual fills, and never call the result exact flat. On transport uncertainty preserve original COID and reservations. For a partial fill or ambiguous/unresolved order, stop the normal procedure and preserve the journal, result, terminal capture and original manifest. Record broker-reported held and sellable quantities, deferred fees and current order state only under a separate read-only authorization. No recovery order until the founder separately releases a documented, eligible recovery action with a fresh manual token. If recovery terms are unavailable, keep the incident open. D13 release must explicitly accept this residual scope.

## Founder-executable offline verification

In Windows PowerShell 5.1, use a separate worktree from the same Git checkout. GitHub fetch is the only network step. No broker credentials or broker commands.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $Pin = '5d4ef0412b2b25632d245c857d547330a2c29b4d'
    $Tree = '9c934fe97d833e36125294930e9db40c2c0c00bd'
    git fetch origin refs/heads/codex/ofc-017-first-contact
    if ($LASTEXITCODE -ne 0) { throw 'STOP: fetch failed' }
    $Verify = Join-Path $HOME ('Sentinel-OFC017-review-' + [guid]::NewGuid().ToString('N'))
    git worktree add --detach $Verify $Pin
    if ($LASTEXITCODE -ne 0) { throw 'STOP: worktree failed' }
    if ((git -C $Verify rev-parse HEAD) -ne $Pin -or
        (git -C $Verify rev-parse 'HEAD^{tree}') -ne $Tree -or
        (git -C $Verify status --porcelain)) { throw 'STOP: candidate pin or cleanliness mismatch' }
    Push-Location -LiteralPath (Join-Path $Verify 'harness')
    try {
        py -3.12 -B -m unittest discover -s tests_i -p test_ofc017_first_contact.py
        if ($LASTEXITCODE -ne 0) { throw 'STOP: targeted tests failed' }
        py -3.12 -B -m unittest discover -s tests_i
        if ($LASTEXITCODE -ne 0) { throw 'STOP: intraday tests failed' }
        py -3.12 -B -m unittest discover -s tests
        if ($LASTEXITCODE -ne 0) { throw 'STOP: legacy tests failed' }
    } finally { Pop-Location }
    'OFC-017A offline tests PASS'
}
```

Expected totals: **8 targeted**, **362 intraday (includes the 8)**, **214 frozen legacy**. Codex AUTHOR ran all three on Linux Python 3.12 successfully. Existing fixture ResourceWarnings appeared. Windows PowerShell wrapper was statically reviewed. Report exact commit and tree, commands, environment, counts and observed differences. GPT should distinguish inspected source, tests it runs, and these author results. Review in particular malformed acknowledgement paths, report canonicalization, recovery on restart and residual status. Independent disposition remains pending.

## Run 03 gating and limitations

1. Select and record Path B explicitly if authoritative terms remain unavailable. The candidate implements only Path B, with limit-times-quantity as the assumed cost basis. Venue floors, close-out exceptions, exit liquidity, fee rounding and timing remain unknown. A compliant proposal can still be rejected or partially filled. A future supported Path A differing from these inputs requires a reviewed update.
2. Obtain GPT independent acceptance of this exact candidate and Gemini's bounded review of the modeled floors and residual disposition. Preserve the prior state root and journals.
3. After separate founder D11R read-only release, use the existing private credential helper and receipt workflow on the candidate, adding `--minimum-profile OFC-014-B` to `sl_pt_001i.preflight check --live-read-only`. Require report PASS, private receipt, correct account, exact flatness and no open orders. Preserve manifest and report. **The old fixed 21-field exporter and old venue floor probe are not Run 03 tooling.** Stage D must explicitly whitelist the new profile fields and reconstruct the digest independently before written D2R. The fresh feasibility procedure must use the candidate model and unchanged metadata, and be reviewed before any run. A profile rejection is a stop, not a reason to substitute older tooling.
4. Renew separate D15R and closure evidence under the new digest, then separate current feasibility authorization and a second check before START. Require fresh adopted D11R, same account-bound root, approved residual recovery scope, exact clean candidate, separate written D13 release and displayed individual BUY and EXIT approvals. One attempt only under that release, no later entry after a positive BUY, no exploratory trade. Eligibility of any later recovery is a separate decision. Preserve Stage H evidence and request independent reconstruction.
5. Operational wrappers for the changed digest/export, repeat feasibility and attempt-specific release still need finalization against independently accepted inputs. These are concrete release blockers. No broker connectivity, policy adoption or order was performed in this assignment.

## Appendix A — complete baseline-to-candidate diff

```diff
diff --git a/harness/sl_pt_001i/lifecycle.py b/harness/sl_pt_001i/lifecycle.py
index 1bc5c55..b1b8f1b 100644
--- a/harness/sl_pt_001i/lifecycle.py
+++ b/harness/sl_pt_001i/lifecycle.py
@@ -62,7 +62,20 @@ class Policy:
                                      for k, v in self.__dict__.items()}))
 
 
-def freeze_policy_from_account(account_cash, account_equity, asset, research_capital=Fraction(3000), **overrides):
+CONSERVATIVE_PROFILE = "OFC-014-B"
+
+
+@dataclass(frozen=True)
+class FirstContactPolicy(Policy):
+    minimum_profile: str = CONSERVATIVE_PROFILE
+    buy_cost_floor: Fraction = Fraction("10.03")
+    exit_cost_floor: Fraction = Fraction("10.03")
+    adverse_bid_fraction: Fraction = Fraction("0.01")
+    cost_basis: str = "submitted limit times quantity (unverified venue assumption)"
+
+
+def freeze_policy_from_account(account_cash, account_equity, asset, research_capital=Fraction(3000),
+                               *, minimum_profile=None, **overrides):
     """Strike I-3 §5 [PROP]: research reference capital stays $3,000 for research; EXECUTION limits are derived from
     the VERIFIED paper account and frozen before any order:
       R7 = min($150, 5% of equity); R8 = min($300, 10% of equity); R12 gate = 90% of equity at freeze;
@@ -79,6 +92,10 @@ def freeze_policy_from_account(account_cash, account_equity, asset, research_cap
               qty_increment=Fraction(asset["min_trade_increment"]), price_increment=Fraction(asset["price_increment"]),
               frozen_from=f"verified account equity {S(eq)} and asset metadata")
     kw.update(overrides)
+    if minimum_profile == CONSERVATIVE_PROFILE:
+        return FirstContactPolicy(**kw)
+    if minimum_profile is not None:
+        raise ValueError("unknown minimum profile")
     return Policy(**kw)
 
 
@@ -147,12 +164,26 @@ def smallest_exitable_q(policy):
     return q
 
 
+def modeled_exit_minimum(quote, policy):
+    limit = floor_to(quote.bid * (1 - policy.adverse_bid_fraction), policy.price_increment)
+    if limit <= 0:
+        raise ValueError("stressed EXIT limit must be positive")
+    return ceil_to(max(policy.min_order_size, policy.exit_cost_floor / limit), policy.qty_increment)
+
+
+def first_contact_quantity(quote, buy_limit, policy):
+    exit_min = modeled_exit_minimum(quote, policy)
+    return ceil_to(max(policy.min_order_size, policy.buy_cost_floor / buy_limit,
+                       exit_min / (1 - policy.f_res)), policy.qty_increment)
+
+
 def propose_entry(mode, quote, bar_t_ns, now_ns, cash_available, policy, target_notional=None, reason="E0_ENTRY"):
     if mode not in MODES:
         raise ValueError(mode)
     L = marketable_limit(quote, "BUY", policy.price_increment)
     if mode == "OPERATIONAL_TEST" and target_notional is None:
-        q = smallest_exitable_q(policy)
+        q = (first_contact_quantity(quote, L, policy) if isinstance(policy, FirstContactPolicy)
+             else smallest_exitable_q(policy))
     else:
         budget = min(policy.max_buy_reservation, Fraction(cash_available),
                      Fraction(target_notional) if target_notional is not None else policy.max_buy_reservation)
@@ -546,6 +577,18 @@ class Engine:
         if p.q < pol.min_order_size: f.append("q below minimum (R10)")
         if p.q % pol.qty_increment != 0: f.append("q off increment (R10)")
         if p.L % pol.price_increment != 0: f.append("L off increment (R10)")
+        if isinstance(pol, FirstContactPolicy):
+            floor = pol.buy_cost_floor if p.side == "BUY" else pol.exit_cost_floor
+            if p.q * p.L < floor:
+                f.append("below adopted cost-basis floor")
+            if p.side == "BUY":
+                if quote.bid <= 0 or floor_to(quote.bid * (1 - pol.adverse_bid_fraction), pol.price_increment) <= 0:
+                    f.append("stressed EXIT limit invalid")
+                elif floor_to(p.q * (1 - pol.f_res), pol.qty_increment) < modeled_exit_minimum(quote, pol):
+                    f.append("modeled post-fee EXIT below adopted floor")
+                if any(r["body"]["side"] == "BUY" and Fraction(r["body"]["filled_qty"]) > 0
+                       for r in self.journal.of_type("TERMINAL")):
+                    f.append("first-contact BUY already filled")
         if p.side == "BUY":
             if not led.entry_permitted_position(pol.min_order_size, pol.qty_increment):
                 f.append(f"not flat before entry ({led.position_state(pol.min_order_size, pol.qty_increment)})")
@@ -643,7 +686,13 @@ class Engine:
         if kind == "UNCERTAIN":
             return self._ambiguous(coid, f"uncertain response: {str(resp)[:120]}")
         self.journal.append("ORDER_ACK", {"coid": coid, "status": resp["status"], "venue_id": resp["id"]})
-        self.settle(coid)
+        try:
+            self.settle(coid)
+        except BrokerReadError:
+            if not isinstance(self.policy, FirstContactPolicy):
+                raise
+            self.orders[coid]["state"] = "OPEN"
+            self.journal.append("ACK_READ_PENDING", {"coid": coid})
         return coid
 
     def _not_sent(self, coid, why):
@@ -722,6 +771,22 @@ class Engine:
     # ---------------- settlement (I1-G02)
     def settle(self, coid):
         o = self.broker.get_order_by_coid(coid)
+        if isinstance(self.policy, FirstContactPolicy):
+            anchor = self.continuity_anchors().get(coid)
+            req = self.orders[coid]["body"]
+            try:
+                matches = (o.get("_http") == 200 and o.get("client_order_id") == coid
+                           and bool(anchor) and o.get("id") == anchor
+                           and o.get("side") == req["side"] and o.get("type") == req["type"]
+                           and o.get("time_in_force") == req["time_in_force"]
+                           and o.get("symbol", "").replace("/", "") == "BTCUSD"
+                           and all(Fraction(o[k]) == Fraction(req[k]) for k in ("qty", "limit_price")))
+            except (AttributeError, KeyError, TypeError, ValueError, ZeroDivisionError):
+                matches = False
+            if not matches:
+                self.orders[coid]["state"] = "OPEN"
+                self.journal.append("ACK_READ_PENDING", {"coid": coid})
+                return "OPEN"
         if o.get("status") not in TERMINAL:
             self.orders[coid]["state"] = "OPEN"; return "OPEN"
         try:
@@ -857,5 +922,10 @@ class Engine:
                   "unresolved_exposure": "yes" if st in ("SELLABLE", "UNRESOLVED") else "no",
                   "reconciliation_failures": rec, "ambiguous": sorted(self.ambiguous),
                   "accounting_final": "no", "accounting_pending": "fee posting (end of day) and L-2 fee check"}
+        if isinstance(pol, FirstContactPolicy):
+            if fb > 0:
+                status["entries_permitted"] = "no"
+            if st == "DUST":
+                status["unresolved_exposure"] = "yes"
         self.journal.append("CLOSURE", status)
         return status
diff --git a/harness/sl_pt_001i/mode_a.py b/harness/sl_pt_001i/mode_a.py
index fdbc4cc..51c1f3e 100644
--- a/harness/sl_pt_001i/mode_a.py
+++ b/harness/sl_pt_001i/mode_a.py
@@ -14,7 +14,7 @@ a new folder outside the repository. No strategy-performance claim is made by ei
 import argparse, json, os, sys, time
 from fractions import Fraction
 
-from .lifecycle import Engine, freeze_policy_from_account, propose_entry, GovernanceRefusal, NS, S, identity_failures
+from .lifecycle import CONSERVATIVE_PROFILE, FirstContactPolicy, Engine, freeze_policy_from_account, propose_entry, GovernanceRefusal, NS, S, identity_failures
 from .broker import BrokerReadError
 from . import binding as BD
 from .ledger import Ledger
@@ -56,9 +56,17 @@ def load_policy(report_path, typed_digest, allow_fixture=False):
             why.append(f"pre-flight report older than {MAX_PREFLIGHT_AGE_S // 3600} h or undated: run D11 again (F06)")
     pol = None
     if not why:
-        pol = freeze_policy_from_account(d["account"]["cash"], d["account"]["equity"], d["asset"])
+        try:
+            pol = freeze_policy_from_account(d["account"]["cash"], d["account"]["equity"], d["asset"],
+                                             minimum_profile=(pp.get("fields") or {}).get("minimum_profile"))
+        except (ValueError, TypeError, KeyError, AttributeError):
+            raise SystemExit("refused: invalid recorded policy inputs") from None
         if pol.digest() != pp["digest"]:
             why.append("policy rebuilt from the recorded account/asset does not match the proposed digest")
+        if isinstance(pol, FirstContactPolicy) and pp.get("fields") != {
+            key: S(value) if isinstance(value, Fraction) else value for key, value in vars(pol).items()
+        }:
+            why.append("proposed fields differ from rebuilt first-contact policy")
     if why:
         raise SystemExit("refused: " + "; ".join(why))
     return pol, rep
@@ -220,6 +228,8 @@ def main(argv=None):
     pol, rep = load_policy(args.preflight_report, args.adopt_policy_digest, allow_fixture=bool(args.offline_fixture))
     if args.command == "run" and not (args.live and args.paper_orders_authorized):
         raise SystemExit("refused: run requires --live and --paper-orders-authorized (Founder decision D13)")
+    if args.command == "run" and not isinstance(pol, FirstContactPolicy):
+        raise SystemExit(f"refused: order-capable Mode A requires adopted {CONSERVATIVE_PROFILE} policy")
     now = time.time_ns()
     d = PRE._out_dir(args.journal_dir, f"mode_a_{args.command}", now)
     if args.offline_fixture:
diff --git a/harness/sl_pt_001i/operational.py b/harness/sl_pt_001i/operational.py
index ad01da9..18ab893 100644
--- a/harness/sl_pt_001i/operational.py
+++ b/harness/sl_pt_001i/operational.py
@@ -9,7 +9,8 @@ NO_ENTRY / ENTRY_UNRESOLVED / ROUND_TRIP_COMPLETED (exact flat) / ROUND_TRIP_EXE
 ROUND_TRIP_INCOMPLETE (I4-G03).
 """
 from fractions import Fraction
-from .lifecycle import propose_entry, propose_exit, GovernanceRefusal, NS
+from .broker import BrokerReadError
+from .lifecycle import FirstContactPolicy, propose_entry, propose_exit, GovernanceRefusal, NS
 
 
 def run_mode_a(engine, market, approve, hold_s=120, timeout_s=900, max_exit_attempts=10, query_wait_s=30,
@@ -19,7 +20,7 @@ def run_mode_a(engine, market, approve, hold_s=120, timeout_s=900, max_exit_atte
         raise GovernanceRefusal(["order authority SUSPENDED: run resume_authority() (authoritative reconciliation)"])
     pol, led, clk = engine.policy, engine.ledger, engine.clock
     start = clk(); log = []; filled = {"BUY": Fraction(0), "EXIT": Fraction(0)}
-    mos, inc = pol.min_order_size, pol.qty_increment
+    first_contact = isinstance(pol, FirstContactPolicy)
 
     def resolve_all():
         """AMBIGUOUS orders are queried by COID; absence evidence is reported, never acted on (reservation held until
@@ -31,6 +32,20 @@ def run_mode_a(engine, market, approve, hold_s=120, timeout_s=900, max_exit_atte
                     break
                 market.sleep(query_wait_s)
         for c, st in list(engine.orders.items()):
+            if first_contact:
+                for _ in range(pol.fill_verify_attempts):
+                    if st.get("state") not in ("OPEN", "SETTLING"):
+                        break
+                    market.sleep(fill_wait_s)
+                    try:
+                        result = engine.settle(c)
+                    except BrokerReadError:
+                        log.append(("ORDER_READ_PENDING", c[-8:]))
+                    else:
+                        log.append(("ACK_RECHECK", c[-8:], result))
+                if st.get("state") in ("OPEN", "SETTLING"):
+                    log.append(("ACK_RECHECK_EXHAUSTED", c[-8:], st["state"]))
+                continue
             while st.get("state") == "SETTLING":
                 market.sleep(fill_wait_s)
                 r = engine.settle(c); log.append(("FILL_VERIFY", c[-8:], r))
@@ -60,7 +75,7 @@ def run_mode_a(engine, market, approve, hold_s=120, timeout_s=900, max_exit_atte
             log.append(("BUY", "NO_PROPOSAL", f"{type(e).__name__}: {e}")); market.sleep(10); continue
         st = attempt(p)
         entered = filled["BUY"] > 0
-        if st is None and log and log[-1][1] == "DECLINED":
+        if first_contact or (st is None and log and log[-1][1] == "DECLINED"):
             break                                                     # a Founder decline ends the entry phase
     if entered:
         market.sleep(hold_s)
@@ -72,13 +87,22 @@ def run_mode_a(engine, market, approve, hold_s=120, timeout_s=900, max_exit_atte
                               "OPERATIONAL_EXIT")
         except Exception as e:                                        # data invalid: retry, exposure not abandoned
             log.append(("EXIT", "NO_PROPOSAL", f"{type(e).__name__}: {e}")); market.sleep(30); continue
+        if first_contact and px.q * px.L < pol.exit_cost_floor:
+            log.append(("EXIT", "RESIDUAL_BELOW_COST_FLOOR"))
+            break
         attempt(px)
+        if first_contact:
+            break
         if engine.exposure_state() == "SELLABLE":
             market.sleep(30)
     status = engine.closure()
     elapsed = (clk() - start) / NS
     end = status["exposure_state"]
-    if filled["BUY"] == 0 and end != "UNRESOLVED":
+    if first_contact and filled["BUY"] == 0 and filled["EXIT"] > 0:
+        disp = "RECOVERY_EXIT_RECONCILED" if end == "FLAT" and not status["reconciliation_failures"] else "RECOVERY_EXIT_INCOMPLETE"
+    elif first_contact and filled["BUY"] == 0 and end in ("DUST", "SELLABLE"):
+        disp = "ROUND_TRIP_INCOMPLETE"
+    elif filled["BUY"] == 0 and end != "UNRESOLVED":
         disp = "NO_ENTRY"
     elif filled["BUY"] == 0:
         disp = "ENTRY_UNRESOLVED"
diff --git a/harness/sl_pt_001i/preflight.py b/harness/sl_pt_001i/preflight.py
index 518223b..2cbf594 100644
--- a/harness/sl_pt_001i/preflight.py
+++ b/harness/sl_pt_001i/preflight.py
@@ -19,7 +19,8 @@ from sl_pt_001.exact import parse_rfc3339_ns
 
 from .transport import ReadOnlyTransport, fixture_factory, DATA_HOST, PoliteTransport
 from .broker import PAPER_HOST, btc_position
-from .lifecycle import freeze_policy_from_account, smallest_exitable_q, reservation_for, NS, S, identity_failures
+from .lifecycle import (CONSERVATIVE_PROFILE, Quote, first_contact_quantity, freeze_policy_from_account,
+                        identity_failures, marketable_limit, reservation_for, smallest_exitable_q, NS, S)
 from . import acquisition as AQ
 from . import radar as RD
 from .opportunity import population_record, observe_outcomes, ReplayFeed
@@ -91,7 +92,7 @@ def _order_row(o):
 
 
 # ------------------------------------------------------------------ check
-def run_check(t, now_ns, probe_coid=None, clock=None, attested=None, account_sink=None):
+def run_check(t, now_ns, probe_coid=None, clock=None, attested=None, account_sink=None, minimum_profile=None):
     probe_coid = probe_coid or "SL1I-PREFLIGHT-" + secrets.token_hex(8)
     checks, data = [], {}
 
@@ -167,14 +168,22 @@ def run_check(t, now_ns, probe_coid=None, clock=None, attested=None, account_sin
 
     proposed = None
     if acct and asset and not [c for c in checks if c["check"] in ("account", "asset BTC/USD metadata") and c["result"] != "PASS"]:
-        pol = freeze_policy_from_account(acct["cash"], acct["equity"], asset)
+        pol = freeze_policy_from_account(acct["cash"], acct["equity"], asset, minimum_profile=minimum_profile)
         q = smallest_exitable_q(pol)
         L = Fraction(str(qt["ask"])) if qt else None
+        if minimum_profile is not None and qt and 0 < qt["bid"] < qt["ask"]:
+            quote = Quote(Fraction(str(qt["bid"])), L, qt["t_ns"])
+            L = marketable_limit(quote, "BUY", pol.price_increment)
+            try:
+                q = first_contact_quantity(quote, L, pol)
+            except ValueError:
+                L = None
         R = reservation_for(q, L, pol) if L else None
         proposed = {"status": "PROPOSED - requires Founder adoption before any order", "digest": pol.digest(),
                     "fields": {k: (S(v) if isinstance(v, Fraction) else v) for k, v in pol.__dict__.items()},
                     "mode_a_q_btc": S(q), "mode_a_reservation_usd_at_ask": S(R) if R is not None else None}
-        chk("Mode A size fits proposed R7/R8", R is not None and R <= pol.max_buy_reservation and q * L <= pol.max_btc_notional,
+        chk("Mode A size fits proposed R7/R8", R is not None and R <= pol.max_buy_reservation and q * L <= pol.max_btc_notional
+            and (minimum_profile is None or (R <= Fraction(acct["cash"]) and Fraction(acct["equity"]) >= pol.equity_buy_gate)),
             {"reservation": S(R) if R is not None else None, "R7": S(pol.max_buy_reservation), "R8": S(pol.max_btc_notional)})
     # I8-G09: a PASS must not conceal missing execution-readiness evidence. Each item is reported, and any that is
     # absent is a required failure. (Freshness at execution time is enforced again by LiveMarket in Mode A.)
@@ -674,12 +683,15 @@ def main(argv=None):
     g.add_argument("--offline-fixture", metavar="FIXTURE.json")
     g.add_argument("--live-read-only", action="store_true", help="real GET requests (requires Founder authorization)")
     ap.add_argument("--out", required=True, help="artifact folder OUTSIDE the repository")
+    ap.add_argument("--minimum-profile", choices=(CONSERVATIVE_PROFILE,), help="check only; conditional Paper sizing model")
     args = ap.parse_args(argv)
+    if args.minimum_profile and args.command != "check":
+        ap.error("--minimum-profile requires check")
     t, now_ns, source, probe = build_transport(args)
     d = _out_dir(args.out, args.command, now_ns)
     if args.command == "check":
         sink = []
-        rep = run_check(t, now_ns, probe, clock=None if args.offline_fixture else time.time_ns, account_sink=sink)
+        rep = run_check(t, now_ns, probe, clock=None if args.offline_fixture else time.time_ns, account_sink=sink, minimum_profile=args.minimum_profile)
         rep["clock_skew"] = clock_skew(t.responses)
         rep["source"] = source
         sums = write_artifacts(d, {"preflight_report.json": rep})
diff --git a/harness/tests_i/test_ofc017_first_contact.py b/harness/tests_i/test_ofc017_first_contact.py
new file mode 100644
index 0000000..7a2deb2
--- /dev/null
+++ b/harness/tests_i/test_ofc017_first_contact.py
@@ -0,0 +1,180 @@
+"""Author tests for the opt-in, conditional OFC-014-B candidate."""
+import json
+from dataclasses import replace
+from fractions import Fraction as F
+from pathlib import Path
+import tempfile
+import unittest
+
+from sl_pt_001i import lifecycle as lc, mode_a, preflight
+from sl_pt_001i.operational import run_mode_a
+from sl_pt_001i.transport import ReadOnlyTransport, fixture_factory
+from preflight_fixture import build
+from test_i4_execution import CRED, fake_engine
+
+ASSET = {"min_order_size": "0.00001676", "min_trade_increment": "0.000000001",
+         "price_increment": "0.000000001"}
+
+
+def policy():
+    return lc.freeze_policy_from_account("3000", "3000", ASSET, minimum_profile=lc.CONSERVATIVE_PROFILE)
+
+
+def posts(venue):
+    return [r for r in venue.requests if r["method"] == "POST"]
+
+
+class FirstContact(unittest.TestCase):
+    def test_exact_minimum_and_previous_tick(self):
+        p = policy()
+        quote = lc.Quote(F(60000), F("60118.31"), 0)
+        q = lc.first_contact_quantity(quote, quote.ask, p)
+        self.assertEqual(q, F("0.000169280"))
+        self.assertEqual(lc.reservation_for(q, quote.ask, p), F("10.21"))
+        self.assertEqual(lc.floor_to(q * (1 - p.f_res), p.qty_increment), F("0.000168856"))
+        self.assertLess(lc.floor_to((q - p.qty_increment) * (1 - p.f_res), p.qty_increment),
+                        lc.modeled_exit_minimum(quote, p))
+
+    def test_preflight_builds_and_rebuilds_opt_in_digest(self):
+        fx = build()
+        account = fx["fixtures"]["paper-api.alpaca.markets/v2/account"]["json"]
+        for field in ("cash", "equity", "buying_power", "non_marginable_buying_power"):
+            account[field] = "3000"
+        t = ReadOnlyTransport(CRED, connection_factory=fixture_factory(fx["fixtures"], []))
+        report = preflight.run_check(t, int(fx["now_ns"]), fx["probe_coid"], minimum_profile=lc.CONSERVATIVE_PROFILE)
+        self.assertEqual(report["verdict"], "PREFLIGHT_PASS", report["failed"])
+        report["source"] = "OFFLINE_FIXTURE"
+        digest = report["proposed_policy"]["digest"]
+        with tempfile.TemporaryDirectory() as temp:
+            path = Path(temp) / "report.json"
+            path.write_text(json.dumps(report), encoding="utf-8")
+            self.assertIsInstance(mode_a.load_policy(path, digest, allow_fixture=True)[0], lc.FirstContactPolicy)
+            report["proposed_policy"]["fields"]["exit_cost_floor"] = "1"
+            path.write_text(json.dumps(report), encoding="utf-8")
+            with self.assertRaisesRegex(SystemExit, "proposed fields differ"):
+                mode_a.load_policy(path, digest, allow_fixture=True)
+
+    def venue(self):
+        engine, venue, _, _, _, market = fake_engine(cash="3000", bid="60000", ask="60118.31")
+        engine.policy = policy()
+        return engine, venue, market
+
+    def test_old_size_cannot_send(self):
+        engine, venue, market = self.venue()
+        p = lc.propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(), engine.clock(),
+                             engine.ledger.cash_available, engine.policy)
+        qty = F("0.000016803")
+        p = replace(p, q=qty, R=lc.reservation_for(qty, p.L, engine.policy))
+        engine.record_proposal(p)
+        a = engine.approve(p, p.approval_token)
+        with self.assertRaisesRegex(lc.GovernanceRefusal, "cost-basis"):
+            engine.execute(p, a, market.quote)
+        self.assertEqual(posts(venue), [])
+
+    def test_exit_cost_floor_has_exact_inclusive_boundary(self):
+        engine, _, market = self.venue()
+        q = F("0.0002")
+        p = lc.propose_exit("OPERATIONAL_TEST", market.quote(), market.bar_t(), engine.clock(), q, engine.policy,
+                            "OPERATIONAL_EXIT")
+        engine.ledger.btc = q
+        at = replace(p, L=engine.policy.exit_cost_floor / q)
+        below = replace(at, L=at.L - engine.policy.price_increment)
+        approval = type("Approval", (), {"deadline_ns": engine.clock() + lc.NS, "policy_digest": p.policy_digest})()
+        for candidate, fails in ((at, False), (below, True)):
+            reasons = engine._rule_failures(candidate, approval, market.quote(), engine.clock())
+            self.assertEqual("below adopted cost-basis floor" in reasons, fails)
+
+    def test_stale_and_exposure_limits_keep_post_count_zero(self):
+        for field, value, expected in (
+            ("max_buy_reservation", F(1), "per-BUY cap"),
+            ("max_btc_notional", F(1), "BTC notional cap"),
+            ("equity_buy_gate", F(3001), "equity below"),
+            ("daily_loss_stop", F(15), "daily loss stop"),
+            ("freshness_s", 1, "quote stale"),
+        ):
+            with self.subTest(field=field):
+                engine, venue, market = self.venue()
+                engine.policy = replace(engine.policy, **{field: value})
+                if field == "daily_loss_stop":
+                    engine.realized.append((engine.clock(), F(-15)))
+                p = lc.propose_entry("OPERATIONAL_TEST", market.quote(), market.bar_t(), engine.clock(),
+                                     engine.ledger.cash_available, engine.policy)
+                engine.record_proposal(p)
+                a = engine.approve(p, p.approval_token)
+                with self.assertRaisesRegex(lc.GovernanceRefusal, expected):
+                    engine.execute(p, a, market.quote)
+                self.assertEqual(posts(venue), [])
+
+    def test_nonterminal_ack_resolves_and_requires_separate_exit_approval(self):
+        engine, venue, market = self.venue()
+        original = venue.handle
+        pending = []
+
+        def handle(method, target, body):
+            code, row = original(method, target, body)
+            if method == "GET" and target.startswith("/v2/orders:") and code == 200 and row["side"] == "buy" and not pending:
+                pending.append(True)
+                return code, dict(row, status="accepted")
+            return code, row
+
+        venue.handle = handle
+        approvals = []
+
+        def approve(p):
+            approvals.append((p.side, p.approval_token))
+            return p.approval_token
+
+        result = run_mode_a(engine, market, approve, fill_wait_s=1)
+        self.assertEqual(result["milestone"], "ROUND_TRIP_COMPLETED", result)
+        self.assertTrue(any(row[0] == "ACK_RECHECK" for row in result["log"]))
+        self.assertEqual([side for side, _ in approvals], ["BUY", "EXIT"])
+        self.assertEqual(len({token for _, token in approvals}), 2)
+        self.assertEqual(len(posts(venue)), 2)
+        again = run_mode_a(engine, market, lambda p: p.approval_token)
+        self.assertEqual(again["milestone"], "NO_ENTRY")
+        self.assertEqual(len(posts(venue)), 2)
+
+    def test_persistent_ack_holds_reservation_without_resend(self):
+        engine, venue, market = self.venue()
+        original = venue.handle
+        reads = []
+
+        def handle(method, target, body):
+            code, row = original(method, target, body)
+            if method == "GET" and target.startswith("/v2/orders:") and code == 200:
+                reads.append(target)
+                return code, dict(row, status="accepted")
+            return code, row
+
+        venue.handle = handle
+        result = run_mode_a(engine, market, lambda p: p.approval_token, fill_wait_s=1)
+        self.assertEqual(result["milestone"], "ENTRY_UNRESOLVED")
+        self.assertEqual(len(reads), 1 + engine.policy.fill_verify_attempts)
+        self.assertEqual(len(set(reads)), 1)
+        self.assertEqual(len(posts(venue)), 1)
+        self.assertTrue(engine.ledger.open_reservations())
+
+    def test_partial_buy_or_exit_never_claims_flatness(self):
+        for side in ("buy", "sell"):
+            with self.subTest(side=side):
+                engine, venue, market = self.venue()
+                original = venue._submit
+
+                def submit(body):
+                    code, order = original(body)
+                    if body["side"] == side:
+                        qty = lc.floor_to(F(order["qty"]) / 2, engine.policy.qty_increment)
+                        remainder = F(order["qty"]) - qty
+                        cash = remainder * F(order["limit_price"])
+                        venue.btc += -remainder if side == "buy" else remainder
+                        venue.cash += cash if side == "buy" else -cash
+                        order.update(filled_qty=lc.S(qty), status="canceled")
+                        venue.fills[-1].update(qty=lc.S(qty), cum_qty=lc.S(qty))
+                    return code, order
+
+                venue._submit = submit
+                result = run_mode_a(engine, market, lambda p: p.approval_token, fill_wait_s=1)
+                self.assertEqual(result["milestone"], "ROUND_TRIP_INCOMPLETE", result)
+                self.assertEqual(result["closure"]["operationally_closed"], "no")
+                self.assertGreater(venue.btc, 0)
+                self.assertEqual(len(posts(venue)), 1 if side == "buy" else 2)
```

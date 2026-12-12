"""FD-102 offline P2.1 policy, observation, and first-contact execution path."""
from dataclasses import dataclass, replace
from fractions import Fraction
import json
import re

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from sl_pt_001.exact import floor_to
from .broker import StubBroker
from .lifecycle import (
    CONSERVATIVE_PROFILE, Engine, GovernanceRefusal, HeadroomPolicy, NS, S,
    freeze_policy_from_account, propose_entry, propose_exit,
)
from .operational import run_mode_a

SCHEMA = "OFC-102-P2.1"
OBS_SCHEMA = SCHEMA + "/asset"
from . import paper_pair as pair
CAP = Fraction("0.000050")
DECIMAL = re.compile(r"[0-9]+(?:\.[0-9]+)?")
ASSET_FLAGS = {"symbol": "BTC/USD", "class": "crypto", "status": "active",
               "tradable": True, "fractionable": True}


EQUITY_FLOOR = Fraction(2700)   # FD-MVA-001-POLICY 1: no re-adoption may lower the R12 entry floor


@dataclass(frozen=True)
class EnvelopePolicy(HeadroomPolicy):
    """The inherited minimum is the entry bound, never live metadata."""
    min_order_size: Fraction = CAP
    asset_id: str = ""
    max_order_size: str = ""
    proposal_bid_headroom_bps: int = 20
    schema: str = SCHEMA
    metadata_age_s: int = 15
    metadata_timeout_s: int = 4
    exit_excursion: str = "yes"
    strict_exit_grid_steps: int = 1
    lower_predicate: str = "positive"
    entry_inventory: str = "reconciled_exact_zero"

    def __post_init__(self):
        super().__post_init__()
        pair.pair(self.symbol, self.asset_id)
        if self.max_order_size and (not self.asset_id or _amount(self.max_order_size) <= 0):
            raise ValueError("invalid asset maximum")
        if self.min_order_size <= 0:
            raise ValueError("invalid asset minimum")
        if (self.min_order_size, self.proposal_bid_headroom_bps, self.schema,
            self.metadata_age_s, self.metadata_timeout_s, self.exit_excursion,
            self.strict_exit_grid_steps, self.lower_predicate, self.entry_inventory) != (
                CAP if self.symbol == pair.BTC else self.min_order_size, 20, SCHEMA, 15, 4, "yes", 1, "positive", "reconciled_exact_zero"):
            raise ValueError("different from adopted FD-102A parameters")

    @property
    def modeled_quantity_floor(self):
        return floor_to(self.min_order_size, self.qty_increment) + self.qty_increment

    def fields(self):
        fields = {k: S(v) if isinstance(v, Fraction) else str(v) for k, v in vars(self).items()}
        fields["entry_minimum_upper"] = fields.pop("min_order_size")
        if not self.asset_id:
            fields.pop("asset_id")
        if not self.max_order_size:
            fields.pop("max_order_size")
        return fields


    def digest(self):
        return sha256_hex(jcs_bytes(self.fields()))


def _amount(value):
    if not isinstance(value, str) or not DECIMAL.fullmatch(value) or Fraction(value) <= 0:
        raise ValueError("positive decimal asset field required")
    return Fraction(value)


def normalize_asset(raw, policy=None, *, symbol=pair.BTC, asset_id=""):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate asset field")
        return result

    if policy:
        symbol, asset_id = policy.symbol, policy.asset_id
    pair.pair(symbol, asset_id)
    flags = dict(ASSET_FLAGS, symbol=symbol)
    if asset_id:
        flags["id"] = asset_id
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict) or any(type(data.get(k)) is not type(v) or data[k] != v
                                         for k, v in flags.items()):
        raise ValueError("wrong selected asset or eligibility")
    fields = dict(flags, tradable="yes", fractionable="yes")
    for key in ("min_order_size", "min_trade_increment", "price_increment"):
        fields[key] = S(_amount(data.get(key)))
    if asset_id and data.get("max_order_size") is not None:
        fields["max_order_size"] = S(_amount(data["max_order_size"]))
    if policy and fields.get("max_order_size","") != policy.max_order_size:
        raise ValueError("selected maximum changed")
    if policy and (Fraction(fields["min_trade_increment"]) != policy.qty_increment
                   or Fraction(fields["price_increment"]) != policy.price_increment):
        raise ValueError("asset increments changed")
    if policy and asset_id and symbol != pair.BTC and Fraction(fields["min_order_size"]) != policy.min_order_size:
        raise ValueError("selected minimum changed")
    return fields


def freeze(account_cash, account_equity, raw_asset, *, symbol=pair.BTC, asset_id=""):
    """Offline feasibility policy route. Keep equity-derived fields exact."""
    asset = normalize_asset(raw_asset, symbol=symbol, asset_id=asset_id)
    upper = CAP if symbol == pair.BTC else Fraction(asset["min_order_size"])
    if Fraction(asset["min_order_size"]) > upper:
        raise ValueError("BUY metadata outside founder envelope")
    base = freeze_policy_from_account(account_cash, account_equity, asset,
                                     minimum_profile=CONSERVATIVE_PROFILE, proposal_bid_headroom_bps=20,
                                     min_order_size=upper, symbol=symbol,
                                     equity_buy_gate=max(EQUITY_FLOOR, Fraction(account_equity) * Fraction(9, 10)))
    values = vars(base).copy()
    if asset_id:
        values["max_buy_reservation"] = min(Fraction(15), base.max_buy_reservation)
    return EnvelopePolicy(**values, asset_id=asset_id, max_order_size=asset.get("max_order_size",""))


class OfflineEnvelopeEngine(Engine):
    """Exercise the real P2 authorization/send path with a synthetic broker only.

    fetch(deadline_mono_ns) returns immutable raw bytes for the bound fixture.
    The fixture runner enforces post-return deadline checks. A future real
    adapter must also enforce a cancellable total I/O deadline.
    """

    BROKERS = (StubBroker,)          # FD-C-1 seam: exact-type admission; only p21_paper overrides it, with one type
    OBS_SOURCE = "STUB_BROKER"

    def __init__(self, ledger, journal, broker, policy, market, *, fetch, monotonic, binding):
        if type(broker) not in self.BROKERS or type(policy) is not EnvelopePolicy:
            raise GovernanceRefusal(["P2.1 candidate requires a synthetic fixture"])
        if not re.fullmatch(r"[a-f0-9]{64}", binding):
            raise ValueError("fixture binding commitment required")
        self.market, self.fetch, self.monotonic, self.binding = market, fetch, monotonic, binding
        self.raw_assets, self.observations = {}, {}
        self.send_observation = self.latest_observation = self.classification_quote = self.checked_bar = None
        super().__init__(ledger, journal, broker, policy, market.clock, market.bar_t)
        journal.append("P21_POLICY", {"policy": policy.fields(), "policy_digest": policy.digest(),
                                     "fixture_binding": binding})

    def resume_authority(self):
        super().resume_authority()
        self.journal.append("P21_BASELINE", {"cash": S(self.ledger.cash), "btc": S(self.ledger.held_btc),
                                            "policy_digest": self.policy.digest()})

    def _read_asset(self, deadline, evidence):
        return self.fetch(deadline)

    def _attach_provenance(self, observation, evidence, raw):
        pass

    def observe(self, stage, side, approval_deadline_ns=None, *, proposal_id=""):
        utc_start, mono_start = self.clock(), self.monotonic()
        budget = self.policy.metadata_timeout_s * NS
        approval_stop = None
        if approval_deadline_ns is not None:
            remaining = approval_deadline_ns - utc_start
            budget = min(budget, remaining)
            approval_stop = mono_start + remaining
        deadline = mono_start + budget
        timing = {"start_utc_ns": str(utc_start), "start_mono_ns": str(mono_start),
                  "deadline_mono_ns": str(deadline), "approval_deadline_ns": str(approval_deadline_ns or 0),
                  "configured_timeout_ns": str(self.policy.metadata_timeout_s * NS)}
        evidence = {"stage": stage, "side": side, **timing, "policy_digest": self.policy.digest()}
        if approval_stop is not None:
            evidence["approval_stop_mono_ns"] = str(max(0, approval_stop))
        if proposal_id:
            evidence["proposal_id"] = proposal_id
        self.latest_observation = None
        self.classification_quote = None
        try:
            if budget <= 0:
                raise ValueError("metadata request has no authorization budget")
            raw = self._read_asset(deadline, evidence)
            utc, mono = self.clock(), self.monotonic()
            evidence.update(received_utc_ns=str(utc), received_mono_ns=str(mono))
            if type(raw) is not bytes:
                raise ValueError("immutable asset bytes required")
            raw_digest = sha256_hex(raw)
            self.raw_assets[raw_digest] = raw
            evidence["raw_sha256"] = raw_digest
            if (utc < utc_start or not mono_start <= mono < deadline
                    or (approval_deadline_ns is not None and utc > approval_deadline_ns)):
                raise ValueError("metadata response missed deadline or clock moved backwards")
            fields = normalize_asset(raw, self.policy)
            observation = {"schema": OBS_SCHEMA, "source": self.OBS_SOURCE, "endpoint": pair.endpoint(self.policy.symbol),
                           "fields": fields, "raw_sha256": raw_digest, "received_utc_ns": str(utc),
                           "fixture_binding": self.binding, "journal_seq": str(len(self.journal.records))}
            self._attach_provenance(observation, evidence, raw)
            digest = sha256_hex(jcs_bytes(observation))
            evidence.update(observation=observation, observation_digest=digest)
            self.observations[digest] = evidence
            if side == "BUY" and Fraction(fields["min_order_size"]) > self.policy.min_order_size:
                raise ValueError("BUY metadata outside founder envelope")
        except (ValueError, OSError, TypeError) as exc:
            evidence["failure"] = str(exc)
            self.journal.append("P21_METADATA_REFUSED", evidence)
            raise GovernanceRefusal([str(exc)]) from None
        self.journal.append("P21_METADATA", evidence)
        self.latest_observation = evidence
        return evidence

    def _age_failure(self, evidence, *, approval=False, snapshot=None):
        tick = self.monotonic() if snapshot is None else snapshot[1]
        if approval and "approval_stop_mono_ns" in evidence and tick > int(evidence["approval_stop_mono_ns"]):
            return ["monotonic authorization deadline elapsed"]
        mono = tick - int(evidence.get("fresh_mono_ns", evidence["received_mono_ns"]))
        utc = (self.clock() if snapshot is None else snapshot[0]) - int(evidence.get("fresh_utc_ns", evidence["received_utc_ns"]))
        if not (0 <= mono <= self.policy.metadata_age_s * NS and 0 <= utc <= self.policy.metadata_age_s * NS):
            return ["asset metadata stale or clock moved backwards"]
        return []

    def _minimum(self, evidence):
        return Fraction(evidence["observation"]["fields"]["min_order_size"])

    def check_feasibility(self, stage, account_cash, account_equity):
        if stage not in ("D11R", "STEP_F", "PRE_START"):
            raise ValueError("unsupported offline feasibility stage")
        obs = self.observe(stage, "BUY")
        observed_policy = freeze(account_cash, account_equity, self.raw_assets[obs["raw_sha256"]],
                                 symbol=self.policy.symbol, asset_id=self.policy.asset_id)
        if observed_policy.fields() != self.policy.fields():
            raise GovernanceRefusal(["exact adopted policy fields changed"])
        quote = self.market.quote()
        if quote.symbol != self.policy.symbol:
            raise GovernanceRefusal(["wrong quote symbol"])
        bar = self.market.bar_t()
        now = self.clock()
        errors = self._age_failure(obs)
        if not 0 < quote.bid < quote.ask or not 0 <= now - quote.t_ns <= self.policy.freshness_s * NS:
            errors.append("feasibility quote invalid or stale")
        if errors:
            raise GovernanceRefusal(errors)
        p = propose_entry("OPERATIONAL_TEST", quote, bar, now, Fraction(account_cash), self.policy)
        if self.policy.max_order_size and p.q > Fraction(self.policy.max_order_size):
            raise GovernanceRefusal(["quantity exceeds selected asset maximum"])
        if (p.R > min(Fraction(account_cash), self.policy.max_buy_reservation)
                or p.q * p.L > self.policy.max_btc_notional
                or Fraction(account_equity) < self.policy.equity_buy_gate):
            raise GovernanceRefusal(["feasibility cash or R7/R8/R12 failure"])
        self.journal.append("P21_FEASIBILITY", dict(p.body(), stage=stage,
                            observation_digest=obs["observation_digest"], account_cash=S(account_cash),
                            account_equity=S(account_equity)))
        return p

    def _proposal(self, side):
        obs = self.observe("proposal", side)
        quote = self.market.quote()
        if quote.symbol != self.policy.symbol:
            raise GovernanceRefusal(["wrong quote symbol"])
        bar = self.market.bar_t()
        now = self.clock()
        failures = self._age_failure(obs)
        if not 0 <= now - quote.t_ns <= self.policy.freshness_s * NS:
            failures.append("proposal quote stale (R4)")
        if not 0 < quote.bid < quote.ask:
            failures.append("proposal quote invalid")
        self._remember_quote(quote)
        p = (propose_entry("OPERATIONAL_TEST", quote, bar, now, self.ledger.cash_available, self.policy)
             if side == "BUY" else
             propose_exit("OPERATIONAL_TEST", quote, bar, now, self.ledger.btc_available,
                          self.policy, "OPERATIONAL_EXIT"))
        if side == "BUY":
            if p.R > min(self.ledger.cash_available, self.policy.max_buy_reservation):
                failures.append("proposal reservation exceeds cash or R7")
            if p.q * p.L > self.policy.max_btc_notional:
                failures.append("proposal notional exceeds R8")
        elif p.q <= 0 or p.q < self._minimum(obs) or p.q * p.L < self.policy.exit_cost_floor:
            failures.append("settled position below live EXIT floor")
        if failures:
            self.journal.append("P21_PROPOSAL_REFUSED", dict(obs, failures=failures, proposal=p.body()))
            raise GovernanceRefusal(failures)
        return replace(p, observation_digest=obs["observation_digest"],
                       metadata_excursion="yes" if self._minimum(obs) > self.policy.min_order_size else "no")

    def _send_metadata(self, p, a):
        self.send_observation = None
        proposal_obs = self.observations.get(p.observation_digest)
        if not proposal_obs or proposal_obs["side"] != p.side:
            raise GovernanceRefusal(["proposal observation not bound"])
        self.send_observation = self.observe("send", p.side, a.deadline_ns, proposal_id=p.proposal_id)
        return self._metadata_evidence(p)

    def _metadata_evidence(self, p):
        obs = self.send_observation
        return {"proposal_observation_digest": p.observation_digest,
                "send_observation_digest": obs["observation_digest"] if obs else "UNAVAILABLE",
                "metadata_excursion": "yes" if obs and self._minimum(obs) > self.policy.min_order_size else "no",
                "checked_bar_ns": str(self.checked_bar) if self.checked_bar is not None else "UNAVAILABLE"}

    def _metadata_failures(self):
        return self._age_failure(self.send_observation, approval=True) if self.send_observation else ["send metadata unavailable"]

    def _send_gate_evidence(self):
        return {"send_observation_digest": self.send_observation["observation_digest"],
                "gate_mono_ns": str(self.monotonic())}

    def _record_checked_bar(self, bar):
        self.checked_bar = bar

    def _runtime_minimum(self):
        return self._minimum(self.send_observation)

    def _remember_quote(self, quote):
        self.classification_quote = quote

    def _rule_failures(self, p, a, quote, now):
        self._remember_quote(quote)
        return super()._rule_failures(p, a, quote, now)

    def _p21_offline(self):
        return not self.recovery and type(self.broker) is StubBroker

    def execute(self, p, a, quote_source):
        self.send_observation = self.checked_bar = None
        return super().execute(p, a, quote_source)

    def _inventory_pending(self):
        return bool(self.ambiguous or self.ledger.open_reservations() or self.ledger.halted)

    def exit_candidate(self):
        return floor_to(self.ledger.btc_available, self.policy.qty_increment) > 0 and not self._inventory_pending()

    def _current_reconciliation(self):
        for row in reversed(self.journal.records[self.invocation_start:]):
            if row["type"] == "RECONCILE":
                return row
            if row["type"] in ("SEND_INTENT", "FILL", "TERMINAL", "AMBIGUOUS", "STATE_DRIFT_SINCE_LAST_RECONCILE"):
                break
        return None

    def _subgrid_proof(self, rec, obs):
        if not (rec and obs and rec["body"]["ok"] == "yes" and not self._inventory_pending()):
            return {}
        held = self.ledger.held_btc
        fields = obs["observation"]["fields"]
        if (0 < held < self.policy.qty_increment and self.ledger.btc_available == held
                and Fraction(rec["body"]["ledger"]["held_btc"]) == held
                and Fraction(fields["min_trade_increment"]) == self.policy.qty_increment):
            return {"reconcile_seq": rec["seq"], "grid_observation_digest": obs["observation_digest"],
                    "quantity_increment": S(self.policy.qty_increment)}
        return {}

    def residual_state(self, snapshot=None):
        rec = self._current_reconciliation()
        if self._inventory_pending() or (rec and rec["body"]["ok"] != "yes"):
            return "INVENTORY_UNRESOLVED"
        if self.ledger.held_btc == 0:
            return "EXACT_ZERO"
        obs = self.latest_observation
        q = floor_to(self.ledger.btc_available, self.policy.qty_increment)
        if q == 0:
            if not rec or Fraction(rec["body"]["ledger"]["held_btc"]) != self.ledger.held_btc:
                return "INVENTORY_UNRESOLVED"
            return "BELOW_QUANTITY_FLOOR" if self._subgrid_proof(rec, obs) else "METADATA_UNRESOLVED"
        if not obs or obs["side"] != "EXIT" or self._age_failure(obs, snapshot=snapshot):
            return "METADATA_UNRESOLVED"
        if q < self._minimum(obs):
            return "BELOW_QUANTITY_FLOOR"
        quote = self.classification_quote
        if (not quote or not 0 < quote.bid < quote.ask
                or not 0 <= (self.clock() if snapshot is None else snapshot[0]) - quote.t_ns <= self.policy.freshness_s * NS):
            return "QUOTE_UNRESOLVED"
        limit = floor_to(quote.bid, self.policy.price_increment)
        return "ELIGIBLE_RESIDUAL" if q * limit >= self.policy.exit_cost_floor else "BELOW_NOTIONAL_FLOOR"

    def position_state(self):
        return self._position_from_residual(self.residual_state())

    @staticmethod
    def _position_from_residual(state):
        return {"EXACT_ZERO": "FLAT", "ELIGIBLE_RESIDUAL": "SELLABLE",
                "BELOW_QUANTITY_FLOOR": "DUST"}.get(state, "UNRESOLVED")

    def sellable_quantity(self):
        return self._sellable_from_residual(self.residual_state())

    def _sellable_from_residual(self, state):
        if state == "ELIGIBLE_RESIDUAL":
            return S(floor_to(self.ledger.btc_available, self.policy.qty_increment))
        return "0" if state in ("EXACT_ZERO", "BELOW_QUANTITY_FLOOR", "BELOW_NOTIONAL_FLOOR") else "UNKNOWN"

    def closure(self):
        rec = self.reconcile()
        snapshot = (self.clock(), self.monotonic())
        state = self.residual_state(snapshot)
        position = self._position_from_residual(state)
        result = self._record_closure(rec, position, position, self._sellable_from_residual(state))
        quote = self.classification_quote
        quote_evidence = {"quote": {"bid": S(quote.bid), "ask": S(quote.ask), "t_ns": str(quote.t_ns)}} if quote else {}
        self.journal.append("P21_RESIDUAL", {"state": state,
                            "checked_utc_ns": str(snapshot[0]), "checked_mono_ns": str(snapshot[1]),
                            **quote_evidence,
                            "held_btc": S(self.ledger.held_btc), "policy_digest": self.policy.digest(),
                            "observation_digest": (self.latest_observation or {}).get("observation_digest", "UNAVAILABLE"),
                            **self._subgrid_proof(self._current_reconciliation(), self.latest_observation)})
        return dict(result, p21_residual_state=state)

    def run(self, approve, **timing):
        if self.recovery:
            raise GovernanceRefusal(["P2.1 recovery is outside this candidate"])
        return run_mode_a(self, self.market, approve, proposal_factory=self._proposal, **timing)

"""OFC-113 offline F-3 integration. No URL, credential or order transport constructor."""
from fractions import Fraction
from types import SimpleNamespace

from . import binding, f3_provenance as prov
from .lifecycle import S
from .p21 import OfflineEnvelopeEngine, normalize_asset

KIND = "P21_F3_FIXTURE_V1"


class AssetReplay:
    """In-memory asset endpoint. Faults and transport time are fixture inputs."""
    def __init__(self, sample, clock, monotonic):
        self.sample, self.clock, self.monotonic = sample, clock, monotonic
        self.calls = 0

    def get(self, stop):
        self.calls += 1
        utc, mono = self.clock(), self.monotonic()
        raw = self.sample(stop)
        return SimpleNamespace(body=raw, status=200, peer=("127.0.0.1", 443),
                               tls_version="TLSv1.2", tls_leaf_sha256="0" * 64, headers={},
                               timings=dict(start_utc_ns=utc, start_mono_ns=mono, stop_mono_ns=stop,
                                            received_utc_ns=self.clock(), received_mono_ns=self.monotonic()))


class F3FixtureEngine(OfflineEnvelopeEngine):
    ADAPTERS = (AssetReplay,)                 # FD-A-1: the operational subclass admits only the sealed adapter
    PROV, F3_TAG, F3_KIND, OBS_KEY = prov, "F3_FIXTURE", KIND, "f3_fixture"    # FD-C-1 seam: labels only

    def __init__(self, *args, adapter, binding_check, d11r=False, execution_fixture=False, provenance_dir=None,
                 **kwargs):
        if type(adapter) not in self.ADAPTERS:
            raise ValueError("F-3 adapter not admitted for this engine")
        super().__init__(*args, fetch=None, binding="0" * 64, **kwargs)
        self.adapter, self.binding_check = adapter, binding_check
        self.d11r, self.execution_fixture = d11r is True, execution_fixture is True
        self.renewed = False
        self._receipt = None
        self._fees = {}
        self.private_provenance = {}          # OFC-115 N-1: private records never enter the journal
        self.provenance_dir = provenance_dir  # FD-A-1 A3: optional persistence under the private state root
        self.journal.append(self.F3_TAG, {"kind": self.F3_KIND})

    def _binding_ok(self):
        try:
            if self._receipt is not None:
                binding.check_renewal_binding(*self._receipt)
            return self.binding_check() is True
        except (binding.BindingRefused, OSError, ValueError):
            return False

    def _read_asset(self, deadline, evidence):
        allowed = self.d11r if evidence["stage"] == "D11R" else self.execution_fixture and self.renewed
        if not allowed:
            raise ValueError("fixture stage authorization absent")
        if not self._binding_ok():
            raise ValueError("fixture binding refused")
        self.response = self.adapter.get(deadline)
        return self.response.body

    def _attach_provenance(self, observation, evidence, raw):
        record = self.PROV.provenance_record(self.response, stage=evidence["stage"], side=evidence["side"],
                    proposal_id=evidence.get("proposal_id"), engine_call_mono_ns=evidence["start_mono_ns"],
                    approval_stop_mono_ns=evidence.get("approval_stop_mono_ns"),
                    approval_deadline_utc_ns=evidence["approval_deadline_ns"],
                    engine_received_mono_ns=evidence["received_mono_ns"], engine_received_utc_ns=evidence["received_utc_ns"],
                    binding_verified=True, policy_digest=evidence["policy_digest"],
                    **({"symbol": self.policy.symbol} if self.policy.asset_id else {}))
        public, _ = self.PROV.public_observation(record, observation["fields"], observation["journal_seq"])
        self.private_provenance[public["provenance_sha256"]] = record
        if self.provenance_dir is not None:
            from sl_pt_001.evidence import jcs_bytes
            path, data = self.provenance_dir / (public["provenance_sha256"] + ".json"), jcs_bytes(record)
            if path.exists() and path.read_bytes() != data:
                raise ValueError("private provenance collision")
            path.write_bytes(data)
        observation[self.OBS_KEY] = {"kind": self.F3_KIND, "public": public}
        evidence.update(fresh_utc_ns=record["start_utc_ns"], fresh_mono_ns=record["start_mono_ns"])

    def renew(self, home, prior_report, account_id, directory, cash, equity):
        from .p21_stage_d import export_stage_d
        self.renewed = False
        binding.check_renewal_binding(home, prior_report, account_id)
        self.check_feasibility("D11R", cash, equity)
        report = export_stage_d(self.journal, self.raw_assets, directory, f3=True,
                                provenance=self.private_provenance)
        binding.check_renewal_binding(home, prior_report, account_id)
        binding.record_d11_receipt(home, report, account_id)
        self._receipt = (home, report, account_id)
        self.renewed = True
        return report

    def _remember_quote(self, quote):
        super()._remember_quote(quote)
        self.journal.append("F3_QUOTE", {"symbol": quote.symbol, "bid": S(quote.bid), "ask": S(quote.ask), "t_ns": str(quote.t_ns)})

    def _metadata_failures(self):
        failures = super()._metadata_failures()
        bound = self._binding_ok()
        self.journal.append("F3_SEND_BINDING", {"verified": "yes" if bound else "no"})
        if not bound:
            failures.append("fixture binding refused before send")
        return failures

    def _fee_evidence_failures(self, fills, coid):
        fees = {}
        for row in fills:
            if not isinstance(row, dict) or row.get("client_order_id") != coid:
                continue
            try:
                pair = (Fraction(str(row["fee_usd"])), Fraction(str(row["fee_btc"])))
                if (min(pair) < 0 or fees.setdefault(row["id"], pair) != pair
                        or self._fees.get((coid, row["id"]), pair) != pair):
                    raise ValueError()
            except (TypeError, KeyError, ValueError, ZeroDivisionError):
                return ["missing or contradictory fixture fee evidence"]
        for fid, (usd, btc) in fees.items():
            self._fees[coid, fid] = (usd, btc)
            self.journal.append("F3_FEE", {"coid": coid, "fill_id": fid, "fee_usd": str(usd), "fee_btc": str(btc)})
        return []


def verify_observation(body, raw, seq, auths, provenance):
    item = body["observation"]
    f3 = item["f3_fixture"]
    if set(f3) != {"kind", "public"} or f3["kind"] != KIND:
        raise ValueError("wrong F-3 fixture kind or private record in journal")
    record = provenance.get(f3["public"]["provenance_sha256"])
    if record is None:
        raise ValueError("private F-3 provenance missing")
    expected = {k: body.get(k, "") for k in ("stage", "side", "policy_digest", "proposal_id")}
    prov.verify_pair(f3["public"], record, raw, normalize=normalize_asset, journal_seq=seq, expect=expected)
    if int(record["start_utc_ns"]) < int(body["start_utc_ns"]):
        raise ValueError("transport start precedes engine call")
    if body["stage"] == "send":
        matching = [a for a in auths.values() if a["proposal_id"] == body["proposal_id"]
                    and a["deadline_ns"] == body["approval_deadline_ns"]]
        if len(matching) != 1:
            raise ValueError("F-3 missing independent authorization deadline")
    for private, journal in (("engine_call_mono_ns", "start_mono_ns"), ("stop_mono_ns", "deadline_mono_ns"),
            ("engine_received_mono_ns", "received_mono_ns"), ("engine_received_utc_ns", "received_utc_ns"),
            ("approval_deadline_utc_ns", "approval_deadline_ns"), ("approval_stop_mono_ns", "approval_stop_mono_ns"),
            ("start_utc_ns", "fresh_utc_ns"), ("start_mono_ns", "fresh_mono_ns")):
        if record[private] != body.get(journal, "0"):
            raise ValueError("F-3 timing differs from journal")

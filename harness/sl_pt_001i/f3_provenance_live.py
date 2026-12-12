"""OFC-110 F-3 operational observation provenance schema v2 (Claude; AUTHOR-GENERATED specification code).
Supersedes OFC-109 v1 (3c3e7d3).

v2 corrections
  * Codex OFC-110 S-2: engine time and transport time are distinct fields. The engine's clipped budget is
    reconstructed exactly: stop = min(engine_call + configured_timeout, approval_stop) (approval_stop 0 = none),
    and engine_call <= transport start <= transport received <= engine received < stop.
  * Codex OFC-110 S-8: TLS version must be in the allowlist ({TLSv1.2, TLSv1.3} by default; {TLSv1.3} when
    FD-F3-5 selects 1.3-only), not a "TLSv1." prefix. verify_pair re-derives public fields from the raw body,
    checks the endpoint, binds journal_seq to the journal row and checks stage/side/proposal/policy against
    the caller's expectation.
  * Claude self-correction C-F3-1: v1 placed the HMAC account commitment ("account_binding") in the journaled
    observation and in the private record. FD-2 confines that commitment to the OS-protected local registry and
    EAR-0022 forbids persisted account identifiers including hashed forms. v2 records only the outcome of the
    live binding verifier ("binding_verified": "yes"); no commitment is persisted in either record.

Two records per metadata observation:
  PRIVATE provenance record (private bundle only; never published) -> provenance_sha256
  JOURNALED observation (P21_METADATA.observation; digest = observation_digest), carries provenance_sha256.
Metadata age (design rule D-F3-6): measure freshness from the transport start (start_utc_ns / start_mono_ns),
the earliest instant the venue could have produced the body; this is stricter than the engine's post-return time.
"""
import hashlib
import json
import re

PROV_SCHEMA = "OFC-102-P2.1/asset-provenance-v2"
OBS_SCHEMA = "OFC-102-P2.1/asset-operational-v2"
SOURCE = "ALPACA_PAPER"
HOST = "paper-api.alpaca.markets"
from .paper_pair import endpoint
ENDPOINT = "/v2/assets/BTC%2FUSD"
KEPT_HEADERS = ("content-type", "date", "x-request-id")
TLS_ALLOWED = {"TLSv1.2": ("TLSv1.2", "TLSv1.3"), "TLSv1.3": ("TLSv1.3",)}
CONFIGURED_TIMEOUT_NS = 4 * 10**9
STAGES = ("D11R", "STEP_F", "PRE_START", "proposal", "send")
HEX64 = re.compile(r"[0-9a-f]{64}")
NSINT = re.compile(r"0|[1-9][0-9]{0,19}")
NS_FIELDS = ("start_utc_ns", "start_mono_ns", "stop_mono_ns", "configured_timeout_ns", "approval_deadline_utc_ns",
             "approval_stop_mono_ns", "engine_call_mono_ns", "received_utc_ns", "received_mono_ns",
             "engine_received_utc_ns", "engine_received_mono_ns", "body_len", "peer_port")

PROV_KEYS = {
    "schema", "stage", "side", "proposal_id", "host", "endpoint", "peer_ip", "peer_port", "tls_version",
    "tls_leaf_sha256", "http_status", "response_headers", "body_sha256", "body_len", "binding_verified",
    "policy_digest", "configured_timeout_ns", "approval_deadline_utc_ns", "approval_stop_mono_ns",
    "engine_call_mono_ns", "start_utc_ns", "start_mono_ns", "stop_mono_ns", "received_utc_ns", "received_mono_ns",
    "engine_received_utc_ns", "engine_received_mono_ns",
}
OBS_KEYS = {"schema", "source", "endpoint", "fields", "raw_sha256", "start_utc_ns", "received_utc_ns",
            "journal_seq", "provenance_sha256"}


def canon(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def engine_stop(engine_call_mono_ns, approval_stop_mono_ns, configured_timeout_ns=CONFIGURED_TIMEOUT_NS):
    """The engine's absolute deadline for one observation: the 4 s timeout, clipped by the approval stop."""
    stop = engine_call_mono_ns + configured_timeout_ns
    return min(stop, approval_stop_mono_ns) if approval_stop_mono_ns else stop


def provenance_record(result, *, stage, side, proposal_id, engine_call_mono_ns, approval_stop_mono_ns,
                      approval_deadline_utc_ns, engine_received_mono_ns, engine_received_utc_ns, binding_verified,
                      policy_digest, configured_timeout_ns=CONFIGURED_TIMEOUT_NS, tls_floor="TLSv1.2", symbol="BTC/USD"):
    t = result.timings
    rec = {
        "schema": PROV_SCHEMA, "stage": stage, "side": side, "proposal_id": proposal_id or "",
        "host": HOST, "endpoint": endpoint(symbol), "peer_ip": str(result.peer[0]), "peer_port": str(result.peer[1]),
        "tls_version": result.tls_version, "tls_leaf_sha256": result.tls_leaf_sha256,
        "http_status": str(result.status),
        "response_headers": {k: result.headers[k] for k in KEPT_HEADERS if k in result.headers},
        "body_sha256": sha(result.body), "body_len": str(len(result.body)),
        "binding_verified": "yes" if binding_verified is True else "no",
        "policy_digest": policy_digest, "configured_timeout_ns": str(configured_timeout_ns),
        "approval_deadline_utc_ns": str(approval_deadline_utc_ns or 0),
        "approval_stop_mono_ns": str(approval_stop_mono_ns or 0),
        "engine_call_mono_ns": str(engine_call_mono_ns),
        "start_utc_ns": str(t["start_utc_ns"]), "start_mono_ns": str(t["start_mono_ns"]),
        "stop_mono_ns": str(t["stop_mono_ns"]),
        "received_utc_ns": str(t["received_utc_ns"]), "received_mono_ns": str(t["received_mono_ns"]),
        "engine_received_utc_ns": str(engine_received_utc_ns), "engine_received_mono_ns": str(engine_received_mono_ns),
    }
    validate_provenance(rec, tls_floor=tls_floor, symbol=symbol)
    return rec


def validate_provenance(rec, *, tls_floor="TLSv1.2", symbol="BTC/USD"):
    errors = []
    if set(rec) != PROV_KEYS:
        errors.append(f"keys {sorted(set(rec) ^ PROV_KEYS)}")
    else:
        if rec["schema"] != PROV_SCHEMA or rec["host"] != HOST or rec["endpoint"] != endpoint(symbol):
            errors.append("schema/host/endpoint")
        if rec["stage"] not in STAGES or rec["side"] not in ("BUY", "EXIT"):
            errors.append("stage/side")
        if rec["http_status"] != "200":
            errors.append("status")
        if rec["tls_version"] not in TLS_ALLOWED.get(tls_floor, ()):
            errors.append("tls version not in allowlist")
        if rec["binding_verified"] != "yes":
            errors.append("live account binding not verified")
        for k in ("tls_leaf_sha256", "body_sha256", "policy_digest"):
            if not HEX64.fullmatch(rec[k]):
                errors.append(f"{k} format")
        for k in NS_FIELDS:
            if not isinstance(rec[k], str) or not NSINT.fullmatch(rec[k]):
                errors.append(f"{k} format")
        if not errors:
            n = {k: int(rec[k]) for k in NS_FIELDS}
            if n["configured_timeout_ns"] != CONFIGURED_TIMEOUT_NS:
                errors.append("configured timeout differs from FD-102A (4 s)")
            if n["stop_mono_ns"] != engine_stop(n["engine_call_mono_ns"], n["approval_stop_mono_ns"],
                                                n["configured_timeout_ns"]):
                errors.append("transport deadline is not the engine's clipped budget")
            if not (n["engine_call_mono_ns"] <= n["start_mono_ns"] <= n["received_mono_ns"]
                    <= n["engine_received_mono_ns"] < n["stop_mono_ns"]):
                errors.append("timing outside engine/transport deadline order")
            if not n["start_utc_ns"] <= n["received_utc_ns"] <= n["engine_received_utc_ns"]:
                errors.append("utc timing order")
            ad = n["approval_deadline_utc_ns"]
            if ad and n["engine_received_utc_ns"] > ad:
                errors.append("received after approval deadline")
            if rec["stage"] == "send" and not (ad and n["approval_stop_mono_ns"] and rec["proposal_id"]):
                errors.append("send observation lacks approval binding")
        if set(rec.get("response_headers", {})) - set(KEPT_HEADERS):
            errors.append("unexpected kept header")
    if errors:
        raise ValueError("provenance invalid: " + "; ".join(errors))
    return True


def public_observation(prov, fields, journal_seq):
    obs = {"schema": OBS_SCHEMA, "source": SOURCE, "endpoint": endpoint(fields["symbol"]), "fields": fields,
           "raw_sha256": prov["body_sha256"], "start_utc_ns": prov["start_utc_ns"],
           "received_utc_ns": prov["received_utc_ns"], "journal_seq": str(journal_seq),
           "provenance_sha256": sha(canon(prov))}
    return obs, sha(canon(obs))


def verify_pair(obs, prov, raw, *, normalize, journal_seq, expect, tls_floor="TLSv1.2", symbol="BTC/USD"):
    """Offline reader-boundary check. normalize(raw)->fields is the engine's own raw normalizer (a separate
    implementation may be supplied by an independent verifier). expect = {stage, side, proposal_id, policy_digest}."""
    validate_provenance(prov, tls_floor=tls_floor, symbol=symbol)
    if set(obs) != OBS_KEYS or obs["schema"] != OBS_SCHEMA or obs["source"] != SOURCE or obs["endpoint"] != endpoint(symbol):
        raise ValueError("public observation form")
    if obs["provenance_sha256"] != sha(canon(prov)) or obs["raw_sha256"] != prov["body_sha256"] \
            or sha(raw) != prov["body_sha256"] or str(len(raw)) != prov["body_len"]:
        raise ValueError("observation/provenance/raw binding")
    if obs["received_utc_ns"] != prov["received_utc_ns"] or obs["start_utc_ns"] != prov["start_utc_ns"]:
        raise ValueError("observation/provenance field mismatch")
    if obs["journal_seq"] != str(journal_seq):
        raise ValueError("observation not bound to its journal row")
    if set(expect) != {"stage", "side", "proposal_id", "policy_digest"} or any(
            prov[k] != (v or "") for k, v in expect.items()):
        raise ValueError("observation context differs from expectation")
    if normalize(raw) != obs["fields"]:
        raise ValueError("public fields not re-derivable from raw body")
    return True

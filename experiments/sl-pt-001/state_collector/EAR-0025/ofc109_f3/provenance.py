"""OFC-109 F-3 operational observation provenance schema v1 (Claude; AUTHOR-GENERATED specification code).

Two records per metadata observation:
  PRIVATE provenance record  (kept in the private bundle; never published)  -> provenance_sha256
  PUBLIC observation          (journaled P21_METADATA.observation; digest = observation_digest)
The public observation carries provenance_sha256, so the private record is bound into the journal hash chain
without disclosing peer address, request id or the account binding.
All values are strings (journal value domain); digests are SHA-256 over canonical JSON (sorted keys, no spaces).
"""
import hashlib
import json
import re

PROV_SCHEMA = "OFC-102-P2.1/asset-provenance-v1"
OBS_SCHEMA = "OFC-102-P2.1/asset-operational"
SOURCE = "ALPACA_PAPER"
HOST = "paper-api.alpaca.markets"
ENDPOINT = "/v2/assets/BTC%2FUSD"
KEPT_HEADERS = ("content-type", "date", "x-request-id")
HEX64 = re.compile(r"[0-9a-f]{64}")
NSINT = re.compile(r"0|[1-9][0-9]{0,19}")

PROV_KEYS = {
    "schema", "stage", "side", "proposal_id", "host", "endpoint", "peer_ip", "peer_port", "tls_version",
    "tls_leaf_sha256", "http_status", "response_headers", "body_sha256", "body_len", "start_utc_ns",
    "start_mono_ns", "stop_mono_ns", "configured_timeout_ns", "approval_deadline_utc_ns", "received_utc_ns",
    "received_mono_ns", "account_binding", "policy_digest",
}
OBS_KEYS = {"schema", "source", "endpoint", "fields", "raw_sha256", "received_utc_ns", "journal_seq",
            "account_binding", "provenance_sha256"}


def canon(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def provenance_record(result, *, stage, side, proposal_id, configured_timeout_ns, approval_deadline_utc_ns,
                      account_binding, policy_digest):
    t = result.timings
    rec = {
        "schema": PROV_SCHEMA, "stage": stage, "side": side, "proposal_id": proposal_id or "",
        "host": HOST, "endpoint": ENDPOINT, "peer_ip": str(result.peer[0]), "peer_port": str(result.peer[1]),
        "tls_version": result.tls_version, "tls_leaf_sha256": result.tls_leaf_sha256,
        "http_status": str(result.status),
        "response_headers": {k: result.headers[k] for k in KEPT_HEADERS if k in result.headers},
        "body_sha256": sha(result.body), "body_len": str(len(result.body)),
        "start_utc_ns": str(t["start_utc_ns"]), "start_mono_ns": str(t["start_mono_ns"]),
        "stop_mono_ns": str(t["stop_mono_ns"]), "configured_timeout_ns": str(configured_timeout_ns),
        "approval_deadline_utc_ns": str(approval_deadline_utc_ns or 0),
        "received_utc_ns": str(t["received_utc_ns"]), "received_mono_ns": str(t["received_mono_ns"]),
        "account_binding": account_binding, "policy_digest": policy_digest,
    }
    validate_provenance(rec)
    return rec


def validate_provenance(rec):
    errors = []
    if set(rec) != PROV_KEYS:
        errors.append(f"keys {sorted(set(rec) ^ PROV_KEYS)}")
    else:
        if rec["schema"] != PROV_SCHEMA or rec["host"] != HOST or rec["endpoint"] != ENDPOINT:
            errors.append("schema/host/endpoint")
        if rec["stage"] not in ("D11R", "STEP_F", "PRE_START", "proposal", "send") or rec["side"] not in ("BUY", "EXIT"):
            errors.append("stage/side")
        if rec["http_status"] != "200" or not rec["tls_version"].startswith("TLSv1."):
            errors.append("status/tls")
        for k in ("tls_leaf_sha256", "body_sha256", "account_binding", "policy_digest"):
            if not HEX64.fullmatch(rec[k]):
                errors.append(f"{k} format")
        for k in ("start_utc_ns", "start_mono_ns", "stop_mono_ns", "configured_timeout_ns",
                  "approval_deadline_utc_ns", "received_utc_ns", "received_mono_ns", "body_len", "peer_port"):
            if not isinstance(rec[k], str) or not NSINT.fullmatch(rec[k]):
                errors.append(f"{k} format")
        if not errors:
            s, stop, r = int(rec["start_mono_ns"]), int(rec["stop_mono_ns"]), int(rec["received_mono_ns"])
            if not s <= r < stop or stop - s > int(rec["configured_timeout_ns"]):
                errors.append("timing outside total deadline")
            if int(rec["configured_timeout_ns"]) != 4 * 10**9:
                errors.append("configured timeout differs from FD-102A (4 s)")
            ad = int(rec["approval_deadline_utc_ns"])
            if ad and int(rec["received_utc_ns"]) > ad:
                errors.append("received after approval deadline")
            if rec["stage"] == "send" and not (ad and rec["proposal_id"]):
                errors.append("send observation lacks approval binding")
        if set(rec.get("response_headers", {})) - set(KEPT_HEADERS):
            errors.append("unexpected kept header")
    if errors:
        raise ValueError("provenance invalid: " + "; ".join(errors))
    return True


def public_observation(prov, fields, journal_seq):
    obs = {"schema": OBS_SCHEMA, "source": SOURCE, "endpoint": ENDPOINT, "fields": fields,
           "raw_sha256": prov["body_sha256"], "received_utc_ns": prov["received_utc_ns"],
           "journal_seq": str(journal_seq), "account_binding": prov["account_binding"],
           "provenance_sha256": sha(canon(prov))}
    return obs, sha(canon(obs))


def verify_pair(obs, prov, raw):
    """Offline check that a public observation, its private provenance and raw bytes agree."""
    validate_provenance(prov)
    if set(obs) != OBS_KEYS or obs["schema"] != OBS_SCHEMA or obs["source"] != SOURCE:
        raise ValueError("public observation form")
    if obs["provenance_sha256"] != sha(canon(prov)) or obs["raw_sha256"] != prov["body_sha256"] \
            or sha(raw) != prov["body_sha256"] or str(len(raw)) != prov["body_len"]:
        raise ValueError("observation/provenance/raw binding")
    if obs["received_utc_ns"] != prov["received_utc_ns"] or obs["account_binding"] != prov["account_binding"]:
        raise ValueError("observation/provenance field mismatch")
    return True

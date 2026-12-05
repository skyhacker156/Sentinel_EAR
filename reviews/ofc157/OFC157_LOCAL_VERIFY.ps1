<#
OFC-157 | READY FOR FOUNDER LOCAL VERIFICATION | Pending GPT review/release.
Accepted candidate 4c31ef258852038fa964e46b740381f8bae40f13. Operational bytes reside on the founder machine. This read-only check prints one bounded outcome. No uploads.

Decision preparation: D2R requires a separate founder decision binding the exact policy digest below to the accepted report, verified evidence and original registered paper account. One manually approved BTC/USD entry and one manually approved exit only; the base 6/day and 3/session limits grant no subsequent entry. No top-up. Reconcile exposure and seal evidence.
binding.py: load_registry reads stored commitments; check_renewal_binding additionally needs the authenticated account ID and original private binding key. No authenticated ID in the public report. Stored equality alone cannot freshly authenticate the account. No credential collection or broker query here.
p21_stage_d.py: export_stage_d/verify_stage_d require linked P21_FEASIBILITY, P21_POLICY and P21_METADATA journal records, raw assets and F3 provenance for the fixture export. The reader requires STUB_BROKER. D11R writes a live report and private pair, not that journal. This verifies operational S11 evidence locally; a formal operational Tier 2 export/acceptance procedure remains to be established. Do not fabricate fixture rows or relabel source.
At this pin f3_operational.py and p21.OfflineEnvelopeEngine admit StubBroker only. D15R needs a separately reviewed non-submitting smoke route using adopted D2R inputs. Step F needs separately released fresh account/binding, exposure, quote, metadata and sizing checks. D13 needs separately reviewed operational P2.1 execution integration, independent verification, explicit founder release and per-proposal manual approval before submission. None of these gates are advanced by local verification. Activation NONE.
#>
& {
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:TEMP 'ofc153-8344e97c76654965ab899edae0f2fa8f'
$repo = Join-Path $root 'repo'
$evidence = Join-Path $root 'evidence\check_2026-12-05T194744Z_e8d998'
$domain = Join-Path $env:LOCALAPPDATA 'SentinelEAR'
try {
    $pin = & git -C $repo rev-parse HEAD 2>$null
    if ($LASTEXITCODE -ne 0 -or $pin -cne '4c31ef258852038fa964e46b740381f8bae40f13') { throw 'pin' }
    $tree = & git -C $repo rev-parse 'HEAD^{tree}' 2>$null
    if ($LASTEXITCODE -ne 0 -or $tree -cne '18736e8b21e8dd7fd4a9b863c70bbf60c9abb8bd') { throw 'tree' }
    $dirty = & git --no-optional-locks -C $repo status --porcelain --untracked-files=no 2>$null
    if ($LASTEXITCODE -ne 0 -or $dirty) { throw 'checkout' }
} catch { throw 'FAIL checkout verification' }
@'
import hashlib, hmac, json, re, sys
from pathlib import Path
from fractions import Fraction

REPORT = "988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997"
MANIFEST = "681fe69757acfe9b3c402454bff29a0ec364ce1aa4ef579a415f226eef8d81da"
POLICY = "700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352"
PROV = "4af996e5dbe263344fb169583a194b7b14e23f1127747faf4177d1a68880db01"
RAW = "a84efca1811c6aeee033734a01f88c87f6e2b84af60f4e32ab28d4158a74ca27"

def require(ok):
    if not ok:
        raise ValueError()

def pinned(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest)
    return data

stage = "runtime"
try:
    require(sys.version_info[:2] == (3, 12))
    repo, folder, home = map(Path, sys.argv[1:])
    sys.path.insert(0, str(repo / "harness"))
    from sl_pt_001.evidence import jcs_bytes
    from sl_pt_001i import binding, f3_provenance_live as pv
    from sl_pt_001i.p21 import freeze, normalize_asset

    stage = "report-manifest"
    require(pinned(folder / "SHA256SUMS.txt", MANIFEST) ==
            (REPORT + "  preflight_report.json\n").encode("ascii"))
    report = json.loads(pinned(folder / "preflight_report.json", REPORT))
    require((report["source"], report["verdict"], report["observed_utc"]) ==
            ("LIVE_READ_ONLY_PAPER", "PREFLIGHT_PASS", "2026-12-05T19:47:44Z"))
    checks = report["checks"]
    required = [c for c in checks if c["required"] == "yes"]
    require(len(required) == len({c["check"] for c in required}) == 15)
    require(all(c["result"] == "PASS" for c in required) and not report["failed"])
    data = report["data"]
    coverage = next(c["detail"] for c in required if c["check"] == "keyless BTC/USD 1-min bars, pagination explicit")
    bars = coverage["coverage"]
    require(coverage["pagination"] == bars["status"] == "COMPLETE" and bars["expected"] == bars["received"] == 15)
    require(all(bars[k] == 0 for k in ("missing","duplicates","conflicting_duplicates","invalid_values","out_of_interval_or_off_grid")))
    require(Fraction(data["positions"]["btc_qty"]) == 0 and data["positions"]["other_instruments"] == [] and data["open_orders"] == [])

    stage = "local-receipt-to-registered-account"
    registry = binding.load_registry(str(home))
    receipt = registry["d11_receipts"][REPORT]
    require(re.fullmatch("[0-9a-f]{64}", receipt) and hmac.compare_digest(receipt, registry["paper"]["commitment"]))

    stage = "policy"
    store = home / "f3_provenance"
    raw = pinned(store / (RAW + ".raw"), RAW)
    policy = freeze(data["account"]["cash"], data["account"]["equity"], raw)
    proposal = report["proposed_policy"]
    require(proposal["kind"] == "P21_ENVELOPE_POLICY" and policy.fields() == proposal["fields"])
    require(hashlib.sha256(jcs_bytes(proposal["fields"])).hexdigest() == policy.digest() ==
            proposal["digest"] == data["execution_readiness"]["policy_digest"] == POLICY)
    p = proposal["d11r_proposal"]
    require(tuple(Fraction(p[k]) for k in ("q_btc","L","reservation_usd")) ==
            tuple(map(Fraction, ("0.000236941","42964.69","10.21"))))
    require(Fraction(data["execution_readiness"]["minimum_exitable_size_btc"]) == Fraction(p["q_btc"]))

    stage = "s11-private-pair-and-public-projection"
    prov = json.loads(pinned(store / (PROV + ".json"), PROV))
    obs = data["f3_d11r"]["s11_public_projection"]
    require(obs["fields"] == dict(symbol="BTC/USD", **{"class":"crypto"}, status="active", tradable="yes",
            fractionable="yes", min_order_size="0.000022737", min_trade_increment="0.000000001", price_increment="0.000000001"))
    require(obs["start_utc_ns"] == "1796500065656895000" and obs["received_utc_ns"] == "1796500065802632700")
    require(obs["provenance_sha256"] == PROV and obs["raw_sha256"] == RAW and prov["binding_verified"] == "yes")
    require(pv.verify_pair(obs, prov, raw, normalize=normalize_asset, journal_seq=0,
            expect=dict(stage="D11R", side="BUY", proposal_id="", policy_digest=POLICY)))
except Exception:
    print("FAIL", stage)
    sys.exit(1)
print("PASS local report, stored receipt/root match, policy and S11 pair", REPORT, POLICY)
'@ | & py -3.12 -I -S -B - $repo $evidence $domain
if ($LASTEXITCODE -ne 0) { throw 'FAIL local verifier' }
}

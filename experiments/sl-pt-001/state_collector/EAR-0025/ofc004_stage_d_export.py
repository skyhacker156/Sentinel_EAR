"""OFC-004 Stage D: whitelisted Tier 2 export of an accepted D11 report, plus the UNSIGNED D2 record.

    py -3.12 -I ofc004_stage_d_export.py <private preflight_report.json> <output folder> <implementation> <tree>

Offline. Standard library only; imports NO Sentinel code, so the founder-side digest check does not reuse the
implementation it checks. Reads the private report (never modifies it), verifies its own SHA256SUMS entry, and
writes two files into <output folder>:
  D11_TIER2_EXPORT.json            explicit whitelist: pins, verdict, source, check names/results, the policy digest
                                   and its exact 21 input fields, Mode A size and reservation, BTC/USD asset metadata
  D2_FOUNDER_DECISION_UNSIGNED.md  the D2 record to sign later; it adopts nothing while unsigned
Stops (exit 2) on any mismatch, unexpected field, digest disagreement or non-whitelisted content.
"""
import hashlib, json, os, sys
from fractions import Fraction as F

POLICY_KEYS = {"reference_capital", "max_buy_reservation", "max_btc_notional", "equity_buy_gate", "freshness_s", "band",
               "approval_window_s", "delta_send_s", "max_entries_per_day", "max_entries_per_session", "daily_loss_stop",
               "entry_cutoff_s", "not_found_queries", "not_found_span_s", "fill_verify_attempts", "min_order_size",
               "qty_increment", "price_increment", "f_res", "symbol", "frozen_from"}
ASSET_KEYS = ("symbol", "class", "status", "tradable", "fractionable", "min_order_size", "min_trade_increment",
              "price_increment", "exchange")
FORBIDDEN = ("account_number", "\"id\"", "client_order_id", "x-request-id", "APCA", "secret", "commitment", "\"cash\"",
             "btc_qty", "buying_power")


def stop(msg):
    print("STOP: " + msg)
    sys.exit(2)


def floor_to(x, inc):
    return (x // inc) * inc


def main(argv):
    if len(argv) != 4:
        stop("usage: report output_folder implementation tree")
    report_path, out_dir, impl, tree = argv
    folder = os.path.dirname(os.path.abspath(report_path))
    with open(report_path, "rb") as f:
        raw = f.read()
    have = hashlib.sha256(raw).hexdigest()
    sums = [l.split() for l in open(os.path.join(folder, "SHA256SUMS.txt"), encoding="ascii").read().splitlines() if l.strip()]
    want = [h for h, *n in sums if n and n[-1].lstrip("*") == "preflight_report.json"]
    if len(want) != 1 or want[0] != have:
        stop("report manifest mismatch (the report must be byte-identical to D11)")
    r = json.loads(raw.decode("utf-8"))
    if r.get("verdict") != "PREFLIGHT_PASS" or r.get("source") != "LIVE_READ_ONLY_PAPER" or r.get("failed"):
        stop("not an accepted live D11 report")
    checks = r.get("checks") or []
    if len(checks) != 14 or any(c.get("result") != "PASS" for c in checks):
        stop("expected exactly 14 PASS checks")
    pp = r.get("proposed_policy") or {}
    fields = pp.get("fields") or {}
    if set(fields) != POLICY_KEYS:
        stop("policy fields differ from the expected 21 keys: " + ", ".join(sorted(set(fields) ^ POLICY_KEYS)))
    canon = json.dumps({k: str(v) for k, v in fields.items()}, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(canon.encode("utf-8")).hexdigest()
    if digest != pp.get("digest"):
        stop("independent digest recompute disagrees with the report")
    asset = r.get("data", {}).get("asset") or {}
    if set(asset) - set(ASSET_KEYS):
        stop("unexpected asset metadata keys")

    # founder-side arithmetic on the exported values (Codex reconstructs independently)
    q, R = F(pp["mode_a_q_btc"]), F(pp["mode_a_reservation_usd_at_ask"])
    mn, inc, fres = F(fields["min_order_size"]), F(fields["qty_increment"]), F(fields["f_res"])
    r7, r8, r20 = F(fields["max_buy_reservation"]), F(fields["max_btc_notional"]), F(fields["daily_loss_stop"])
    eq = F(fields["frozen_from"].split("equity ")[1].split(" ")[0])
    facts = {
        "R20 equals min(15, 3% of equity)": r20 == min(F(15), eq * F(3, 100)),
        "R7 equals min(150, 5% of equity)": r7 == min(F(150), eq * F(5, 100)),
        "R8 equals min(300, 10% of equity)": r8 == min(F(300), eq * F(10, 100)),
        "Mode A reservation <= R7": R <= r7,
        "Mode A notional (< reservation) <= R8": R <= r8,
        "Mode A q on the quantity grid": q % inc == 0,
        "Mode A q >= venue minimum": q >= mn,
        "post-fee holding still sellable (floor(q*(1-f)) >= minimum)": floor_to(q * (1 - fres), inc) >= mn,
        "asset increments equal policy increments": (F(asset.get("min_order_size", "-1")) == mn and
                                                     F(asset.get("min_trade_increment", "-1")) == inc and
                                                     F(asset.get("price_increment", "-1")) == F(fields["price_increment"])),
    }
    if not all(facts.values()):
        stop("policy constraint failed: " + "; ".join(k for k, v in facts.items() if not v))

    export = {"kind": "OFC-004 D11 TIER 2 EXPORT (whitelisted)", "implementation": impl, "tree": tree,
              "observed_utc": r.get("observed_utc"), "verdict": r["verdict"], "source": r["source"],
              "report_manifest_verified": True, "account_binding_receipt": "RECORDED (Founder-reported; private)",
              "checks": [{"check": c["check"], "result": c["result"]} for c in checks],
              "policy": {"status": pp.get("status"), "digest": pp["digest"], "fields": fields},
              "mode_a": {"q_btc": pp["mode_a_q_btc"], "reservation_usd_at_ask": pp["mode_a_reservation_usd_at_ask"]},
              "asset": {k: asset.get(k) for k in ASSET_KEYS if k in asset},
              "founder_side_checks": {k: "PASS" for k in facts},
              "excluded": "account identifiers, cash, positions, open-order rows, requests/responses and their hashes, "
                          "clock data, the raw report and its hash, and every private binding artefact"}
    text = json.dumps(export, indent=1, sort_keys=True, ensure_ascii=True)
    bad = [x for x in FORBIDDEN if x in text]
    if bad:
        stop("non-whitelisted content: " + ", ".join(bad))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "D11_TIER2_EXPORT.json"), "w", encoding="ascii", newline="\n") as f:
        f.write(text + "\n")

    rows = "\n".join(f"| `{k}` | `{fields[k]}` |" for k in sorted(fields))
    d2 = f"""# SL-PT-001 FOUNDER DECISION D2 - POLICY ADOPTION (UNSIGNED DRAFT)

**Status: UNSIGNED. Adopts nothing until the Founder signs below.** Activation: NONE.
**D2 grants no execution authority. D15 and D13 each require their own separate written authorization.**

## Adopted object (on signature)

| | |
|---|---|
| Policy digest | `{pp['digest']}` |
| Implementation | `{impl}` (tree `{tree}`) |
| Source | accepted D11 report: `{r['verdict']}`, `{r['source']}`, observed {r.get('observed_utc')}; 14/14 PASS; private receipt RECORDED (Founder-reported) |
| R20 rule | Option B (FD-1): min($15, 3% of verified equity) = **${fields['daily_loss_stop']}** |
| Mode A size | {pp['mode_a_q_btc']} BTC; reservation at the D11 ask ${pp['mode_a_reservation_usd_at_ask']} (R7 ${fields['max_buy_reservation']}, R8 ${fields['max_btc_notional']}) |

## Policy fields (the digest input, verbatim)

| Field | Value |
|---|---|
{rows}

## Verification required before signature

- [ ] Founder-side digest recompute (this export): **True**
- [ ] Codex independent reconstruction from `D11_TIER2_EXPORT.json`: digest `<Codex value>`, commit `<Codex evidence commit>`, disposition **READY FOR FOUNDER D2 ADOPTION**
- [ ] The two digests above are identical to the adopted digest

## Also adopted with this record

- D16 marketable limits (BUY ceil(ask), EXIT floor(bid)); D18 rules (no release without a positive venue report; one
  account-bound journal; entry only from exact flat; D8 = strict flat).
- Standing: F03 Mode A operational test (SIGNAL: NONE - OPERATIONAL TEST); FD-1; FD-2.

## Disclosed limits (acknowledged on signature)

1. **No financial claim.** The first round trip is an operational governance test. It makes no claim of edge,
   profitability or execution quality.
2. **Dynamic venue minimum (P1 risk, UNVERIFIED live).** Alpaca derives the BTC/USD minimum order size from a notional
   minimum and the last close price, and enforces a minimum notional on entries. Mode A buys the frozen minimum plus
   only the 0.25% fee buffer. If the venue minimum rises (price falls) between D11 and D13, the entry may be refused, or
   the post-fee holding may become unsellable. Bound: run D11, D15 and D13 consecutively in one UTC day; if the window
   is broken, repeat D11 - a changed minimum yields a new digest and requires a new D2.
3. **Fees and accounting.** Paper fee posting is unverified; accounting finality stays open. The realised-loss basis
   for any subsequent entry is P1 and outside first-round authority; no subsequent entry is authorized.
4. **Report window.** `mode_a` refuses this report 24 h after {r.get('observed_utc')}.

## Signature

Founder: ______________________   Date/time (UTC): ______________________

Statement: "I adopt policy digest {pp['digest']} for the first governed paper round trip only. This adopts no D15 or
D13 authority."
"""
    with open(os.path.join(out_dir, "D2_FOUNDER_DECISION_UNSIGNED.md"), "w", encoding="ascii", newline="\n") as f:
        f.write(d2)
    print("founder-side digest recompute: True")
    for k in facts:
        print("PASS  " + k)
    print("digest " + pp["digest"])
    print("wrote D11_TIER2_EXPORT.json and D2_FOUNDER_DECISION_UNSIGNED.md")


if __name__ == "__main__":
    main(sys.argv[1:])

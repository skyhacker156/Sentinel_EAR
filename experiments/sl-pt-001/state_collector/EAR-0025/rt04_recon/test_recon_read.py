"""Offline tests for rt04_recon_read.py. Synthetic values only; sockets are blocked. python3.12 -B test_recon_read.py"""
import ast, contextlib, hashlib, hmac, io, json, os, socket, sys, tempfile, unittest
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rt04_recon_read as X


def _blocked(*a, **k):
    raise AssertionError("network blocked in tests")


socket.socket.connect = _blocked
socket.create_connection = _blocked
REAL_CLOSURE = X.CLOSURE
ACCT, NUM, KEYID, SECRET = "acct-uuid-PRIVATE", "PA3PRIVATE", "KEYPRIVATE", "SECRETPRIVATE"
OID, COID, FID = "venue-PRIVATE", "SL1I-PRIVATE", "fill-PRIVATE"
NOW = 1796600000 * 10**9


class Conn:
    def __init__(self, env, host):
        self.e, self.host = env, host

    def request(self, method, path, body=None, headers=None):
        self.e.seen.append((method, self.host, path, dict(headers or {}), body))
        self.name = X.SEQUENCE[len(self.e.seen) - 1][0]
        if self.e.fail.get(self.name) == "error":
            raise TimeoutError("x")

    def getresponse(self):
        c, f = self, self.e.fail.get(self.name)

        class R:
            status = f if isinstance(f, int) else 200
            raw = b"{bad" if f == "bad" else self.e.raw[self.name] if self.name in self.e.raw else json.dumps(self.e.docs[self.name]).encode()

            def read(s, n):
                return s.raw

            def getheader(s, h):
                return str(len(s.raw) + (1 if f == "short" else 0))
        return R()

    def close(self):
        pass


class Env:
    def __init__(self):
        self.t = tempfile.TemporaryDirectory()
        h = self.home = os.path.join(self.t.name, "home")
        root = os.path.join(self.t.name, "root")
        for d in ("registry", "key", "releases"):
            os.makedirs(os.path.join(h, d))
        os.makedirs(os.path.join(root, "sl_pt_001i_state_paper"))
        key = b"k" * 32
        open(os.path.join(h, "key", "binding.key"), "wb").write(key)
        c = hmac.new(key, X.DOMAIN + ACCT.encode(), hashlib.sha256).hexdigest()
        json.dump({"version": 1, "paper": {"root": root, "commitment": c}}, open(os.path.join(h, "registry", "registry.json"), "w"))
        self.jpath = os.path.join(root, "sl_pt_001i_state_paper", "journal.jsonl")
        self.recs = []
        self.add("ENGINE_START", {})
        self.add("P21_PAPER_EXPERIMENT", {"release_sha256": X.START_RELEASE})
        self.add("ORDER_ACK", {"coid": COID, "status": "accepted", "venue_id": OID})
        self.add("FILL", {"coid": COID, "fill_id": FID, "qty": "0.000220568", "price": "46169.75"})
        self.add("RECONCILE", {"ok": "no", "ledger": {"cash": "2989.816430582", "held_btc": "0.000220568"}})
        self.add("P21_ATTEMPT_END", {})
        self.save()
        self.closure = os.path.join(self.t.name, "closure.json")
        json.dump({"journal": {"anchor_seq": 1, "anchor_hash": self.recs[1]["hash"], "end_seq": 5, "end_hash": self.recs[5]["hash"]}},
                  open(self.closure, "w"))
        X.CLOSURE = X.RELEASE_FIELDS["rt04_closure_sha256"] = X.sha(open(self.closure, "rb").read())
        self.rel = os.path.join(self.t.name, "rel.json")
        self.release()
        self.seen, self.fail, self.out, self.n, self.raw = [], {}, [], NOW, {}
        acct = {"id": ACCT, "account_number": NUM, "cash": "2989.81", "status": "ACTIVE", "currency": "USD", "accrued_fees": "0",
                "multiplier": "1", "shorting_enabled": False}
        pos = [{"symbol": "BTCUSD", "asset_class": "crypto", "side": "long", "qty": "0.000220017", "qty_available": "0.000220017"}]
        order = {"id": OID, "client_order_id": COID, "symbol": "BTC/USD", "side": "buy", "status": "filled",
                 "filled_qty": "0.000220568", "filled_avg_price": "46169.75", "submitted_at": "2026-12-06T23:06:44.123456789Z"}
        old = dict(order, id="old-order-id", client_order_id="SL1I-old-order", status="canceled", submitted_at="2026-12-05T23:06:44Z")
        fill = {"id": FID, "order_id": OID, "symbol": "BTC/USD", "qty": "0.000220568", "price": "46169.75",
                "transaction_time": "2026-12-06T23:06:44.2Z"}
        self.docs = json.loads(json.dumps({"account": acct, "positions": pos, "orders": [order, old], "fill": [fill], "cfee": [],
                                           "fee": [], "positions_2": pos, "account_2": acct}))

    def add(self, t, b):
        r = {"seq": len(self.recs), "prev": self.recs[-1]["hash"] if self.recs else "0" * 64, "type": t, "body": b}
        r["hash"] = X.sha(json.dumps(r, sort_keys=True, separators=(",", ":")).encode())
        self.recs.append(r)

    def save(self):
        open(self.jpath, "w").write("".join(json.dumps(r) + "\n" for r in self.recs))

    def release(self, **kw):
        rec = dict(X.RELEASE_FIELDS, reader_sha256=X.sha(open(X.__file__, "rb").read()), expires_utc="2026-12-08T05:00:00Z")
        rec.update(kw)
        json.dump(rec, open(self.rel, "w"))
        self.typed = X.sha(open(self.rel, "rb").read())

    def run(self, mode="read", env=None):
        return X.run([mode, self.rel, self.typed, self.closure], home=self.home, connect=lambda h, t: Conn(self, h),
                     env={"APCA_API_KEY_ID": KEYID, "APCA_API_SECRET_KEY": SECRET} if env is None else env,
                     clock=lambda: self.n, write=self.out.append)

    @property
    def text(self):
        return "\n".join(self.out)

    def used(self):
        return os.path.exists(os.path.join(self.home, "releases", self.typed + ".consumed"))

    def tree(self):
        return {os.path.join(d, f): open(os.path.join(d, f), "rb").read() for d, _, fs in os.walk(self.t.name) for f in fs}


class T(unittest.TestCase):
    def setUp(self):
        self.e = Env()
        self.addCleanup(self.e.t.cleanup)

    def flagged(self, word):
        self.assertEqual(self.e.run(), 3, self.e.text)
        self.assertIn("STOP FLAG: " + word, self.e.text)

    def refused(self, word, **k):
        before = self.e.tree()
        self.assertEqual(self.e.run(**k), 1, self.e.text)
        self.assertIn(word, self.e.text); self.assertEqual(self.e.seen, []); self.assertEqual(self.e.tree(), before)

    def stopped(self, word, gets):
        self.assertEqual(self.e.run(), 2, self.e.text)
        self.assertIn(word, self.e.text); self.assertEqual(len(self.e.seen), gets); self.assertTrue(self.e.used())
        self.assertNotIn("delta", self.e.text)
        self.assertFalse(os.path.exists(os.path.join(self.e.home, "authority.lock")))

    # --- structure
    def test_only_get_to_one_host(self):
        tree = ast.parse(open(X.__file__).read())
        mods = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | \
            {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(mods, {"hashlib", "hmac", "http", "json", "os", "re", "ssl", "sys", "time", "unicodedata", "datetime", "decimal"})
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "request"]
        self.assertEqual([c.args[0].value for c in calls], ["GET"])
        strings = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        self.assertFalse(strings & {"POST", "DELETE", "PATCH", "PUT"})
        self.assertFalse({n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
                         & {"putrequest", "send", "set_tunnel", "system", "popen"})

    def test_path_outside_list_refused(self):
        with self.assertRaises(X.Stop):
            X.get("/v2/assets", {}, lambda *a: self.fail("connected"))

    def test_real_binding_formula_matches_harness(self):     # commitment must equal binding.py's at the accepted pin
        h = os.environ.get("HARNESS")
        if not h:
            self.skipTest("set HARNESS")
        sys.path.insert(0, h)
        from sl_pt_001i import binding as B
        X.bound({"id": ACCT}, {"key": b"q" * 32, "commitment": B.commitment(b"q" * 32, ACCT)})

    # --- happy path, privacy, one use
    def test_complete(self):
        j = open(self.e.jpath, "rb").read()
        self.assertEqual(self.e.run(), 0, self.e.text)
        self.assertEqual([(m, h, p, b) for m, h, p, _, b in self.e.seen], [("GET", X.HOST, p, None) for _, p in X.SEQUENCE])
        for want in ("delta_cash_ledger_minus_broker: +0.006430582", "delta_btc_ledger_minus_broker: +0.000000551",
                     "cash_delta_under_one_cent: yes", "btc_delta_within_f_res: yes (0 to 0.00000055142)", "stable: yes",
                     "historical RT04 broker deltas remain UNKNOWN", "orders: total 2 not_terminal 0 other_at_or_after_rt04 0"):
            self.assertIn(want, self.e.text)
        self.assertEqual(open(self.e.jpath, "rb").read(), j)
        self.assertFalse(os.path.exists(os.path.join(self.e.home, "authority.lock")))
        n = len(self.e.seen)
        self.assertEqual(self.e.run(), 1); self.assertIn("already used", self.e.text); self.assertEqual(len(self.e.seen), n)

    def test_no_identifier_or_credential_printed_or_account_saved(self):
        self.e.docs["cfee"] = [{"id": "cf-PRIVATE", "date": "2026-12-06", "qty": "-0.000000552", "description": "x PRIVATE",
                                "symbol": "X1-PRIVATE", "status": "executed", "Bad PRIVATE": 1}]
        self.e.docs["fee"] = [{"date": "2026-12-06", "note": ACCT}]
        self.e.docs["orders"][1]["x"] = NUM
        self.assertEqual(self.e.run(), 0, self.e.text)
        self.assertNotIn("PRIVATE", self.e.text)
        out = os.path.join(self.e.home, "recon", self.e.typed)
        self.assertEqual(sorted(os.listdir(out)), ["RESULT.txt", "SHA256SUMS", "cfee.json", "fill.json", "positions.json", "positions_2.json"])
        blob = b"".join(open(os.path.join(out, f), "rb").read() for f in os.listdir(out))
        for s in (ACCT, NUM, KEYID, SECRET):
            self.assertNotIn(s.encode(), blob)

    # --- Codex ac69733: identifiers in projected values, keys and encodings
    def saved(self):
        out = os.path.join(self.e.home, "recon", self.e.typed)
        return {f: open(os.path.join(out, f), "rb").read() for f in os.listdir(out)}

    def number(self, v):
        for n in ("account", "account_2"): self.e.docs[n]["account_number"] = v

    def clean(self, code, *secrets):
        """No form of a secret in stdout, RESULT.txt or any saved file."""
        self.assertEqual(self.e.run(), code, self.e.text)
        for s in secrets:
            for v in [self.e.text] + [b.decode() for b in self.saved().values()]:
                self.assertNotIn(X.canon(s), X.canon(v))

    def test_codex_numeric_account_number_in_status(self):
        self.number("123456789"); self.e.docs["fee"] = [{"date": "2026-12-06", "status": "123456789"}]
        self.clean(0, "123456789")
        self.assertIn("status=OTHER", self.e.text); self.assertNotIn("fee.json", self.saved())

    def test_identifier_in_each_free_field(self):
        for k in ("symbol", "status", "date"):
            self.e.docs["cfee"] = [dict({"date": "2026-12-06"}, **{k: ACCT})]
            self.clean(0, ACCT); self.setUp()

    def test_numeric_identifier_in_each_number_stops_unshown(self):
        for where, k in (("cfee", "qty"), ("cfee", "price"), ("fee", "net_amount"), ("account", "accrued_fees"),
                         ("account", "multiplier"), ("orders", "filled_avg_price")):
            self.number(123456789)
            if where in ("cfee", "fee"): self.e.docs[where] = [{"date": "2026-12-06", k: "-1234567.89"}]
            elif where == "account": self.e.docs["account"][k] = "123456789"
            else: self.e.docs["orders"][0][k] = "123456789"
            self.clean(2, "123456789")
            self.assertEqual(len(self.e.out), 1); self.assertIn("privacy check", self.e.text); self.assertNotIn("RESULT.txt", self.saved())
            self.setUp()

    def test_identifier_as_field_name(self):
        self.e.docs["cfee"] = [{"date": "2026-12-06", "paprivatenumber": "1"}]; self.number("paprivatenumber")
        self.clean(0, "paprivatenumber"); self.assertIn("fields=date unlisted_fields=1", self.e.text)

    def test_identifier_equal_to_listed_word_stops(self):
        self.number("executed"); self.e.docs["cfee"] = [{"date": "2026-12-06", "status": "executed"}]
        self.clean(2, "executed")

    def test_escaped_identifiers_withheld(self):
        esc = "".join("\\u%04x" % ord(c) for c in NUM)
        for body in ('[{"date":"2026-12-06","status":"%s"}]' % esc, '[{"date":"2026-12-06","%s":"x"}]' % esc,
                     '[{"date":"2026-12-06","x":{"y":["%s"]}}]' % esc, '[{"date":"2026-12-06","x":"{\\"a\\":\\"%s\\"}"}]' % esc.replace("\\", "\\\\"),
                     '[{"date":"2026-12-06","x":"%s"}]' % NUM.lower(), '[{"date":"2026-12-06","x":"%s"}]' % "-".join(NUM),
                     '[{"date":"2026-12-06","x":"%s"}]' % "".join(chr(ord(c) + 0xFEE0) for c in NUM)):
            self.e.raw["fee"] = body.encode(); json.loads(body)
            self.clean(0, NUM); self.assertNotIn("fee.json", self.saved()); self.setUp()

    def test_escaped_account_response_still_protects(self):
        a = json.dumps(self.e.docs["account"]).replace(NUM, "".join("\\u%04x" % ord(c) for c in NUM))
        self.e.raw["account"] = self.e.raw["account_2"] = a.encode(); self.e.docs["fee"] = [{"date": "2026-12-06", "x": NUM}]
        self.clean(0, NUM); self.assertNotIn("fee.json", self.saved())

    def test_number_first_seen_on_last_read(self):
        del self.e.docs["account"]["account_number"]; self.e.docs["cfee"] = [{"date": "2026-12-06", "x": NUM}]
        self.clean(0, NUM)

    def test_json_number_identifier_withheld(self):
        self.number("123456789"); self.e.docs["cfee"] = [{"date": "2026-12-06", "x": 123456789}]; self.clean(0, "123456789")

    def test_credential_echo_withheld(self):
        self.e.docs["cfee"] = [{"date": "2026-12-06", "x": SECRET, "status": KEYID}]; self.clean(0, SECRET, KEYID)

    def test_order_id_in_number_stops(self):
        self.e.docs["cfee"] = [{"date": "2026-12-06", "id": "987654321", "qty": "987654321"}]
        self.assertEqual(self.e.run(), 2); self.assertNotIn("987654321", self.e.text); self.assertNotIn("RESULT.txt", self.saved())

    # --- Codex 1eaf29d: short identifiers
    def short(self, where, row):
        self.e.docs[where].append(row); self.assertEqual(self.e.run(), 2, self.e.text)
        self.assertEqual(len(self.e.out), 1); self.assertIn("too short to protect", self.e.text)
        self.assertNotIn("7654321", self.e.text); self.assertNotIn("RESULT.txt", self.saved())

    def test_codex_seven_digit_activity_id_in_net_amount(self):
        self.short("fee", {"id": "7654321", "date": "2026-12-06", "net_amount": "7654321"})

    def test_short_identifier_any_listing_type_or_depth(self):
        for where, row in (("cfee", {"order_id": "7"}), ("cfee", {"id": 7654321, "qty": "7654321"}), ("cfee", {"x": [{"trade_id": "7654321"}]}),
                           ("fee", {"replaced_by": "7654321"}), ("positions", {"symbol": "ETHUSD", "asset_id": "7654321"})):
            self.short(where, dict({"date": "2026-12-06"}, **row)); self.setUp()

    def test_nonblank_identifier_normalizing_to_empty(self):          # Codex 54330a7
        for v in ("---", "-.", "\u200b", "\\u002d"):
            self.short("fee", {"id": v, "date": "2026-12-06", "net_amount": "1"}); self.setUp()
        for v in ("", " \t", None):
            self.e.docs["fee"] = [{"id": v, "date": "2026-12-06", "net_amount": "1"}]
            self.assertEqual(self.e.run(), 0, self.e.text); self.setUp()

    def test_blank_identifier_is_absent_and_eight_is_protected(self):
        self.e.docs["cfee"] = [{"date": "2026-12-06", "group_id": "", "order_id": None, "id": "87654321"}]
        self.assertEqual(self.e.run(), 0, self.e.text)
        self.setUp(); self.e.docs["cfee"] = [{"date": "2026-12-06", "id": "87654321", "net_amount": "87654321"}]
        self.clean_stop = self.e.run(); self.assertEqual(self.clean_stop, 2); self.assertNotIn("87654321", self.e.text)

    def test_short_account_number_stops(self): self.e.docs["account"]["account_number"] = "12"; self.stopped("too short", 1)

    def test_nothing_saved_when_a_read_fails(self):
        self.e.fail["account_2"] = "error"; self.stopped("TimeoutError", 8); self.assertEqual(self.saved(), {})

    def test_check_mode_writes_and_sends_nothing(self):
        before = self.e.tree()
        self.assertEqual(self.e.run("check", env={}), 0, self.e.text)
        self.assertEqual((self.e.tree(), self.e.seen), (before, []))

    # --- refused before anything is sent
    def test_wrong_typed_digest(self): self.e.typed = "0" * 64; self.refused("does not match")
    def test_wrong_reader(self): self.e.release(reader_sha256="0" * 64); self.refused("different reader")
    def test_wrong_scope(self): self.e.release(scope="X"); self.refused("not an FD-RECON-1")
    def test_extra_field(self): self.e.release(order="yes"); self.refused("not an FD-RECON-1")
    def test_expired(self): self.e.release(expires_utc="2026-12-06T00:00:00Z"); self.refused("expired")
    def test_no_credentials(self): self.refused("credentials", env={})
    def test_credential_injection(self): self.refused("malformed", env={"APCA_API_KEY_ID": "a\r\nb", "APCA_API_SECRET_KEY": "c"})
    def test_wrong_closure(self): open(self.e.closure, "a").write(" "); self.refused("not the RT04 closure")
    def test_journal_after_end(self): self.e.add("X", {}); self.e.save(); self.refused("does not end")
    def test_journal_tampered(self): self.e.recs[3]["body"]["price"] = "1"; self.e.save(); self.refused("chain broken")
    def test_no_binding(self): os.remove(os.path.join(self.e.home, "key", "binding.key")); self.refused("binding key")
    def test_lock_held(self):
        open(os.path.join(self.e.home, "authority.lock"), "w").close(); self.refused("authority.lock")

    # --- stopped after release use: no retry, no values
    def test_wrong_account_reads_nothing_else(self): self.e.docs["account"]["id"] = "other"; self.stopped("not the registered", 1)
    def test_account_changes_on_last_read(self): self.e.docs["account_2"]["id"] = "other"; self.stopped("not the registered", 8)
    def test_timeout_no_retry(self): self.e.fail["orders"] = "error"; self.stopped("TimeoutError", 3)
    def test_redirect(self): self.e.fail["positions"] = 302; self.stopped("HTTP 302", 2)
    def test_auth(self): self.e.fail["account"] = 401; self.stopped("HTTP 401", 1)
    def test_rate_limited(self): self.e.fail["fill"] = 429; self.stopped("HTTP 429", 4)
    def test_bad_json(self): self.e.fail["fee"] = "bad"; self.stopped("not valid JSON", 6)
    def test_short_body(self): self.e.fail["positions"] = "short"; self.stopped("incomplete", 2)
    def test_truncated_listing(self): self.e.docs["fill"] *= 100; self.stopped("truncated", 4)
    def test_cash_not_decimal(self): self.e.docs["account"]["cash"] = 2989.81; self.stopped("cash missing", 8)
    def test_two_btc_rows(self): self.e.docs["positions"] *= 2; self.stopped("more than one BTC", 8)
    def test_evidence_changed_during_read(self):
        orig = X.evaluate
        def ev(*a):
            open(self.e.jpath, "a").write("\n"); return orig(*a)
        X.evaluate = ev
        self.addCleanup(setattr, X, "evaluate", orig)
        self.stopped("evidence changed", 8)

    # --- complete, flagged
    def test_unstable(self): self.e.docs["account_2"]["cash"] = "2989.80"; self.flagged("broker state changed")
    def test_not_reflected(self):
        for n in ("positions", "positions_2"): self.e.docs[n] = []
        for n in ("account", "account_2"): self.e.docs[n]["cash"] = "3000"
        self.flagged("broker BTC is zero"); self.assertIn("delta_cash_ledger_minus_broker: -10.183569418", self.e.text)
    def test_more_than_bought(self):
        for n in ("positions", "positions_2"): self.e.docs[n][0].update(qty="0.000220569", qty_available="0.000220569")
        self.flagged("broker BTC is zero, negative or more"); self.assertIn("btc_delta_within_f_res: no", self.e.text)
    def test_just_past_fee_bound(self):
        for n in ("positions", "positions_2"): self.e.docs[n][0].update(qty="0.000220016", qty_available="0.000220016")
        self.assertEqual(self.e.run(), 0); self.assertIn("btc_delta_within_f_res: no", self.e.text)
    def test_held_back(self): self.e.docs["positions_2"][0]["qty_available"] = "0"; self.flagged("broker state changed")
    def test_available_differs(self):
        for n in ("positions", "positions_2"): self.e.docs[n][0]["qty_available"] = "0.0001"
        self.flagged("available BTC differs")
    def test_foreign(self):
        for n in ("positions", "positions_2"): self.e.docs[n].append({"symbol": "ETHUSD", "qty": "1"})
        self.flagged("other positions")
    def test_open_order(self): self.e.docs["orders"][1]["status"] = "new"; self.flagged("orders not terminal")
    def test_later_order(self): self.e.docs["orders"][1]["submitted_at"] = "2026-12-06T23:06:44.123456790Z"; self.flagged("other orders")
    def test_same_time_order(self): self.e.docs["orders"][1]["submitted_at"] = "2026-12-06T23:06:44.123456789Z"; self.flagged("other orders")
    def test_rt04_missing(self): self.e.docs["orders"].pop(0); self.flagged("RT04 BUY not found")
    def test_rt04_differs(self): self.e.docs["orders"][0]["filled_qty"] = "0.0002"; self.flagged("RT04 BUY differs")
    def test_fill_differs(self): self.e.docs["fill"][0]["price"] = "46169.76"; self.flagged("RT04 fills differ")
    def test_fill_missing(self): self.e.docs["fill"] = []; self.flagged("RT04 fills differ")
    def test_later_fill(self):
        self.e.docs["fill"].append(dict(self.e.docs["fill"][0], id="second-fill-id", order_id="second-order-id")); self.flagged("other fills")
    def test_fee_rows_reported_not_attributed(self):
        self.e.docs["cfee"] = [{"date": "2026-12-06", "symbol": "BTCUSD", "qty": "-0.000000551", "price": "46169.75", "net_amount": "0",
                                "status": "executed"}, {"date": "2026-12-01", "qty": "9"}]
        self.assertEqual(self.e.run(), 0, self.e.text)
        self.assertIn("cfee_rows: since_2026-12-06 1 earlier 1", self.e.text)
        self.assertIn("qty=-0.000000551 price=46169.75 net_amount=0 status=executed links_rt04_order=no fields=date,net_amount,price,qty,status,symbol unlisted_fields=0", self.e.text)
        self.assertIn("no fee attributed", self.e.text); self.assertNotIn("qty=9", self.e.text)


if __name__ == "__main__":
    unittest.main()

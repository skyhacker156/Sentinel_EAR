"""Deterministic replay, scoring, observers and ledger (MARKET-001-D C1/C2, MARKET-002-B C1/C2).

All times are integer microseconds since local (ET) midnight of the session date.
Windows are left-open, right-closed: (a, b].
"""
import bisect
import math
from datetime import datetime, timedelta, timezone

from .ledger import Ledger, dec, placebo_index

S = 1_000_000                      # one second in microseconds
ARMS = ("REMOVE", "RETAIN", "REVERSE")
FRESH = 2 * S                      # quote freshness and skew limit
HIST = 2100 * S                    # full history requirement
KAPPA = 60 * S                     # correction cutoff
ELL = 30 * S                       # primary manual latency
ELLS = (30 * S, 60 * S)            # primary and declared sensitivity latency
H = 300 * S                        # MARKET-002 horizon
FEES_CENTS = (0, 1, 2)             # declared fee assumptions per side on $15
NOTIONAL = 15.0
K_BUDGET = 6
CAP_OPEN = 5
COOLDOWN = 300 * S
QUAL_SAMPLES = 15
EPS = 0.001
CLOSE_LOCAL = 16 * 3600 * S


def hms(t):
    """Local microseconds -> 'HH:MM:SS(.ffffff)'."""
    s, us = divmod(t, S)
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    base = "%02d:%02d:%02d" % (h, m, sec)
    return base if us == 0 else base + ".%06d" % us


def at(h, m, s=0, us=0):
    return ((h * 60 + m) * 60 + s) * S + us


class Sym:
    def __init__(self, name):
        self.name = name
        self.tt = []        # trade receipt times
        self.tid = []
        self.tsh = []
        self.tpx = []
        self.psh = [0]      # prefix shares
        self.pusd = [0.0]   # prefix dollars
        self.idx = {}       # trade id -> index
        self.corr = []      # (receipt, index, new_shares, new_price)
        self.unknown = []   # receipt times of unknown-id corrections/cancels
        self.qt = []        # quote receipt times
        self.qv = []        # (bid, ask, exch)
        self.halts = []     # [start, end or None]
        self.resumes = []   # resume times (symbol resets)

    # --- trades ---------------------------------------------------------
    def add_trade(self, r, tid, px, sh):
        self.idx[tid] = len(self.tt)
        self.tt.append(r)
        self.tid.append(tid)
        self.tsh.append(sh)
        self.tpx.append(px)
        self.psh.append(self.psh[-1] + sh)
        self.pusd.append(self.pusd[-1] + sh * px)

    def _rng(self, a, b):
        return bisect.bisect_right(self.tt, a), bisect.bisect_right(self.tt, b)

    def window(self, a, b, asof):
        """(count, shares, dollars) of trades received in (a, b], corrections as of asof."""
        i, j = self._rng(a, b)
        cnt, sh, usd = j - i, self.psh[j] - self.psh[i], self.pusd[j] - self.pusd[i]
        if self.corr:
            latest = {}
            for (r, k, nsh, npx) in self.corr:
                if r <= asof and i <= k < j:
                    latest[k] = (nsh, npx)
            for k, (nsh, npx) in latest.items():
                sh += nsh - self.tsh[k]
                usd += nsh * npx - self.tsh[k] * self.tpx[k]
                if nsh == 0:
                    cnt -= 1
        return cnt, sh, usd

    # --- quotes ---------------------------------------------------------
    def quote(self, x):
        """As-of quote at x if fresh and valid, else None."""
        k = bisect.bisect_right(self.qt, x) - 1
        if k < 0:
            return None
        r = self.qt[k]
        bid, ask, exch = self.qv[k]
        if x - r > FRESH or exch > r + FRESH or not (0 < bid < ask):
            return None
        return bid, ask

    def quote_info(self, x):
        """Evidence record for the as-of quote at x (fresh or not); None if no quote yet."""
        k = bisect.bisect_right(self.qt, x) - 1
        if k < 0:
            return None
        r = self.qt[k]
        bid, ask, exch = self.qv[k]
        return {"bid": bid, "ask": ask, "receipt": r, "exch": exch, "age": x - r,
                "fresh": x - r <= FRESH and exch <= r + FRESH, "valid": 0 < bid < ask}

    def mid(self, x):
        q = self.quote(x)
        return None if q is None else (q[0] + q[1]) / 2.0

    # --- status ---------------------------------------------------------
    def halted_at(self, x):
        for a, b in self.halts:
            if a <= x and (b is None or x < b):
                return True
        return False

    def halt_overlaps(self, a, b):
        for s, e in self.halts:
            if s <= b and (e is None or e > a):
                return True
        return False

    def invalid_at(self, x):
        return any(r <= x < r + HIST for r in self.unknown)


def median_mean(vals):
    v = sorted(vals)
    n = len(v)
    return (v[n // 2 - 1] + v[n // 2]) / 2.0


def q60(sym, x, asof=None):
    """Median of the thirty 60 s share volumes in (x-2100, x-300], floored at 100."""
    asof = x if asof is None else asof
    vols = [sym.window(x - HIST + 60 * S * k, x - HIST + 60 * S * (k + 1), asof)[1] for k in range(30)]
    return max(100.0, median_mean(vols))


class Replay:
    def __init__(self, fixture, arms=ARMS):
        self.fx = fixture
        self.arms = tuple(a for a in ARMS if a in arms)
        self.syms = {n: Sym(n) for n in fixture.symbols}
        self.frames = fixture.frames            # list of (receipt, [msg, ...]) in order
        self.fi = 0
        self.last_frame = None
        self.global_resets = [fixture.session_start]
        self.gaps = []                         # [start, end]
        self.reconnects = []
        self.ledger = Ledger()
        self.arm = {a: {"open": {}, "last": {}, "budget": {}, "qcount": {}} for a in self.arms}
        self.alerts = {}                        # seq -> alert record
        self.pending = []                       # (due, seq)
        self.written = {}                       # seq -> written outcome (for NOTEs)
        self.notes_pending = []
        self.score_log = {}                     # (p, sym) -> dict, for tests
        self.qual_log = {a: {} for a in self.arms}   # (p, sym) -> bool
        self._header()

    # --- header ---------------------------------------------------------
    def _header(self):
        fx = self.fx
        self.ledger.append({
            "type": "HEADER", "spec_commit": fx.spec_commit, "c1_commit": fx.c1_commit,
            "c2_commit": fx.c2_commit, "et_date": fx.et_date, "header_seed": fx.header_seed,
            "symbols": sorted(fx.symbols), "h_s": 300, "ell_s": 30, "ell_max_s": 60, "kappa_s": 60,
            "fees_cents_per_side": list(FEES_CENTS), "fixture": fx.name, "arms": list(self.arms),
        })

    def epoch_us(self, t):
        d = datetime.strptime(self.fx.et_date, "%Y-%m-%d").replace(tzinfo=timezone(timedelta(hours=-5)))
        return int(d.timestamp()) * S + t

    # --- input ----------------------------------------------------------
    def _apply_until(self, p):
        while self.fi < len(self.frames) and self.frames[self.fi][0] <= p:
            r, msgs = self.frames[self.fi]
            self.fi += 1
            if self.last_frame is not None and r - self.last_frame > 30 * S:
                self.gaps.append([self.last_frame + 30 * S, r])
                self.global_resets.append(r)
            self.last_frame = r
            for m in msgs:
                self._apply(r, m)

    def _apply(self, r, m):
        typ = m["T"]
        if typ == "r":
            self.reconnects.append(r)
            self.global_resets.append(r)
            return
        sym = self.syms[m["S"]]
        if typ == "q":
            sym.qt.append(r)
            sym.qv.append((m["bp"], m["ap"], m.get("t", r)))
        elif typ == "t":
            sym.add_trade(r, m["i"], m["p"], m["s"])
        elif typ in ("c", "x"):
            k = sym.idx.get(m["i"])
            if k is None:
                sym.unknown.append(r)
            else:
                if typ == "x":
                    sym.corr.append((r, k, 0, sym.tpx[k]))
                else:
                    sym.corr.append((r, k, m["s"], m["p"]))
                self.notes_pending.append((r, m["S"], k))
        elif typ == "s":
            if m["halted"]:
                if not (sym.halts and sym.halts[-1][1] is None):
                    sym.halts.append([r, None])
            elif sym.halts and sym.halts[-1][1] is None:
                sym.halts[-1][1] = r
                sym.resumes.append(r)
        else:
            raise ValueError("unknown message type: %r" % typ)

    def gap_open(self, p):
        return self.last_frame is None or p - self.last_frame > 30 * S

    def gap_overlaps(self, a, b):
        for s, e in self.gaps:
            if s <= b and e > a:
                return True
        return False

    def reset_time(self, sym, p):
        rs = [r for r in self.global_resets if r <= p] + [r for r in sym.resumes if r <= p]
        return max(rs)

    # --- scoring --------------------------------------------------------
    def score(self, name, p):
        """Return dict with eligibility and scores at publication p (inputs received <= p)."""
        sym = self.syms[name]
        out = {"eligible": False}
        if p < self.reset_time(sym, p) + HIST or sym.halted_at(p) or self.gap_open(p) or sym.invalid_at(p):
            return out
        m_p, m_5 = sym.mid(p), sym.mid(p - 300 * S)
        if m_p is None or m_5 is None:
            return out
        n5 = sym.window(p - 300 * S, p, p)[0]
        if n5 < 3:
            return out
        counts = [sym.window(p - HIST + 300 * S * k, p - HIST + 300 * S * (k + 1), p)[0] for k in range(6)]
        bn = max(1.0, median_mean(counts))
        bid, ask = sym.quote(p)
        spread = 1e4 * (ask - bid) / m_p
        m5 = 1e4 * (m_p / m_5 - 1.0)
        s_a = abs(m5) - spread + math.log(1.0 + n5 / bn)
        dr = 0.0
        m_mid = sym.mid(p - 150 * S)
        v1 = v2 = floor = None
        if m_mid is not None:
            v1 = sym.window(p - 300 * S, p - 150 * S, p)[2] / 1000.0
            v2 = sym.window(p - 150 * S, p, p)[2] / 1000.0
            hist12 = sorted(sym.window(p - HIST + 150 * S * k, p - HIST + 150 * S * (k + 1), p)[2] / 1000.0
                            for k in range(12))
            floor = max(5.0, hist12[2])
            if v1 >= floor and v2 >= floor:
                d1 = abs(1e4 * (m_mid / m_5 - 1.0))
                d2 = abs(1e4 * (m_p / m_mid - 1.0))
                raw = math.log((d2 / v2 + EPS) / (d1 / v1 + EPS))
                dr = max(-3.0, min(3.0, raw))
        out.update({"eligible": True, "s_a": s_a, "dr": dr, "m5": m5, "spread": spread, "n5": n5,
                    "bn": bn, "v1": v1, "v2": v2, "floor": floor, "bid": bid, "ask": ask})
        return out

    @staticmethod
    def arm_score(arm, sc):
        if arm == "REMOVE":
            return sc["s_a"]
        if arm == "RETAIN":
            return sc["s_a"] + sc["dr"]
        return sc["s_a"] - sc["dr"]

    # --- main loop ------------------------------------------------------
    def run(self, start=None, end=None):
        p = self.fx.session_start if start is None else start
        end = self.fx.end if end is None else end
        while p <= end:
            self.step(p)
            p += S
        return self

    def step(self, p):
        self._apply_until(p)
        scores = {n: self.score(n, p) for n in sorted(self.syms)}
        for n, sc in scores.items():
            self.score_log[(p, n)] = sc
        closes, issues = [], {}
        for arm in self.arms:
            st = self.arm[arm]
            elig = [n for n in sorted(scores) if scores[n]["eligible"]]
            ranked = sorted(elig, key=lambda n: (-self.arm_score(arm, scores[n]), n))
            top = set(ranked[:5])
            for n in sorted(self.syms):
                st["qcount"][n] = st["qcount"].get(n, 0) + 1 if n in top else 0
            qual = {n for n in self.syms if st["qcount"][n] >= QUAL_SAMPLES}
            for n in sorted(self.syms):
                self.qual_log[arm][(p, n)] = n in qual
            for n in sorted(st["open"]):
                if n not in qual:
                    cause = "not_qualified" if scores[n]["eligible"] else self._inelig_cause(n, p)
                    closes.append((arm, n, st["open"].pop(n), cause))
            block = (p - self.fx.session_start) // (3600 * S)
            used = st["budget"].get(block, 0)
            cands = [n for n in qual if n not in st["open"]
                     and not (n in st["last"] and p < st["last"][n] + COOLDOWN)]
            cands.sort(key=lambda n: (-self.arm_score(arm, scores[n]), n))
            out = []
            admissible = p + ELL + H <= CLOSE_LOCAL
            for n in cands:
                if not admissible or len(st["open"]) + len(out) >= CAP_OPEN or used + len(out) >= K_BUDGET:
                    break
                out.append(n)
            issues[arm] = out
        alerted = {n for arm in self.arms for n in issues[arm]}
        # ledger step 2: CLOSE
        for arm, n, seq, cause in closes:
            self.ledger.append({"type": "CLOSE", "t_us": self.epoch_us(p), "time": hms(p), "arm": arm,
                                "symbol": n, "ref": seq, "cause": cause})
        # ledger step 3: ALERT
        for arm in self.arms:
            st = self.arm[arm]
            block = (p - self.fx.session_start) // (3600 * S)
            for rank, n in enumerate(issues[arm], 1):
                st["budget"][block] = st["budget"].get(block, 0) + 1
                sc = scores[n]
                seq_next = len(self.ledger.lines)
                pool = sorted(x for x in self.syms if scores[x]["eligible"] and x not in alerted)
                i = placebo_index(self.fx.et_date, self.fx.header_seed, seq_next, len(pool))
                plc = None if i is None else pool[i]
                rec = {"type": "ALERT", "t_us": self.epoch_us(p), "time": hms(p), "arm": arm, "symbol": n,
                       "rank": rank, "score": dec(self.arm_score(arm, sc), 6), "s_a": dec(sc["s_a"], 6),
                       "dr": dec(sc["dr"], 6), "m5_bp": dec(sc["m5"], 4), "spread_bp": dec(sc["spread"], 4),
                       "n5": sc["n5"], "bn": dec(sc["bn"], 1), "bid": dec(sc["bid"], 4),
                       "ask": dec(sc["ask"], 4), "budget_left": K_BUDGET - st["budget"][block],
                       "open": len(st["open"]) + 1, "placebo": plc or "NONE"}
                seq = self.ledger.append(rec)
                st["open"][n] = seq
                st["last"][n] = p
                q = {n: q60(self.syms[n], p)}
                if plc:
                    q[plc] = q60(self.syms[plc], p)
                self.alerts[seq] = {"arm": arm, "p": p, "symbol": n, "placebo": plc, "q60": q}
                for ell in ELLS:
                    self.pending.append((p + ell + H + KAPPA, seq, ell))
        # ledger step 4: OUTCOME
        due = sorted((seq, ell) for (d, seq, ell) in self.pending if d == p)
        self.pending = [x for x in self.pending if x[0] != p]
        for seq, ell in due:
            a = self.alerts[seq]
            o = self.outcome(a["symbol"], a["p"], a["q60"][a["symbol"]], ell)
            body = {"type": "OUTCOME", "t_us": self.epoch_us(p), "time": hms(p), "ref": seq, "ell_s": ell // S,
                    "arm": a["arm"], "symbol": a["symbol"], **self._fmt(o)}
            if a["placebo"]:
                po = self.outcome(a["placebo"], a["p"], a["q60"][a["placebo"]], ell)
                body["placebo_outcome"] = self._fmt(po)
            self.ledger.append(body)
            a.setdefault("outcomes", {})[ell] = o
            if a["placebo"]:
                a.setdefault("placebo_outcomes", {})[ell] = po
            if ell == ELL:
                a["outcome"] = o
                a["placebo_out"] = po if a["placebo"] else None
            self.written[(seq, ell)] = a
        # ledger step 5: NOTE (corrections received after an outcome's cutoff)
        for (r, name, k) in [x for x in self.notes_pending if x[0] <= p]:
            sym = self.syms[name]
            for (seq, ell), a in sorted(self.written.items()):
                t1 = a["p"] + ell
                if a["symbol"] == name and t1 < sym.tt[k] <= t1 + H and r > t1 + H + KAPPA:
                    self.ledger.append({"type": "NOTE", "t_us": self.epoch_us(r), "time": hms(r), "ref": seq,
                                        "ell_s": ell // S, "symbol": name, "note": "late correction ignored"})
        self.notes_pending = [x for x in self.notes_pending if x[0] > p]

    def _inelig_cause(self, n, p):
        sym = self.syms[n]
        if self.gap_open(p):
            return "gap"
        if sym.halted_at(p):
            return "halt"
        if sym.invalid_at(p):
            return "invalidated"
        if p < self.reset_time(sym, p) + HIST:
            return "reset"
        return "ineligible"

    # --- outcomes -------------------------------------------------------
    def outcome(self, name, p, q, ell=ELL):
        """MARKET-002-B-C2 section 3 outcome for a decision at p and latency ell (data received by t2 + kappa)."""
        sym = self.syms[name]
        t1, t2 = p + ell, p + ell + H
        cut = t2 + KAPPA
        res = {"status": "RESOLVED", "M": None, "SA": None, "signed": None, "o2": None, "ell": ell,
               "t1": t1, "t2": t2, "cutoff": cut, "entry": sym.quote_info(t1), "exit": sym.quote_info(t2)}
        if t2 > CLOSE_LOCAL:
            res["status"] = "INADMISSIBLE"
        elif sym.halt_overlaps(t1, t2):
            res["status"] = "HALT"
        elif self.gap_overlaps(t1, t2):
            res["status"] = "GAP"
        elif any(t1 < r <= t2 for r in self.reconnects):
            res["status"] = "RECONNECT"
        elif any(t1 < r <= cut for r in sym.unknown):
            res["status"] = "CORRECTION_UNRESOLVED"
        if res["status"] != "RESOLVED":
            return res
        q1, q2 = sym.quote(t1), sym.quote(t2)
        if q2 is not None:
            _, vol, _ = sym.window(t1, t2, cut)
            n_fin, vol_fin, _ = sym.window(t2 - 60 * S, t2, cut)
            res["SA"] = 1 if (vol >= 15 * q and n_fin >= 1 and vol_fin >= 3 * q) else 0
        if q1 is None:
            res["status"] = "MISSING_ENTRY"
            return res
        if q2 is None:
            res["status"] = "MISSING_EXIT"
            return res
        m1, m2 = (q1[0] + q1[1]) / 2.0, (q2[0] + q2[1]) / 2.0
        r = 1e4 * (m2 / m1 - 1.0)
        res["M"], res["signed"] = abs(r), r
        touch = 1e4 * (q2[0] / q1[1] - 1.0)
        res["o2"] = {str(c): {"mid": r - 2 * c / 100.0 / NOTIONAL * 1e4,
                              "touch": touch - 2 * c / 100.0 / NOTIONAL * 1e4} for c in FEES_CENTS}
        return res

    def _q(self, qi):
        if qi is None:
            return None
        return {"bid": dec(qi["bid"], 4), "ask": dec(qi["ask"], 4), "receipt_us": self.epoch_us(qi["receipt"]),
                "exch_us": self.epoch_us(qi["exch"]), "age_us": qi["age"], "fresh": qi["fresh"], "valid": qi["valid"]}

    def _fmt(self, o):
        f = {"status": o["status"], "M_bp": dec(o["M"], 4), "SA": o["SA"], "signed_bp": dec(o["signed"], 4),
             "ell_s": o["ell"] // S, "t1_us": self.epoch_us(o["t1"]), "t2_us": self.epoch_us(o["t2"]),
             "cutoff_us": self.epoch_us(o["cutoff"]), "entry": self._q(o["entry"]), "exit": self._q(o["exit"])}
        if o["o2"] is not None:
            f["o2_bp"] = {k: {"mid": dec(v["mid"], 4), "touch": dec(v["touch"], 4)} for k, v in o["o2"].items()}
        return f

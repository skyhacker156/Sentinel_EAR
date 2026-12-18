"""MARKET-005-I allocation policies A-D around the frozen MARKET-002 engine (retrospective exploratory).

The frozen engine (engine.py) is not modified. AllocReplay re-implements Replay.step with the allocation rule as
the only parameter; scoring, eligibility, qualification, cap, cooldown, placebo rule, latencies, outcomes and
fees are the frozen ones. Policy A must reproduce the frozen ledger byte for byte (tested synthetically and
gated on the founder archive's reference hash before any other policy is released).

  A  first-qualified (frozen): K = 6 per 60-minute session-hour counted from 09:30, cap 5 open.
  B  distributed ten-minute: one slot per 10-minute block counted from 09:30, first qualified, no carry-over.
  C  exogenous timing: one calendar second per 10-minute block, drawn from calendar time alone
     (sha256(date|seed|C|block)); the top-scored qualified, non-open, non-cooling symbol at that second is
     selected; if none, NO_OPPORTUNITY is recorded and never redrawn.
  D  unrestricted diagnostics: no budget, no cap; qualification and cooldown frozen. Never enters a gate.
"""
import hashlib

from .engine import (CAP_OPEN, CLOSE_LOCAL, COOLDOWN, ELL, ELLS, H, HIST, K_BUDGET, KAPPA, QUAL_SAMPLES, S,
                     Replay, at, hms, q60)
from .ledger import dec, placebo_index

POLICIES = ("A", "B", "C", "D")
HOUR = 3600 * S
BLOCK10 = 600 * S
LAST_ADMISSIBLE = CLOSE_LOCAL - ELL - H            # 15:54:30, frozen admissibility (p + ELL + H <= 16:00)
MATCHED = (at(10, 30), at(15, 30))                 # five complete session-hours, [10:30, 15:30) ET
INF = float("inf")
RULES = {
    "A": "first-qualified; K=6 per 60-minute session-hour from 09:30; cap 5 open (frozen)",
    "B": "distributed; 1 slot per 10-minute block from 09:30; first qualified in block; no carry-over; cap 5 open",
    "C": "exogenous; 1 calendar second per 10-minute block, sha256(date|seed|C|block) over calendar seconds of "
         "the block within the frozen decision window; top-scored qualified symbol; NO_OPPORTUNITY never redrawn",
    "D": "diagnostic; no budget; no cap; qualification and cooldown frozen; excluded from every gate",
}


def decision_window(fx):
    """Frozen calendar bounds of decision seconds: history start (R + 2100 s) to the last admissible second
    (15:54:30), truncated at the fixture's last replayed second (16:02 for historical archives: no effect)."""
    return fx.session_start + HIST, min(LAST_ADMISSIBLE, fx.end)


def block_len(policy):
    return HOUR if policy == "A" else BLOCK10


def blocks(fx, policy, window=None):
    """Indices of budget blocks whose decision seconds intersect the frozen window (optionally [a, b))."""
    lo, hi = decision_window(fx)
    if window is not None:
        lo, hi = max(lo, window[0]), min(hi, window[1] - S)
    if hi < lo:
        return []
    bl = block_len(policy)
    return list(range((lo - fx.session_start) // bl, (hi - fx.session_start) // bl + 1))


def slots(fx, policy, window=None):
    """Available alert slots per observer; None for D (unbudgeted)."""
    if policy == "D":
        return None
    per = K_BUDGET if policy == "A" else 1
    return per * len(blocks(fx, policy, window))


def _h(*parts):
    return int.from_bytes(hashlib.sha256("|".join(str(x) for x in parts).encode("utf-8")).digest()[:8], "big")


def c_draws(fx):
    """Policy C decision seconds {block: t}. Calendar time only: no market state enters the draw."""
    lo, hi = decision_window(fx)
    out = {}
    for k in blocks(fx, "C"):
        a = max(fx.session_start + k * BLOCK10, lo)
        b = min(fx.session_start + (k + 1) * BLOCK10 - S, hi)
        n = (b - a) // S + 1
        out[k] = a + (_h(fx.et_date, fx.header_seed, "C", k) % n) * S
    return out


class AllocReplay(Replay):
    def __init__(self, fixture, policy, arms=None):
        if policy not in POLICIES:
            raise ValueError("policy must be one of " + ",".join(POLICIES))
        self.policy = policy
        self.draws = c_draws(fixture) if policy == "C" else {}
        self.draw_at = {t: k for k, t in self.draws.items()}
        self.no_opp = []                               # (arm, p, block, reason)
        if arms is None:
            super().__init__(fixture)
        else:
            super().__init__(fixture, arms)

    def _header(self):
        super()._header()
        if self.policy != "A":                        # A's ledger must stay byte-identical to the frozen one
            rec = {"type": "POLICY", "policy": self.policy, "rule": RULES[self.policy],
                   "classification": "RETROSPECTIVE_EXPLORATORY"}
            if self.policy == "C":
                rec["c_draws"] = {str(k): hms(t) for k, t in sorted(self.draws.items())}
            self.ledger.append(rec)

    def _slot(self, p):
        """(block key, per-block limit, active, cap) for second p."""
        if self.policy == "A":
            return (p - self.fx.session_start) // HOUR, K_BUDGET, True, CAP_OPEN
        if self.policy == "B":
            return (p - self.fx.session_start) // BLOCK10, 1, True, CAP_OPEN
        if self.policy == "C":
            return (p - self.fx.session_start) // BLOCK10, 1, p in self.draw_at, CAP_OPEN
        return None, INF, True, INF

    @staticmethod
    def _reason(admissible, qual, cands, n_open, cap, used, limit):
        if not admissible:
            return "inadmissible"
        if not qual:
            return "none_qualified"
        if not cands:
            return "qualified_all_open_or_cooling"
        if n_open >= cap:
            return "cap_open"
        if used >= limit:
            return "slot_used"
        return "unknown"

    # Same order of operations as engine.Replay.step; only the allocation lines are parameterized.
    def step(self, p):
        self._apply_until(p)
        scores = {n: self.score(n, p) for n in sorted(self.syms)}
        for n, sc in scores.items():
            self.score_log[(p, n)] = sc
        closes, issues, noopp = [], {}, []
        key, limit, active, cap = self._slot(p)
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
            used = st["budget"].get(key, 0)
            cands = [n for n in qual if n not in st["open"]
                     and not (n in st["last"] and p < st["last"][n] + COOLDOWN)]
            cands.sort(key=lambda n: (-self.arm_score(arm, scores[n]), n))
            out = []
            admissible = p + ELL + H <= CLOSE_LOCAL
            if active:
                for n in cands:
                    if not admissible or len(st["open"]) + len(out) >= cap or used + len(out) >= limit:
                        break
                    out.append(n)
                if self.policy == "C" and not out:
                    noopp.append((arm, self._reason(admissible, qual, cands, len(st["open"]), cap, used, limit)))
            issues[arm] = out
        alerted = {n for arm in self.arms for n in issues[arm]}
        for arm, n, seq, cause in closes:
            self.ledger.append({"type": "CLOSE", "t_us": self.epoch_us(p), "time": hms(p), "arm": arm,
                                "symbol": n, "ref": seq, "cause": cause})
        for arm in self.arms:
            st = self.arm[arm]
            for rank, n in enumerate(issues[arm], 1):
                st["budget"][key] = st["budget"].get(key, 0) + 1
                sc = scores[n]
                seq_next = len(self.ledger.lines)
                pool = sorted(x for x in self.syms if scores[x]["eligible"] and x not in alerted)
                i = placebo_index(self.fx.et_date, self.fx.header_seed, seq_next, len(pool))
                plc = None if i is None else pool[i]
                rec = {"type": "ALERT", "t_us": self.epoch_us(p), "time": hms(p), "arm": arm, "symbol": n,
                       "rank": rank, "score": dec(self.arm_score(arm, sc), 6), "s_a": dec(sc["s_a"], 6),
                       "dr": dec(sc["dr"], 6), "m5_bp": dec(sc["m5"], 4), "spread_bp": dec(sc["spread"], 4),
                       "n5": sc["n5"], "bn": dec(sc["bn"], 1), "bid": dec(sc["bid"], 4),
                       "ask": dec(sc["ask"], 4),
                       "budget_left": None if limit == INF else limit - st["budget"][key],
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
        for arm, reason in noopp:
            k = self.draw_at[p]
            self.no_opp.append((arm, p, k, reason))
            self.ledger.append({"type": "NO_OPPORTUNITY", "t_us": self.epoch_us(p), "time": hms(p), "arm": arm,
                                "block": k, "reason": reason, "redrawn": False})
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
        for (r, name, k) in [x for x in self.notes_pending if x[0] <= p]:
            sym = self.syms[name]
            for (seq, ell), a in sorted(self.written.items()):
                t1 = a["p"] + ell
                if a["symbol"] == name and t1 < sym.tt[k] <= t1 + H and r > t1 + H + KAPPA:
                    self.ledger.append({"type": "NOTE", "t_us": self.epoch_us(r), "time": hms(r), "ref": seq,
                                        "ell_s": ell // S, "symbol": name, "note": "late correction ignored"})
        self.notes_pending = [x for x in self.notes_pending if x[0] > p]

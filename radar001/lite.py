"""RADAR-LITE-001. Advisory reconnaissance only: no order capability of any kind.

Continuous Coinbase public WebSocket screen (reusing bb002/ORC raw format and the RADAR Feed), Alpaca quote
repricing with spread comparison and friction-adjusted plans (RADAR plan()), read-only post-entry intelligence for
external paper positions, JSON plus terminal output at every refresh. The founder places and exits orders in TradingView.

Rankings are HEURISTIC. No probability in this output is validated. Break-even is an arithmetic win-rate requirement.
"""
import argparse
from datetime import datetime, timezone
from fractions import Fraction as F
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'harness'))
from sl_pt_001i import lifecycle as life
from radar001.eligibility import inventory
from radar001.feed import Feed, demo, recording, bb
from radar001.terminal import plan, crossing, key, FEE

PAPER = 'https://paper-api.alpaca.markets'
MAX_MINUTES, MAX_BYTES, TOP_K = 240, 1 << 30, 15
LABELS = {'ranking': 'HEURISTIC: Coinbase score = move_bp - spread_bp + log1p(depth_usd) + log1p(trades); not a probability',
          'validated_probability': None,
          'breakeven_win_rate': 'arithmetic requirement under a two-outcome stop/target model; not a forecast',
          'execution': 'founder places and exits orders manually in TradingView; this tool cannot submit orders'}
STANDING = ['HALF-LIFE-001: profitable exit snapshots lasted about 1 s; manual latency likely exceeds it',
            'Coinbase signal is not an Alpaca fill; Alpaca spread can be many times wider',
            'Costs: 25 bp per side plus spread; most short moves in the record did not clear them']


class Refused(ValueError):
    pass


def S(x):
    return life.S(F(x)) if x is not None else None


def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


# ---- 1. Advisory eligibility: asset grids only; account state is disclosed, never a gate ----------------------
def advisory_policies(assets, planning_cash=F(3000)):
    rows = []
    for a in assets if isinstance(assets, list) else []:
        sym = a.get('symbol') if isinstance(a, dict) else None
        if not (isinstance(sym, str) and re.fullmatch(r'[A-Z0-9]{1,32}/USD', sym)):
            continue
        r = {k: a.get(k) for k in ('symbol', 'class', 'status', 'tradable', 'min_order_size',
                                   'min_trade_increment', 'price_increment')}
        r.update(limit_ioc=True, buy_floor_usd='10.03', sell_floor_usd='10.03')
        if a.get('max_order_size'):
            r['max_order_size'] = str(a['max_order_size'])
        rows.append(r)
    c = str(max(F(planning_cash), F(2700)))
    snap = dict(paper=True, positions=[], open_orders=[], eligible_symbols=[r['symbol'] for r in rows], assets=rows,
                account=dict(status='ACTIVE', crypto_status='ACTIVE', account_blocked=False, trading_blocked=False,
                             resolved=True, cash=c, equity=c, equity_floor='2700'))
    return inventory(snap)[1]       # {'LTC-USD': policy}; the governed equity gate is NOT applied in advisory mode


# ---- 2. Continuous bounded WebSocket source in the existing raw.jsonl format -----------------------------------
def live_source(out, minutes, keep, connect=None, public=None):
    from bb001.board import Public, utc
    if not 0 < minutes <= MAX_MINUTES:
        raise Refused(f'minutes must be 1..{MAX_MINUTES}')
    if connect is None:
        from websockets.sync.client import connect
    raw = (out / 'raw.jsonl').open('xb')
    try:
        api = (public or Public)(raw)
        api.end = time.monotonic() + 20
        products, _, state = api.get('/products')
        if state != 'ok':
            raise Refused(f'Coinbase inventory {state}')
        products = [p for p in products if isinstance(p, dict) and p.get('id') in keep]
        if not products:
            raise Refused('no Coinbase product matches an Alpaca USD pair')
        yield time.time(), products
        ids = [s for s, p in bb.universe(products).items() if p.status == 'online' and p.disabled is not True]
        end, used = time.monotonic() + minutes * 60, 0
        with connect(bb.URL, open_timeout=8, close_timeout=3, max_size=1 << 20, proxy=None) as ws:
            ws.send(json.dumps(dict(type='subscribe', product_ids=ids, channels=['matches', 'heartbeat', 'ticker'])))
            while (left := end - time.monotonic()) > 0:
                try:
                    body = ws.recv(timeout=min(left, 30))
                except TimeoutError:
                    raise Refused('no market frames for 30 s')
                now = time.time()
                line = (json.dumps(dict(received=utc(now), body=body)) + '\n').encode()
                used += len(line)
                if used > MAX_BYTES:
                    raise Refused('storage bound reached')
                raw.write(line)
                yield now, json.loads(body)
    finally:
        raw.close()


# ---- 3. Alpaca repricing, venue identity, freshness, friction-adjusted plan ------------------------------------
def alpaca_quote(symbol):
    from sl_pt_001i.live_market import LiveMarket
    from sl_pt_001i.transport import ReadOnlyTransport
    return LiveMarket(ReadOnlyTransport(), symbol=symbol).quote()      # keyless public data, GET only


def reprice(row, policy, risk, cash, quote_fn, now_ns, bar_ns):
    out = dict(symbol=policy.symbol, coinbase=dict(score=round(row['score'], 2), move_bp=round(row['move_bp'], 2),
               spread_bp=round(row['spread_bp'], 2), depth_usd=round(row['depth_usd'], 2), trades=row['trades'],
               bid=row['bid'], ask=row['ask'], quote_utc=row['quote_utc']))
    try:
        q = quote_fn(policy.symbol)
    except Exception as exc:                                     # unsupported or unavailable: refuse, never guess
        raise Refused(f'Alpaca quote unavailable: {type(exc).__name__}')
    if q.symbol != policy.symbol:
        raise Refused(f'venue identity mismatch {q.symbol!r}')
    if not 0 < q.bid < q.ask:
        raise Refused('Alpaca quote not two-sided')
    age = (now_ns - int(q.t_ns)) / life.NS
    if not 0 <= age <= policy.freshness_s:
        raise Refused(f'Alpaca quote stale ({age:.1f} s > {policy.freshness_s} s)')
    sp = float(10000 * (q.ask - q.bid) / ((q.ask + q.bid) / 2))
    out['alpaca'] = dict(bid=S(q.bid), ask=S(q.ask), spread_bp=round(sp, 2), age_s=round(age, 2),
                         spread_ratio=round(sp / row['spread_bp'], 2) if row['spread_bp'] > 0 else None)
    p = life.propose_entry('OPERATIONAL_TEST', q, bar_ns, now_ns, cash, policy)
    if p.R > cash:
        raise Refused('reservation exceeds planning cash')
    if policy.max_order_size and p.q > F(policy.max_order_size):
        raise Refused('quantity above asset maximum')
    d = plan(p, risk, policy)                                    # raises when the budget cannot cover friction
    out['plan'] = dict(entry_limit=S(d['limit']), quantity=S(d['quantity']), notional=S(d['notional']),
                       intended_loss=S(d['loss']), stop=S(d['stop']), target=S(d['target']), gain_at_target=S(d['gain']),
                       est_costs=S(d['friction']), breakeven_win_rate_pct=round(float(d['breakeven_pct']), 1),
                       fee_bp_per_side=float(FEE * 10000))
    ev, ca = [], []
    (ev if row['move_bp'] > 0 else ca).append(f"Coinbase move {row['move_bp']:+.1f} bp over the last interval")
    (ev if row['trades'] >= 5 else ca).append(f"{row['trades']} trades observed")
    (ev if row['depth_usd'] >= 10 * float(d['notional']) else ca).append(f"top depth ${row['depth_usd']:.0f} vs notional ${float(d['notional']):.2f}")
    r = out['alpaca']['spread_ratio']
    if r is not None and r >= 3:
        ca.append(f'Alpaca spread {r}x Coinbase')
    if d['friction'] >= risk / 2:
        ca.append(f"estimated costs ${float(d['friction']):.4f} use at least half the loss budget")
    out['evidence'], out['counterarguments'] = ev, ca + STANDING
    return out


# ---- 4. Read-only post-entry intelligence (external positions) -------------------------------------------------
def read_account(get):
    pos, acct = get('/v2/positions'), get('/v2/account')
    if not isinstance(pos, list) or not isinstance(acct, dict):
        raise Refused('account read failed')
    keep = {k: acct.get(k) for k in ('status', 'crypto_status', 'cash', 'equity', 'trading_blocked', 'account_blocked')}
    rows = [dict(symbol=(p.get('symbol', '')[:-3] + '/USD') if p.get('symbol', '').endswith('USD') and '/' not in p.get('symbol', '')
                 else p.get('symbol'), qty=p.get('qty'), qty_available=p.get('qty_available'),
                 avg_entry_price=p.get('avg_entry_price'), asset_class=p.get('asset_class'), side=p.get('side'))
            for p in pos if isinstance(p, dict)]
    return keep, rows


def http_get(cred):
    from sl_pt_001i.transport import ReadOnlyTransport
    t = ReadOnlyTransport(cred)

    def get(path):
        r = t.get(PAPER + path)
        if r.cls != 'OK':
            raise Refused(f'GET {path} {r.cls}')
        return r.body
    return get


def watch(positions, levels, quote_fn, now_ns):
    out = []
    for p in positions:
        sym, qty = p['symbol'], F(str(p.get('qty_available') or p.get('qty') or 0))
        row = dict(p, classification='EXTERNAL_UNGOVERNED' + (' (FD-LTC-EXT-1)' if sym == 'LTC/USD' else ''))
        try:
            q = quote_fn(sym)
            age = (now_ns - int(q.t_ns)) / life.NS
            if q.symbol != sym or not 0 < q.bid < q.ask or not 0 <= age <= 15:
                raise Refused('stale or mismatched quote')
            value = qty * q.bid * (1 - FEE)
            row.update(bid=S(q.bid), ask=S(q.ask), age_s=round(age, 2), est_value_at_bid_after_fee=S(value))
            if p.get('avg_entry_price'):
                row['est_pnl_vs_entry'] = S(value - qty * F(str(p['avg_entry_price'])))
            if sym in levels:
                lv = levels[sym]
                row.update(levels={k: S(v) for k, v in lv.items()}, state=crossing(q.bid, lv),
                           to_stop_bp=round(float(10000 * (q.bid - lv['stop']) / q.bid), 1),
                           to_target_bp=round(float(10000 * (lv['target'] - q.bid) / q.bid), 1))
        except Exception as exc:
            row['quote'] = f'REFUSED {exc}'
        out.append(row)
    return out


# ---- standing authorizations --------------------------------------------------------------------------------
def authorization(path, name, now=None):
    if path is None:
        raise Refused(f'{name} record required (--{name.lower().replace("_", "-")[3:]}-auth)')
    data = Path(path).read_bytes()
    text = data.decode('utf-8-sig')
    m = re.search(r'expires_utc:\s*(\S+)', text)
    if name not in text or not m:
        raise Refused(f'{path} is not a {name} record with expires_utc')
    if datetime.fromisoformat(m.group(1)) <= (now or datetime.now(timezone.utc)):
        raise Refused(f'{name} expired')
    return hashlib.sha256(data).hexdigest()


# ---- 5. Refresh loop, JSON and terminal --------------------------------------------------------------------
class Run:
    def __init__(self, out, risk, policies, quote_fn, account_fn=None, manual=(), levels=None, live=True,
                 poll=lambda: '', echo=print):
        self.out, self.risk, self.policies, self.quote_fn = out, risk, policies, quote_fn
        self.account_fn, self.manual, self.levels, self.live = account_fn, list(manual), levels or {}, live
        self.poll, self.echo, self.n, self.focus = poll, echo, 0, None
        self.log = out / 'lite.jsonl'

    def record(self, doc):
        line = json.dumps(doc, sort_keys=True, default=str)
        with self.log.open('a', encoding='utf-8') as f:
            f.write(line + '\n')
        (self.out / 'latest.json').write_text(json.dumps(doc, indent=1, sort_keys=True, default=str), encoding='utf-8')

    def refresh(self, feed, now_ns=None):
        self.n += 1
        rows = feed.screen(limit=None)
        now_ns = now_ns or time.time_ns()
        acct, positions = None, list(self.manual)
        if self.account_fn:
            try:
                acct, positions = self.account_fn()
            except Exception as exc:
                acct = {'read': f'REFUSED {exc}'}
        cash = F(str(acct['cash'])) if acct and acct.get('cash') else F(3000)
        cands, refused = [], []
        for row in rows[:TOP_K]:
            pol = self.policies.get(row['symbol'])
            if pol is None:
                continue
            if not self.live:
                refused.append(dict(symbol=pol.symbol, why='replay: recorded data is not current; no proposal'))
                continue
            try:
                cands.append(reprice(row, pol, self.risk, cash, self.quote_fn, now_ns, feed.bar_t()))
            except (Refused, ValueError, ZeroDivisionError) as exc:
                refused.append(dict(symbol=pol.symbol, why=str(exc)))
            if len(cands) == 5:
                break
        if self.focus and all(c['symbol'] != self.focus for c in cands):
            refused.append(dict(symbol=self.focus, why='focused candidate not proposable at this refresh'))
        doc = dict(kind='RADAR_LITE_REFRESH', n=self.n, utc=utcnow(), feed_utc=bb.utc(feed.now), labels=LABELS,
                   loss_budget=S(self.risk), universe=len(feed.rows), screened=len(rows), focus=self.focus,
                   candidates=cands, refused=refused, account=acct,
                   positions=watch(positions, self.levels, self.quote_fn, now_ns))
        self.record(doc)
        self.show(doc)
        return doc

    def show(self, d):
        e = self.echo
        e(f"\n#{d['n']} {d['utc']}  universe {d['universe']}  screened {d['screened']}  budget ${d['loss_budget']}  "
          f"HEURISTIC ranking; break-even = required win rate, not a forecast")
        for i, c in enumerate(d['candidates'], 1):
            a, p = c['alpaca'], c['plan']
            e(f" {i} {c['symbol']:<10} buy<= {p['entry_limit']:>12} qty {p['quantity']:>12} stop {p['stop']} tgt {p['target']}"
              f"  loss ${float(p['intended_loss']):.4f} cost ${float(p['est_costs']):.4f} BE {p['breakeven_win_rate_pct']}%"
              f"  spr {a['spread_bp']}bp ({a['spread_ratio']}x CB)" + ('  <FOCUS' if c['symbol'] == self.focus else ''))
            if c['counterarguments'][:-len(STANDING)]:
                e('     against: ' + '; '.join(c['counterarguments'][:-len(STANDING)]))
        if not d['candidates']:
            e(' no proposable candidate (see refused in latest.json)')
        for p in d['positions']:
            e(f" HELD {p['symbol']} {p.get('qty_available') or p.get('qty')} {p['classification']}  bid {p.get('bid', '-')}"
              f"  est P&L {p.get('est_pnl_vs_entry', '-')}  {p.get('state', '')} {p.get('quote', '')}")
        e(' keys: 1-5 focus | Q quit')

    def wait(self, feed, seconds, last):
        for _ in range(max(0, int(seconds))):
            k = self.poll()
            if k == 'Q':
                return False
            if k in '12345' and k and int(k) <= len(last):
                self.focus = last[int(k) - 1]['symbol']
                self.record(dict(kind='FOCUS', utc=utcnow(), symbol=self.focus))
                self.echo(f' focus {self.focus}')
            if not feed.advance(1):
                return False
        return True


def parse_levels(items):
    out = {}
    for s in items or ():
        m = re.fullmatch(r'([A-Z0-9]+/USD):stop=([0-9.]+):target=([0-9.]+)', s)
        if not m:
            raise Refused(f'bad --levels {s!r}')
        out[m.group(1)] = dict(stop=F(m.group(2)), target=F(m.group(3)))
    return out


def parse_positions(items):
    out = []
    for s in items or ():
        m = re.fullmatch(r'([A-Z0-9]+/USD):([0-9.]+):([0-9.]+)', s)
        if not m:
            raise Refused(f'bad --position {s!r}')
        out.append(dict(symbol=m.group(1), qty=m.group(2), qty_available=m.group(2), avg_entry_price=m.group(3),
                        source='founder-entered'))
    return out


def main(argv=None, *, quote_fn=None, connect=None, public=None, opener=None, poll=None):
    ap = argparse.ArgumentParser(description=__doc__)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--live', action='store_true', help='continuous Coinbase public WebSocket (FD-RECON-STANDING)')
    src.add_argument('--raw', type=Path, help='replay an ORC/RADAR-LITE raw.jsonl (no proposals)')
    src.add_argument('--demo', action='store_true', help='synthetic offline rehearsal')
    ap.add_argument('--assets', type=Path, help='Alpaca GET /v2/assets?asset_class=crypto JSON')
    ap.add_argument('--live-read', action='store_true', help='GET-only account/positions/assets (FD-READ-STANDING)')
    ap.add_argument('--recon-auth'); ap.add_argument('--read-auth')
    ap.add_argument('--risk', required=True, help='intended dollar loss per candidate, e.g. 0.10')
    ap.add_argument('--minutes', type=int, default=60)
    ap.add_argument('--refresh', type=int, default=30)
    ap.add_argument('--position', action='append', help='SYM/USD:QTY:AVG_PRICE (founder-entered)')
    ap.add_argument('--levels', action='append', help='SYM/USD:stop=X:target=Y (informational only)')
    ap.add_argument('--out', type=Path, default=Path.home() / 'SentinelEvidence' / 'RADAR_LITE')
    ap.add_argument('--no-open', action='store_true')
    a = ap.parse_args(argv)
    risk = F(a.risk)
    if not 0 < risk < 15 or not 10 <= a.refresh <= 600:
        raise Refused('risk must be in (0, 15) dollars and refresh 10..600 s')
    repo = Path(__file__).resolve().parents[1]
    out = (a.out / datetime.now().strftime('%Y%m%dT%H%M%S')).resolve()
    if repo in out.parents:
        raise Refused('output must be outside the repository')
    out.mkdir(parents=True)
    meta = dict(kind='RADAR_LITE_START', utc=utcnow(), argv=[x for x in (argv or sys.argv[1:])], labels=LABELS)
    cred = None
    if a.live:
        if not (sys.stdin.isatty() or poll):
            raise Refused('live operation must be attended (interactive console)')
        meta['FD-RECON-STANDING_sha256'] = authorization(a.recon_auth, 'FD-RECON-STANDING')
    if a.live_read:
        meta['FD-READ-STANDING_sha256'] = authorization(a.read_auth, 'FD-READ-STANDING')
        k, s = os.environ.get('APCA_API_KEY_ID'), os.environ.get('APCA_API_SECRET_KEY')
        if not k or not s:
            raise Refused('set APCA_API_KEY_ID and APCA_API_SECRET_KEY in this shell (never written)')
        cred = {'APCA-API-KEY-ID': k, 'APCA-API-SECRET-KEY': s}
    get = http_get(cred) if cred else None
    if a.assets:
        assets = json.loads(a.assets.read_text(encoding='utf-8-sig'))
    elif get:
        assets = get('/v2/assets?asset_class=crypto')
    elif a.demo:
        assets = json.loads((repo / 'radar001' / 'demo.json').read_text(encoding='utf-8'))['assets']
    else:
        raise Refused('supply --assets FILE or --live-read for Alpaca asset grids')
    policies = advisory_policies(assets)
    meta.update(alpaca_pairs=len(policies), ltc_record='FD-LTC-EXT-1: external TradingView paper BUY 0.30 LTC/USD @ 39.8837 '
                '(founder-reported); open/closed state taken only from reads at each refresh')
    (out / 'start.json').write_text(json.dumps(meta, indent=1, sort_keys=True), encoding='utf-8')
    if not a.no_open and os.name == 'nt':
        (opener or os.startfile)(str(out))
    keep = {k for k in policies}
    if a.live:
        source = live_source(out, a.minutes, keep, connect=connect, public=public)
    elif a.raw:
        source = recording(a.raw)
    else:
        source = demo()
    feed = Feed(source)
    run = Run(out, risk, policies, quote_fn or (alpaca_quote if a.live else (lambda s: (_ for _ in ()).throw(Refused('offline')))),
              account_fn=(lambda: read_account(get)) if get else None, manual=parse_positions(a.position),
              levels=parse_levels(a.levels), live=bool(a.live or quote_fn), poll=poll or key)
    print(f'RADAR-LITE advisory | no order capability | output {out}')
    stop = 'feed_ended'
    try:
        while feed.pending is not None:
            d = run.refresh(feed)
            if not run.wait(feed, a.refresh - 10, d['candidates']):
                stop = 'founder_quit' if feed.pending is not None else 'feed_ended'
                break
    except KeyboardInterrupt:
        stop = 'founder_interrupt'
    except (Refused, ValueError, OSError, StopIteration) as exc:
        stop = f'refused: {exc}'
    finally:
        run.record(dict(kind='RADAR_LITE_STOP', utc=utcnow(), stop=stop, refreshes=run.n))
        print(f'stopped: {stop} | {run.n} refreshes | {out}')
    return 0 if stop in ('founder_quit', 'founder_interrupt', 'feed_ended') else 2


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Refused as exc:
        sys.exit(f'REFUSED {exc}')

"""SENTINEL-LIVE-INTELLIGENCE-001-C: read-only Binance.US public market observer.

  live.py preflight                            offline checks
  live.py run --auth FILE [--clock-offset S]   one attended session (needs a founder authorization record)
  live.py verify FOLDER                        offline replay and report

One host, hard-coded. No credentials, no account, no orders, no history requests. Everything shown is an observation:
no direction, no score, no probability. Exit codes: 0 finished, 2 refused (nothing started), 10 stopped early or checks failed.
"""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import shutil
from statistics import median
import sys
import time

VERSION = 'LIVE-001-C v1'
SYMBOLS = ('BTCUSD', 'ETHUSD', 'SOLUSD')
STREAMS = tuple(f'{s.lower()}@{k}' for s in SYMBOLS for k in ('trade', 'bookTicker'))
URL = 'wss://stream.binance.us:9443/stream?streams=' + '/'.join(STREAMS)
MINUTES, MAX_BYTES, MAX_DROPS = 60, 1 << 30, 2
RESERVE = 4 << 20                       # kept back from MAX_BYTES for the ledger, page and report
SILENCE_S, PONG_S, STALL_S, GRID_S = 30, 10, 5, 5
WARMUP = 10                             # full minutes needed before a relative figure is shown
REF_USD = 3000                          # reference size for the top-of-book coverage figure; not an order size
TAKER_BP = 2.0                          # per side, https://www.binance.us/fees read 2026-12-27; maker is 0 but never assumed
NS = 1_000_000_000
GENESIS = '0' * 64
NOT_MEASURED = 'slippage, adverse selection, fill uncertainty and your own delay are NOT included'
SCOPE = 'one attended read-only session of public market data from stream.binance.us:9443 only'
LIMITS = '60 minutes, 1 GiB, 2 reconnections, no credentials, no orders'
GRANT = 'FD-LIVE-BINANCEUS-001'


class Refused(Exception):
    pass


class Drop(Exception):
    """The connection was lost. Counted, then retried within the limit."""


class Stop(Exception):
    """The session must end. No retry."""


def utc(ns):
    return datetime.fromtimestamp(ns // NS, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def r6(x):
    return None if x is None else round(x, 6)


# ---- 1. Interpretation. A pure function of the raw records, so replay must reproduce it exactly ------------------
def num(x):
    """Prices and sizes arrive as text. Anything not a finite positive number is None."""
    try:
        d = Decimal(x)
    except (InvalidOperation, TypeError, ValueError):
        return None
    return d if isinstance(x, str) and d.is_finite() and d > 0 else None


class Sym:
    def __init__(self):
        self.quote = self.u = self.tid = self.mid = self.grid_mid = self.last_quote = None
        self.trades = self.quotes = self.missing_trades = 0
        self.longest_quiet = 0.0
        self.hist = []                  # (notional, volatility) of earlier full minutes
        self.reset()

    def reset(self):
        self.w = self.sp = self.im = self.cov = self.bn = self.an = self.vol = self.rv = 0.0
        self.n = self.updates = self.rets = 0
        self.first = self.hi = self.lo = self.mid


class State:
    def __init__(self):
        self.syms = {s: Sym() for s in SYMBOLS}
        self.connected = False
        self.t0 = self.last = self.wall0 = self.wall = self.wall_mono = self.last_data = None
        self.step, self.conn_s = 0, 0.0
        self.count = Counter()
        self.lags, self.gaps, self.minutes = [], [], []
        self.open_gap = self.ack = self.stop = None

    # Durations use the monotonic clock, so a correction to the PC clock cannot distort them.
    def span(self, dt):
        """Add dt seconds of whatever quote is in force."""
        if not self.connected:
            return
        self.conn_s += dt
        for y in self.syms.values():
            if y.quote:
                b, bq, a, aq = y.quote
                y.w += dt
                y.sp += dt * 1e4 * (a - b) / ((a + b) / 2)
                y.im += dt * (bq - aq) / (bq + aq)
                y.bn += dt * b * bq
                y.an += dt * a * aq
                y.cov += dt * (min(b * bq, a * aq) >= REF_USD)

    def advance(self, m):
        out, resume = [], False
        if self.connected and m - self.last > STALL_S * NS:       # this PC paused: nothing is known about that time
            self.gaps.append(dict(kind='LOCAL_STALL', start_s=r6((self.last - self.t0) / NS), seconds=r6((m - self.last) / NS)))
            self.count['stall'] += 1
            self.blank()
            self.connected, resume = False, True
        while m >= self.t0 + (self.step + 1) * GRID_S * NS:
            edge = self.t0 + (self.step + 1) * GRID_S * NS
            self.span((edge - self.last) / NS)
            self.last = edge
            self.step += 1
            for y in self.syms.values():
                now = y.mid if y.quote else None
                if now and y.grid_mid:
                    y.rv += math.log(now / y.grid_mid) ** 2
                    y.rets += 1
                y.grid_mid = now
            if self.step % (60 // GRID_S) == 0:
                out.append(self.close(self.step // (60 // GRID_S) - 1, 60.0))
        self.span((m - self.last) / NS)
        self.last = m
        self.connected = self.connected or resume
        return out

    def blank(self):
        for y in self.syms.values():
            y.quote = y.mid = y.grid_mid = None

    def close(self, idx, seconds):
        row = dict(minute=idx, start_utc=utc(self.wall0 + idx * 60 * NS), seconds=r6(seconds), connected_s=r6(self.conn_s), symbols={})
        full = self.conn_s >= 55
        for s, y in self.syms.items():
            w = y.w
            vol = 1e4 * math.sqrt(y.rv) if y.rets >= 9 else None
            relv = relx = None
            if full and len(y.hist) >= WARMUP:
                base = median(h[0] for h in y.hist)
                vols = [h[1] for h in y.hist if h[1] is not None]
                relv = y.vol / base if base > 0 else None
                usual = median(vols) if len(vols) >= WARMUP else 0
                relx = vol / usual if vol is not None and usual > 0 else None
            row['symbols'][s] = dict(
                spread_bp=r6(y.sp / w) if w else None, bid_usd=r6(y.bn / w) if w else None, ask_usd=r6(y.an / w) if w else None,
                covers_ref_pct=r6(100 * y.cov / w) if w else None, imbalance=r6(y.im / w) if w else None,
                quoted_s=r6(w), quote_updates=y.updates, trades=y.n, volume_usd=r6(y.vol),
                displacement_bp=r6(1e4 * (y.mid / y.first - 1)) if y.mid and y.first else None,
                range_bp=r6(1e4 * (y.hi / y.lo - 1)) if y.hi and y.lo else None, volatility_bp=r6(vol),
                relative_volume=r6(relv), volatility_expansion=r6(relx),
                taker_round_trip_floor_bp=r6(2 * TAKER_BP + y.sp / w) if w else None)
            if full:
                y.hist.append((y.vol, vol))
        btc = row['symbols'][SYMBOLS[0]]['displacement_bp']
        for s in SYMBOLS:
            d = row['symbols'][s]['displacement_bp']
            row['symbols'][s]['divergence_from_btc_bp'] = None if s == SYMBOLS[0] or d is None or btc is None else r6(d - btc)
        self.conn_s = 0.0
        for y in self.syms.values():
            y.reset()
        self.minutes.append(row)
        return row

    def feed(self, rec):
        """Returns (normalized rows, minute rows closed by this record)."""
        m, w = rec['mono_ns'], rec['recv_ns']
        if self.t0 is None:
            self.t0 = self.last = m
            self.wall0 = w
        elif abs((w - self.wall) - (m - self.wall_mono)) > NS:
            self.count['clock_step'] += 1
        self.wall, self.wall_mono = w, m
        done = self.advance(m)
        if self.connected and self.last_data is not None and m - self.last_data > (SILENCE_S + PONG_S + STALL_S) * NS:
            self.count['unexplained_silence'] += 1
            self.last_data = None
        if 'event' in rec:
            return [], done + self.event(rec['event'], m)
        self.count['frames'] += 1
        self.last_data = m
        row = self.frame(rec, m)
        return [row] if row else [], done

    def end_gap(self, m):
        if self.open_gap is not None:
            self.gaps.append(dict(self.open_gap, seconds=r6((m - self.t0) / NS - self.open_gap['start_s'])))
            self.open_gap = None

    def event(self, e, m):
        k = e['kind']
        if k == 'CONNECTED':
            self.connected, self.last_data = True, m
            self.end_gap(m)
        elif k == 'DROP':
            if self.open_gap is None:
                self.open_gap = dict(kind='DISCONNECTED', why=e['why'], start_s=r6((m - self.t0) / NS))
            self.connected = False
            self.count['drops'] += 1
            self.blank()
        elif k == 'STOP':
            self.stop = e['why']
            self.end_gap(m)
            part = (m - self.t0) / NS - 60 * len(self.minutes)
            if part >= 1:
                self.close(len(self.minutes), part)['partial'] = True
                return self.minutes[-1:]
        elif k == 'QUIET_BUT_ALIVE':
            self.count['quiet_but_alive'] += 1
            self.last_data = m
        return []

    def frame(self, rec, m):
        try:
            msg = json.loads(rec['body'])
        except ValueError:
            msg = None
        if isinstance(msg, dict) and ('result' in msg or 'error' in msg):
            got = msg.get('result')
            self.ack = sorted(got) if isinstance(got, list) and all(isinstance(x, str) for x in got) else []
            return None
        d = msg.get('data', msg) if isinstance(msg, dict) else None
        if isinstance(d, dict) and d.get('e') == 'serverShutdown':
            self.count['server_shutdown'] += 1
            return None
        sym = d.get('s') if isinstance(d, dict) else None
        stream = msg.get('stream') if isinstance(msg, dict) else None
        if sym not in SYMBOLS or stream not in (f'{sym.lower()}@trade', f'{sym.lower()}@bookTicker'):
            self.count['unparsed'] += 1
            return None
        y = self.syms[sym]
        out = dict(n=rec['n'], recv_ns=rec['recv_ns'], sym=sym, flags=[])
        return self.trade(d, y, out) if stream.endswith('@trade') else self.book(d, y, out, m)

    def trade(self, d, y, out):
        p, q, tid, ev, tt = num(d.get('p')), num(d.get('q')), d.get('t'), d.get('E'), d.get('T')
        if not p or not q or not all(type(x) is int for x in (tid, ev, tt)):
            self.count['invalid'] += 1
            return None
        lag = out['recv_ns'] / 1e6 - ev
        out.update(k='T', px=d['p'], qty=d['q'], tid=tid, event_ms=ev, trade_ms=tt, lag_ms=round(lag, 3), buyer_is_maker=d.get('m'))
        if y.tid is not None and tid <= y.tid:
            out['flags'].append('REPEAT')
            self.count['repeat_trades'] += 1
            return out
        if y.tid is not None and tid > y.tid + 1:
            out['flags'].append(f'ID_JUMP_{tid - y.tid - 1}')
            y.missing_trades += tid - y.tid - 1
        y.tid = tid
        y.n += 1
        y.trades += 1
        y.vol += float(p * q)
        self.lags.append(lag)
        return out

    def book(self, d, y, out, m):
        b, bq, a, aq, u = num(d.get('b')), num(d.get('B')), num(d.get('a')), num(d.get('A')), d.get('u')
        out.update(k='Q', bid=d.get('b'), bid_qty=d.get('B'), ask=d.get('a'), ask_qty=d.get('A'), update_id=u, event_ms=None)
        if not (b and bq and a and aq) or type(u) is not int:
            self.count['invalid'] += 1
            out['flags'].append('INVALID')
            y.quote = None
            return out
        if y.u is not None and u < y.u:
            out['flags'].append('OUT_OF_ORDER')
            self.count['out_of_order'] += 1
            return out
        y.u = u
        if b >= a:
            out['flags'].append('LOCKED_OR_CROSSED')
            self.count['locked_or_crossed'] += 1
            y.quote = None
            return out
        y.quote = (float(b), float(bq), float(a), float(aq))
        y.mid = (y.quote[0] + y.quote[2]) / 2
        y.first = y.first or y.mid
        y.hi, y.lo = max(y.hi or y.mid, y.mid), min(y.lo or y.mid, y.mid)
        if y.last_quote is not None:
            y.longest_quiet = max(y.longest_quiet, (m - y.last_quote) / NS)
        y.last_quote = m
        y.updates += 1
        y.quotes += 1
        return out


# ---- 2. Custody: raw first, then normalized rows and a hash-chained ledger ---------------------------------------
class Store:
    """raw.jsonl is written before anything is interpreted. Ledger chaining follows market002/ledger.py (2c78ac2)."""
    def __init__(self, out, cap=MAX_BYTES):
        self.cap, self.used, self.n, self.seq, self.prev = cap, 0, 0, 0, GENESIS
        self.raw, self.norm, self.led = ((out / f'{x}.jsonl').open('xb') for x in ('raw', 'normalized', 'ledger'))
        self.sha, self.nsha = hashlib.sha256(), hashlib.sha256()

    def write(self, f, obj, sha=None):
        data = (canon(obj) + '\n').encode('ascii')
        try:
            f.write(data)
        except OSError:
            raise Stop('disk_write_failed')
        self.used += len(data)
        if sha:
            sha.update(data)

    def record(self, force=False, **kw):
        rec = dict(kw, n=self.n)
        if not force and self.used + 4 * len(canon(rec)) > self.cap - RESERVE:     # leaves room for its normalized row
            raise Stop('storage_limit')
        self.write(self.raw, rec, self.sha)
        self.n += 1
        return rec

    def ledger(self, kind, **body):
        body = dict(body, kind=kind, seq=self.seq, prev_hash=self.prev)
        body['hash'] = self.prev = hashlib.sha256((self.prev + '\n' + canon(body)).encode('ascii')).hexdigest()
        self.write(self.led, body)
        self.seq += 1

    def flush(self, sync=False):
        try:
            for f in (self.raw, self.norm, self.led):
                f.flush()
                if sync:
                    os.fsync(f.fileno())
        except OSError:
            raise Stop('disk_write_failed')

    def close(self):
        for f in (self.raw, self.norm, self.led):
            f.close()


# ---- 3. The session ----------------------------------------------------------------------------------------------
class Session:
    def __init__(self, out, connect, meta, minutes=MINUTES, cap=MAX_BYTES, wall=time.time_ns, mono=time.monotonic_ns,
                 sleep=time.sleep, key=lambda: '', echo=print):
        self.store, self.state = Store(out, cap), State()
        self.out, self.connect, self.wall, self.mono = out, connect, wall, mono
        self.sleep, self.key, self.echo = sleep, key, echo
        self.end = mono() + int(minutes * 60 * NS)
        self.tick = self.shown = mono() - 5 * NS
        self.drops = 0
        self.store.ledger('START', utc=utc(wall()), meta=meta)

    def put(self, force=False, **kw):
        rec = self.store.record(force, recv_ns=self.wall(), mono_ns=self.mono(), **kw)
        rows, done = self.state.feed(rec)
        for row in rows:
            self.store.write(self.store.norm, row, self.store.nsha)
        for m in done:
            self.store.ledger('MINUTE', row=m, at=rec['n'], raw_sha256=self.store.sha.hexdigest())
            self.store.flush(True)
            self.echo(line(m))
        return rec

    def event(self, kind, force=False, **kw):
        rec = self.put(force, event=dict(kw, kind=kind))
        if kind != 'TICK':
            self.store.ledger('EVENT', event=rec['event'], at=rec['n'])
            self.echo(f'  {utc(rec["recv_ns"])} {kind} {kw.get("why", "")}')

    def pulse(self):
        """Runs several times a second whether or not data arrives."""
        now = self.mono()
        if now >= self.end:
            raise Stop('duration')
        if now - self.tick >= NS:
            self.tick = now
            self.event('TICK')
            self.store.flush()
            lags = self.state.lags[-5:]
            if len(lags) == 5 and median(lags) < -1000:
                raise Stop('local_clock_behind_exchange')
            if len(lags) == 5 and min(lags) > 10000:
                raise Stop('data_over_10s_late_or_clock_ahead')
        if now - self.shown >= 5 * NS:
            self.shown = now
            page(self.out / 'live.html', self.state, self.wall(), self.end - now)
        if self.key() == 'Q':
            raise Stop('founder_quit')

    def pause(self, seconds):
        until = self.mono() + int(seconds * NS)
        while self.mono() < until:
            self.pulse()
            self.sleep(.1)

    def listen(self, ws):
        ws.send(json.dumps(dict(method='LIST_SUBSCRIPTIONS', id=1)))
        last, probe = self.mono(), None
        while True:
            self.pulse()
            try:
                body = ws.recv(timeout=.2)
            except TimeoutError:
                now = self.mono()
                if probe and probe[0].is_set():
                    self.event('QUIET_BUT_ALIVE', why=f'no data for {round((now - last) / NS)} s; server answered')
                    last, probe = now, None
                elif probe and now - probe[1] > PONG_S * NS:
                    raise Drop('no_reply_to_ping')
                elif not probe and now - last > SILENCE_S * NS:
                    probe = (ws.ping(), now)
                continue
            last, probe = self.mono(), None
            self.put(body=body if isinstance(body, str) else 'BINARY:' + bytes(body).hex())
            if self.state.ack is not None and self.state.ack != sorted(STREAMS):
                raise Stop('subscription_mismatch')
            if self.state.count['server_shutdown'] and 'serverShutdown' in body:
                raise Drop('server_shutdown')

    def attempt(self):
        from websockets.exceptions import ConnectionClosed, InvalidStatus, WebSocketException
        try:
            self.pulse()
            ws = self.connect()
            try:
                self.event('CONNECTED')
                self.listen(ws)
            finally:
                ws.close()
        except InvalidStatus as exc:                               # 401, 403, 418, 429, 451...: never argue with the venue
            raise Stop(f'http_{exc.response.status_code}')
        except ConnectionClosed as exc:
            why = f'closed_{exc.rcvd.code}' if exc.rcvd else 'closed_without_code'
        except (OSError, WebSocketException) as exc:               # includes DNS, TLS and timeouts
            why = type(exc).__name__
        except Drop as exc:
            why = str(exc)
        self.drops += 1
        self.event('DROP', why=why)
        if self.drops > MAX_DROPS:
            raise Stop('too_many_drops')
        self.pause((1, 5)[self.drops - 1])

    def run(self):
        try:
            while True:
                self.attempt()
        except Stop as exc:
            why = str(exc)
        except KeyboardInterrupt:
            why = 'founder_interrupt'
        except Exception as exc:
            why = f'internal_error_{type(exc).__name__}'
        s = self.store
        try:
            self.event('STOP', force=True, why=why)
            s.ledger('STOP', why=why, raw_sha256=s.sha.hexdigest(), normalized_sha256=s.nsha.hexdigest(), records=s.n)
            s.flush(True)
        except Stop as exc:                                        # the disk itself failed; verify will show no STOP record
            why = f'{why}; {exc}'
        s.close()
        page(self.out / 'live.html', self.state, self.wall(), 0)
        return why


# ---- 4. Display --------------------------------------------------------------------------------------------------
def f(x, d=1):
    return '-' if x is None else f'{x:,.{d}f}'


def line(m):
    return f'  min {m["minute"]:>2} up {m["connected_s"]:.0f}s | ' + ' | '.join(
        f'{s[:3]} spread {f(v["spread_bp"])}bp trades {v["trades"]} move {f(v["displacement_bp"])}bp' for s, v in m['symbols'].items())


COLUMNS = (('Spread, bp', 'spread_bp', 2), ('Bid size, $', 'bid_usd', 0), ('Ask size, $', 'ask_usd', 0),
           (f'Time both sides hold ${REF_USD:,}, %', 'covers_ref_pct', 0), ('Imbalance, -1 to 1', 'imbalance', 2), ('Trades', 'trades', 0),
           ('Volume, $', 'volume_usd', 0), ('Relative volume, x', 'relative_volume', 2), ('Move, bp', 'displacement_bp', 1),
           ('Against BTC, bp', 'divergence_from_btc_bp', 1), ('Volatility, bp', 'volatility_bp', 1),
           ('Volatility change, x', 'volatility_expansion', 2), ('Fees + spread floor, bp', 'taker_round_trip_floor_bp', 1))


def page(path, st, wall, left_ns):
    now = ''.join(
        f'<tr><td>{s}</td><td>{y.quote[0] if y.quote else "-"}</td><td>{y.quote[2] if y.quote else "-"}</td>'
        f'<td>{f((st.last - y.last_quote) / NS, 0) if y.last_quote is not None else "never"}</td><td>{y.trades}</td></tr>' for s, y in st.syms.items())
    rows = ''.join('<tr><td>%s</td><td>%s</td>%s</tr>' % (m['start_utc'][11:16], s[:3], ''.join(f'<td>{f(v[k], d)}</td>' for _, k, d in COLUMNS))
                   for m in reversed(st.minutes[-10:]) for s, v in m['symbols'].items())
    good = st.connected and not st.stop
    status = 'STOPPED: ' + st.stop if st.stop else 'FEED LIVE' if good else 'FEED LOST' if st.count['drops'] else 'CONNECTING'
    doc = f'''<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="5"><title>{html.escape(status)}</title>
<style>body{{font:15px system-ui,sans-serif;margin:20px;color:#1b1f24;background:#fff}}table{{border-collapse:collapse;margin:8px 0 20px}}
td,th{{padding:4px 10px;border-bottom:1px solid #ccd2d9;text-align:right}}th{{font-weight:600;max-width:110px}}td:first-child{{text-align:left}}
#s{{font-size:20px;font-weight:700}}.bad{{color:#b00020}}</style>
<p id="s"{'' if good else ' class="bad"'}>{html.escape(status)}</p>
<p>Written {utc(wall)}. {max(0, left_ns) // (60 * NS)} minutes left. Connection losses {st.count['drops']}. PC pauses {st.count['stall']}.</p>
<table><tr><th>Symbol</th><th>Bid</th><th>Ask</th><th>Since last quote change, s</th><th>Trades this session</th></tr>{now}</table>
<table><tr><th>UTC</th><th></th>{''.join(f'<th>{html.escape(c[0])}</th>' for c in COLUMNS)}</tr>{rows}</table>
<p>Observations only. No direction, score or probability. The floor is {2 * TAKER_BP:g} bp of taker fees plus the shown spread; {NOT_MEASURED}.
Relative figures compare with this session's own earlier minutes and appear after {WARMUP}.</p>
<script>if(!{json.dumps(bool(st.stop))}&&Date.now()-{wall // 1_000_000}>20000){{let e=document.getElementById('s');e.className='bad';e.textContent='PAGE STALE: the collector is not writing'}}</script>'''
    tmp = path.with_suffix('.tmp')
    try:
        tmp.write_text(doc, encoding='utf-8')
        os.replace(tmp, path)
    except OSError:                     # a browser may hold the file for an instant on Windows; the next write replaces it
        pass


# ---- 5. Offline replay, checks and report ------------------------------------------------------------------------
def read_ledger(path, problems):
    led, prev = [], GENESIS
    for i, text in enumerate(path.read_bytes().splitlines()):
        try:
            body = json.loads(text)
            h = body.pop('hash')
            ok = body['seq'] == i and body['prev_hash'] == prev and hashlib.sha256((prev + '\n' + canon(body)).encode('ascii')).hexdigest() == h
        except (ValueError, KeyError, TypeError, AttributeError):
            ok = False
        if not ok:
            problems.append(f'ledger line {i} does not verify')
            break
        prev = h
        led.append(body)
    return led


def verify(folder):
    folder, problems = Path(folder), []
    led = read_ledger(folder / 'ledger.jsonl', problems)
    st, sha, nsha, n, minutes, events = State(), hashlib.sha256(), hashlib.sha256(), 0, [], []
    with (folder / 'raw.jsonl').open('rb') as raw:
        for text in raw:
            try:
                rec = json.loads(text)
                if rec['n'] != n:
                    raise ValueError
                rows, done = st.feed(rec)
            except (ValueError, KeyError, TypeError):
                problems.append(f'raw line {n} is damaged or incomplete')
                break
            sha.update(text)
            for row in rows:
                nsha.update((canon(row) + '\n').encode('ascii'))
            minutes += [dict(row=m, at=n, raw_sha256=sha.hexdigest()) for m in done]
            if 'event' in rec and rec['event']['kind'] != 'TICK':
                events.append(dict(event=rec['event'], at=n))
            n += 1
    end = led[-1] if led and led[-1]['kind'] == 'STOP' else None
    if not end:
        problems.append('no STOP record: the session ended abnormally')
    elif (end['raw_sha256'], end['normalized_sha256'], end['records']) != (sha.hexdigest(), nsha.hexdigest(), n):
        problems.append('replay does not match the recorded hashes')
    if hashlib.sha256((folder / 'normalized.jsonl').read_bytes()).hexdigest() != nsha.hexdigest():
        problems.append('normalized file does not match replay')
    if [{k: x[k] for k in ('row', 'at', 'raw_sha256')} for x in led if x['kind'] == 'MINUTE'] != minutes:
        problems.append('minute figures do not match replay')
    if [{k: x[k] for k in ('event', 'at')} for x in led if x['kind'] == 'EVENT'] != events:
        problems.append('event log does not match replay')
    covered = sum(m['connected_s'] >= 55 for m in st.minutes)
    lag = median(st.lags) if st.lags else None
    offset = led[0]['meta'].get('clock_offset_s') if led else None
    checks = {
        'Replay reproduces every record and the ledger verifies': not problems,
        'Ran the full 60 minutes': st.stop == 'duration' and sum(m['seconds'] == 60 for m in st.minutes) == MINUTES,
        'At least 57 of 60 minutes covered': covered >= 57,
        'Server confirmed all six streams by name': st.ack == sorted(STREAMS),
        'Quotes received for all three symbols': all(y.quotes for y in st.syms.values()),
        'No unreadable or invalid messages': not st.count['unparsed'] and not st.count['invalid'],
        'PC clock within 1 second': offset is not None and abs(offset) <= 1 and not st.count['clock_step'],
        'No silence over 30 seconds left unexplained': not st.count['unexplained_silence'],
    }

    def med(s, k):
        v = [m['symbols'][s][k] for m in st.minutes if m['symbols'][s][k] is not None]
        return r6(median(v)) if v else None

    summary = {s: dict({k: med(s, k) for k in ('spread_bp', 'bid_usd', 'ask_usd', 'covers_ref_pct', 'volume_usd', 'volatility_bp', 'taker_round_trip_floor_bp')},
                       trades=y.trades, quote_updates=y.quotes, trade_ids_skipped=y.missing_trades, longest_quote_silence_s=r6(y.longest_quiet))
               for s, y in st.syms.items()}
    doc = dict(version=VERSION, folder=folder.name, system_check='PASS' if all(checks.values()) else 'FAIL', stop=st.stop, checks=checks, problems=problems,
               minutes_covered=covered, gaps=st.gaps, counts=dict(st.count), median_trade_delay_ms=r6(lag), clock_offset_s=offset, summary=summary,
               raw_sha256=sha.hexdigest(), meaning='A PASS says the recorder worked. It says nothing about any trading opportunity.')
    (folder / 'report.json').write_text(json.dumps(doc, indent=1, sort_keys=True), encoding='utf-8')
    (folder / 'report.md').write_text(report(doc, lag), encoding='utf-8')
    names = ('raw.jsonl', 'normalized.jsonl', 'ledger.jsonl', 'report.json', 'report.md')
    (folder / 'SHA256SUMS').write_text(''.join(f'{hashlib.sha256((folder / x).read_bytes()).hexdigest()}  {x}\n' for x in names), encoding='ascii', newline='\n')
    return doc


def report(doc, lag):
    out = [f'# Session {doc["folder"]}: system check {doc["system_check"]}', '', f'Stop reason: {doc["stop"]}. Minutes covered: {doc["minutes_covered"]} of {MINUTES}.', '']
    out += [f'- {"yes" if v else "NO"}: {k}' for k, v in doc['checks'].items()] + [f'- PROBLEM: {p}' for p in doc['problems']]
    out += ['', '## Interruptions', ''] + ([f'- {g["kind"]} at {f(g["start_s"])} s for {f(g["seconds"])} s {g.get("why", "")}' for g in doc['gaps']] or ['None.'])
    out += ['', '## Observed (medians of one-minute figures)', '', '| | ' + ' | '.join(SYMBOLS) + ' |', '|---|' + '---|' * len(SYMBOLS)]
    for name, k, d in (('Spread, bp', 'spread_bp', 2), ('Best bid size, $', 'bid_usd', 0), ('Best ask size, $', 'ask_usd', 0),
                       (f'Time both sides hold ${REF_USD:,}, %', 'covers_ref_pct', 0), ('Volume a minute, $', 'volume_usd', 0),
                       ('Volatility a minute, bp', 'volatility_bp', 1), ('Taker fees + spread, round trip, bp', 'taker_round_trip_floor_bp', 1),
                       ('Trades, total', 'trades', 0), ('Quote updates, total', 'quote_updates', 0), ('Trade IDs skipped, total', 'trade_ids_skipped', 0),
                       ('Longest time without a quote change, s', 'longest_quote_silence_s', 0)):
        out.append(f'| {name} | ' + ' | '.join(f(doc['summary'][s][k], d) for s in SYMBOLS) + ' |')
    return '\n'.join(out + ['', f'The fee and spread line is a floor: {NOT_MEASURED}.',
                            f'Median trade delay {f(lag, 0)} ms, clock error included. Quotes carry no exchange time.', '', doc['meaning'], ''])


# ---- 6. Gate -----------------------------------------------------------------------------------------------------
def code_sha():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def authorization(path, now=None):
    now = now or datetime.now(timezone.utc)
    data = Path(path).read_bytes()
    text = data.decode('utf-8-sig').splitlines()
    fields = {}
    for x in text[1:]:
        k, sep, v = x.partition(': ')
        if not sep or k in fields:
            raise Refused('authorization record is malformed')
        fields[k] = v
    want = dict(decision='AUTHORIZE', live_py_sha256=code_sha(), scope=SCOPE, limits=LIMITS)
    if text[:1] != [GRANT] or set(fields) != set(want) | {'verification_commit', 'issued_utc', 'expires_utc'} \
            or any(fields[k] != v for k, v in want.items()) or not re.fullmatch('[0-9a-f]{40}', fields['verification_commit']):
        raise Refused('authorization record does not match this exact code, scope and limits')
    try:
        a, b = (datetime.strptime(fields[k], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc) for k in ('issued_utc', 'expires_utc'))
    except ValueError:
        raise Refused('authorization times are malformed')
    if not a <= now < b <= a + timedelta(hours=8):
        raise Refused('authorization is not current')
    return hashlib.sha256(data).hexdigest(), fields['verification_commit']


def preflight(root):
    if sys.version_info < (3, 12):
        raise Refused('Python 3.12 or later is required')
    try:
        import websockets
    except ImportError:
        raise Refused('package missing: websockets 17.4')
    if websockets.__version__ != '17.4':
        raise Refused(f'websockets 17.4 is required, found {websockets.__version__}')
    root = Path(root).resolve()
    if any((p / '.git').exists() for p in (root, *root.parents)):
        raise Refused('evidence must be kept outside any Git repository')
    root.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(root).free < 3 * MAX_BYTES:
        raise Refused('less than 3 GiB of free disk space')
    return root


def keyboard():
    if os.name == 'nt':
        import msvcrt
        return msvcrt.getwch().upper() if msvcrt.kbhit() else ''
    import select
    return sys.stdin.readline().strip().upper() if select.select([sys.stdin], [], [], 0)[0] else ''


def dial():
    from websockets.sync.client import connect
    # legacy=True: one direct connection. The library must never reconnect by itself, because that would hide a gap.
    return connect(URL, proxy=None, open_timeout=8, close_timeout=2, max_size=1 << 20, legacy=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('stage', choices=('preflight', 'run', 'verify'))
    ap.add_argument('folder', nargs='?')
    ap.add_argument('--auth')
    ap.add_argument('--clock-offset', type=float)
    ap.add_argument('--root', default=str(Path.home() / 'SentinelEvidence' / 'LIVE001'))
    a = ap.parse_args(argv)
    if a.stage == 'verify':
        if not a.folder:
            raise Refused('give the session folder')
        doc = verify(a.folder)
        print((Path(a.folder) / 'report.md').read_text('utf-8'))
        return 0 if doc['system_check'] == 'PASS' else 10
    root = preflight(a.root)
    if a.stage == 'preflight':
        print('PREFLIGHT OK, offline. live.py SHA-256', code_sha())
        return 0
    if not sys.stdin.isatty():
        raise Refused('the session must be attended from an interactive window')
    if a.clock_offset is not None and not abs(a.clock_offset) <= 1:
        raise Refused('the PC clock is more than 1 second off')
    if not a.auth:
        raise Refused('a founder authorization record is required')
    auth, commit = authorization(a.auth)
    try:
        (root / f'USED_{auth[:16]}').open('x').close()
    except FileExistsError:
        raise Refused('this authorization has already been used once')
    out = root / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    out.mkdir()
    meta = dict(version=VERSION, url=URL, live_py_sha256=code_sha(), authorization_sha256=auth, verification_commit=commit,
                clock_offset_s=a.clock_offset, python=sys.version.split()[0], platform=sys.platform, limits=LIMITS)
    s = Session(out, dial, meta, key=keyboard)
    print(f'Read-only observer. Press Q to stop. Folder: {out}')
    page(out / 'live.html', s.state, time.time_ns(), s.end - time.monotonic_ns())
    if os.name == 'nt':
        try:
            os.startfile(str(out / 'live.html'))
        except OSError:
            print('Open live.html from the folder above.')
    print('stopped:', s.run())
    doc = verify(out)
    print((out / 'report.md').read_text('utf-8'))
    return 0 if doc['system_check'] == 'PASS' else 10


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Refused as exc:
        print('REFUSED:', exc)
        sys.exit(2)

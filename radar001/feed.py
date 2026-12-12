"""Read-only replay of BB inventory and ORC raw WebSocket messages."""
import json
from math import log1p
from fractions import Fraction as F
from bb002 import stream as bb
from sl_pt_001i import lifecycle as life


def demo():
    symbols = ['BTC-USD', 'ETH-USD', 'SOL-USD', 'ADA-USD', 'DOGE-USD', 'LINK-USD']
    yield 0, [dict(id=s, status='online', quote_currency='USD') for s in symbols]
    yield 0, dict(type='subscriptions', channels=[
        dict(name=n, product_ids=symbols) for n in ('matches','heartbeat','ticker')])
    for t in range(121):
        for i, s in enumerate(symbols):
            base = [50000,3000,150,1,0.1,20][i]
            price = round(base*(1 + (t if t<=10 else 10+6*((t-10)%30))*(.0002-i*.000055)),8)
            d = dict(product_id=s,time=bb.utc(t))
            if t:
                yield t, dict(d,type='match',price=price,trade_id=t,size=round(1000/base,8))
            yield t, dict(d,type='ticker',best_bid=price,best_ask=round(price+base*.0001,8),
                          best_bid_size=5000/base,best_ask_size=5000/base)
            yield t, dict(d,type='heartbeat',last_trade_id=t)


def recording(path):
    with path.open('rb') as f:
        for line in f:
            obj = json.loads(line)
            if 'path' in obj and obj.get('http') != 200:
                continue
            yield bb.timestamp(obj['received']), json.loads(obj['body'])


class Feed:
    def __init__(self, source):
        self.source = iter(source)
        _, inventory = next(self.source)
        self.rows = bb.universe(inventory)
        self.quotes = {}
        self.tickers = set()
        self.pending = next(self.source)
        self.now = self.pending[0]
        self.focus = None
        self.bar = 0
        self.horizon = None
        self.marks = {}

    def advance(self, seconds):
        end = self.now + seconds
        if self.horizon is not None and self.now < self.horizon < end:
            self.advance(self.horizon-self.now)
        while self.pending and self.pending[0] <= end:
            ts, msg = self.pending
            if ts < self.now or msg.get('type') == 'error':
                raise ValueError('feed error or reversed receive clock')
            self.now = ts
            bb.dispatch(self.rows,msg,ts)
            key = msg.get('product_id')
            if msg['type']=='subscriptions':
                self.tickers = {s for c in msg['channels'] if c['name']=='ticker'
                                for s in c.get('product_ids',[])}
            if key in self.rows and msg['type']=='ticker' and 'time' in msg:
                try:
                    b,a,u,v = [F(str(msg[n])) for n in
                               ('best_bid','best_ask','best_bid_size','best_ask_size')]
                    t = bb.timestamp(msg['time'])
                    if 0 < b < a and min(u,v)>0 and t <= ts:
                        self.quotes[key] = (life.Quote(b,a,int(t*life.NS),key.replace("-", "/")), min(b*u,a*v))
                    else:
                        self.quotes.pop(key,None)
                except (KeyError,ValueError,TypeError,ZeroDivisionError,OverflowError):
                    self.quotes.pop(key,None)
            self.pending = next(self.source,None)
        if self.pending:
            self.now = end
        if self.now == self.horizon:
            self.marks = self.quotes.copy()
        return self.pending is not None

    def clock(self):
        return int(self.now*life.NS)

    def quote(self):
        q = self.quotes[self.focus][0]
        if q.symbol != self.focus.replace("-", "/"):
            raise ValueError("quote identity mismatch")
        if not 0 <= self.clock()-q.t_ns <= bb.STALE*life.NS:
            raise ValueError('stale replay quote')
        return q

    def bar_t(self):
        return self.bar

    def sleep(self, seconds):
        self.advance(seconds)

    def screen(self, limit=5):
        self.advance(5)
        for symbol,p in self.rows.items():
            p.read(symbol,self.now)
        self.advance(5)
        self.bar = self.clock()
        self.horizon = self.now + 10
        result = []
        for s,p in self.rows.items():
            r = p.read(s,self.now)
            if (p.status!='online' or p.disabled is True or s not in self.tickers
                    or r['state']!='active' or r['move_pct'] is None or s not in self.quotes):
                continue
            q,depth = self.quotes[s]
            if not 0 <= self.clock()-q.t_ns <= bb.STALE*life.NS:
                continue
            spread = float(10000*(q.ask-q.bid)/q.mid)
            flow = r['trades']
            move = r['move_pct'] * 100
            score = move - spread + log1p(float(depth)) + log1p(flow)
            result.append(dict(symbol=s,score=score,move_bp=move,spread_bp=spread,
                               depth_usd=float(depth),trades=flow,asof=bb.utc(self.now),
                               quote_utc=bb.utc(q.t_ns/life.NS),bid=float(q.bid),ask=float(q.ask)))
        return sorted(result,key=lambda r:(-r['score'],r['symbol']))[:limit]

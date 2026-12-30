// Temporary page script. Public feeds only, nothing stored. Not infrastructure.
window.A = (() => {
  const A = { L: [], all: 0, out: [], bk: {}, bt: {}, tr: {}, px: {}, cd: {}, gaps: [], last: {}, n: { cb: 0, bus: 0 }, wait: null, stop: false };
  const STABLE = /^(USDT|USDC|DAI|PYUSD|EURC|USD1|USDS|RLUSD|TUSD|FDUSD|USDP|GUSD|PAX|BUSD)$/, J = async u => { const r = await fetch(u, { cache: 'no-store' }); if (!r.ok) throw new Error(r.status); return r.json(); };
  const lr = (a, b) => Math.log(a / b) * 1e4, mid = s => { const b = A.bk[s]; return b ? (b.b[0][0] + b.a[0][0]) / 2 : NaN; };
  const vw = (q, N = 3000) => { let n = N, z = 0; for (const [p, a] of q) { const u = Math.min(n, p * a); n -= u; z += u / p; if (n <= 0.01) break; } return n > 0.01 ? null : N / z; };
  A.mid = mid; A.vw = vw; A.lr = lr;
  const hit = k => { const n = Date.now(), l = A.last[k]; if (l && n - l > 5000) A.gaps.push([k, l, n - l]); A.last[k] = n; A.n[k]++; if (A.on) A.on(n); if (A.wait && A.wait.f(n)) { const w = A.wait; A.wait = null; w.r(); } return n; };
  A.until = (f, ms) => new Promise(r => { const e = Date.now() + ms; A.wait = { f: n => n >= e || f(n), r }; setTimeout(r, ms + 2500); });
  A.start = async () => {
    const [e, P] = await Promise.all([J('https://api.binance.us/api/v3/exchangeInfo'), J('/products')]);
    const live = e.symbols.filter(s => s.quoteAsset === 'USD' && s.status === 'TRADING').map(s => s.baseAsset), cb = new Set(P.filter(p => p.quote_currency === 'USD' && p.status === 'online').map(p => p.base_currency));
    A.all = live.length; for (const s of live) STABLE.test(s) ? A.out.push([s, 'stablecoin']) : cb.has(s) ? A.L.push(s) : A.out.push([s, 'not on Coinbase, no flow data']);
    for (const s of A.L) { A.tr[s] = []; A.px[s] = []; }
    const c = () => { const w = A.w1 = new WebSocket('wss://ws-feed.exchange.coinbase.com'); w.onopen = () => w.send(JSON.stringify({ type: 'subscribe', product_ids: A.L.map(s => s + '-USD'), channels: ['matches'] })); w.onmessage = m => { const x = JSON.parse(m.data); if (x.type !== 'match' && x.type !== 'last_match') return; const n = hit('cb'), s = x.product_id.slice(0, -4), p = +x.price; if (x.type === 'match') { A.tr[s].push([n, p, p * x.size, x.side === 'sell']); while (A.tr[s][0][0] < n - 3e5) A.tr[s].shift(); } const q = A.px[s]; q.push([n, p]); while (q.length > 2 && q[1][0] <= n - 3e5) q.shift(); }; w.onclose = () => { if (!A.stop) setTimeout(c, 500); }; };
    const b = () => { const w = A.w2 = new WebSocket('wss://stream.binance.us:9443/stream?streams=' + A.L.map(s => s.toLowerCase() + 'usd@depth20@100ms').join('/')); w.onmessage = m => { const x = JSON.parse(m.data), s = x.stream.split('@')[0].slice(0, -3).toUpperCase(), f = q => q.map(z => [+z[0], +z[1]]); if (x.data.bids.length && x.data.asks.length) { A.bk[s] = { b: f(x.data.bids), a: f(x.data.asks) }; A.bt[s] = Date.now(); } hit('bus'); }; w.onclose = () => { if (!A.stop) setTimeout(b, 500); }; };
    c(); b(); (async function k() { for (const s of A.L) { if (A.stop) return; try { A.cd[s] = (await J(`/products/${s}-USD/candles?granularity=60&_=${Date.now()}`)).slice(0, 70).sort((x, y) => x[0] - y[0]); } catch (e) {} await new Promise(r => setTimeout(r, 250)); } setTimeout(k, 20000); })();
  };
  const sg = (x, k = 0) => x == null || !isFinite(x) ? '?' : (+x.toFixed(k) > 0 ? '+' : '') + (+x.toFixed(k));
  A.row = (s, n) => { const q = A.px[s], z = q.length ? q[q.length - 1][1] : NaN, T = n / 1e3, k = A.cd[s] || [], ago = m => { const w = m <= 5 && q.filter(y => y[0] <= n - m * 6e4).pop(); if (w) return w[1]; const c = k.filter(y => y[0] + 60 <= T - m * 60 + 30).pop(); return c ? c[4] : NaN; };
    const h = k.filter(y => y[0] >= T - 3600), hi = Math.max(z, ...h.map(x => x[2])), lo = Math.min(z, ...h.map(x => x[1])), fl = ms => { let B = 0, S = 0; for (const t of A.tr[s]) if (t[0] >= n - ms) t[3] ? B += t[2] : S += t[2]; return [B + S ? (B - S) / (B + S) : NaN, B + S]; };
    const f3 = fl(18e4), f1 = fl(6e4), b = A.bk[s], by = b && vw(b.a), se = b && vw(b.b), sp = b ? lr(b.a[0][0], b.b[0][0]) : NaN;
    return { s, sp, cost: by && se ? lr(by, se) + 4 : null, r30: lr(z, ago(30)), r15: lr(z, ago(15)), r5: lr(z, ago(5)), r1: lr(z, ago(1)), pos: (z - lo) / (hi - lo) * 100, f3: f3[0], f1: f1[0], v: f3[1], nt: A.tr[s].length }; };
  A.snap = () => { const n = Date.now(), R = A.L.map(s => A.row(s, n)), ok = r => r.sp <= 25 && r.nt >= 5 && isFinite(r.r5) && isFinite(r.r30); A.T0 = n; A.E = R.filter(ok).sort((a, b) => b.v - a.v); A.ex = R.filter(r => !ok(r)).map(r => r.s + (r.sp > 25 ? ' spread ' + r.sp.toFixed(0) : !isFinite(r.sp) ? ' no book' : r.nt < 5 ? ' trades ' + r.nt : ' no history')); A.M = Object.fromEntries(A.E.map(r => [r.s, mid(r.s)]));
    const m = A.E.map(r => r.r5).sort((a, b) => a - b), md = m.length % 2 ? m[(m.length - 1) / 2] : (m[m.length / 2 - 1] + m[m.length / 2]) / 2; A.md = md;
    A.head = `SNAPSHOT ${new Date(n).toISOString().slice(0, 19)}Z. ${A.E.length} coins. 5-min median ${sg(md, 1)} bp, ${m.filter(x => x > 0).length} up, ${m.filter(x => x < 0).length} down.`;
    A.rows = A.E.map(r => `${r.s} ${r.cost ? r.cost.toFixed(0) : 'x'} ${sg(r.r30)} ${sg(r.r15)} ${sg(r.r5)} ${sg(r.r1)} ${r.pos.toFixed(0)} ${sg(r.f3, 1)} ${sg(r.f1, 1)} ${(r.v / 1e3).toFixed(0)}`); return [A.head, A.rows.join('; ')]; };
  A.enter = () => { const n = Date.now(); A.X0 = n; A.P = {}; for (const { s } of A.E) { const b = A.bk[s]; A.P[s] = { m0: mid(s), b0: b.b[0][0], a0: b.a[0][0], by: vw(b.a), se: vw(b.b), hi: 0, lo: 0 }; }
    const m5 = A.E.map(r => A.row(r.s, n).r5).sort((a, b) => a - b); A.md1 = m5[m5.length >> 1];
    A.on = t => { if (A.done) return; for (const s in A.P) { const p = A.P[s], d = lr(mid(s), p.m0); if (d > p.hi) p.hi = d; if (d < p.lo) p.lo = d; } if (t >= n + 3e5) { A.done = t; for (const s in A.P) { const p = A.P[s], b = A.bk[s]; p.m1 = mid(s); p.d = lr(p.m1, p.m0); const by = vw(b.a), se = vw(b.b); p.L = p.by && se ? (se * .9998 / (p.by * 1.0002) - 1) * 1e4 : null; p.S = p.se && by ? (p.se * .9998 / (by * 1.0002) - 1) * 1e4 - 2 : null; } } };
    return [`entry ${new Date(n).toISOString()} latency ${((n - A.T0) / 1e3).toFixed(1)}s median5m ${sg(A.md, 1)} -> ${sg(A.md1, 1)} gaps ${A.gaps.length}`, A.E.map(r => `${r.s} ${sg(lr(A.P[r.s].m0, A.M[r.s]), 1)}`).join(', ')]; };
  A.sg = sg; return A;
})();

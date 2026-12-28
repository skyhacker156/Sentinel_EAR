// Temporary page script. Record of what ran; not infrastructure.
window.OB = (() => {
  const L = ['BTC','ETH','SOL','XRP','ADA','DOGE','LINK','ZEC','HYPE','XLM','HBAR','SUI','BNB','LTC','AVAX','NEAR','BCH','PEPE'];
  const o = { L, start: 0, hunt: 0, end: 0, tr: {}, bk: {}, st: {}, g: {}, m: {}, log: [], pos: [], primary: null, gaps: [], n: { cb: 0, bus: 0 }, last: 0, base: false, seen: {} };
  for (const s of L) { o.tr[s] = []; o.st[s] = 'GRAY'; o.g[s] = 0; }
  const vw = q => { let n = 3000, z = 0; for (const [p, a] of q) { const u = Math.min(n, p * a); n -= u; z += u / p; if (n <= 0) break; } return n > 0 ? NaN : 3000 / z; };
  o.cost = s => { const b = o.bk[s]; return b ? (vw(b.a) / vw(b.b) - 1) * 1e4 + 4 : NaN; };
  const sum = x => { let B = 0, T = 0; for (const z of x) { T += z.v; if (z.b) B += z.v; } return { B, S: T - B, T, I: T ? (2 * B - T) / T : 0, d: x.length ? (x[x.length - 1].p / x[0].p - 1) * 1e4 : 0, n: x.length }; };
  o.sig = (s, now) => {
    const a = o.tr[s] = o.tr[s].filter(z => now - z.t <= 18e4), A = sum(a), C = sum(a.filter(z => now - z.t <= 6e4));
    let lo = Infinity; for (const z of a) if (z.p < lo) lo = z.p;
    const off = a.length ? (a[a.length - 1].p / lo - 1) * 1e4 : 0, M = A.T >= 5e4 && A.n >= 50, k = M && C.T >= 2e4;
    const xh = M && A.I >= .3 && A.d < 3, ab = M && A.I <= -.3 && A.d >= -3 && off >= 5, co = k && C.I >= .3 && C.d >= 3;
    return { A, C, off, M, xh, ab, co, near: (M && A.I <= -.3) || (k && C.I >= .3), cost: o.cost(s) };
  };
  o.open = (s, kind, now) => {
    const e = o.bk[s] && vw(o.bk[s].a); if (!e) return null;
    const p = { s, kind, t: now, e, bid: o.bk[s].b[0][0], stop: e * .9975, hi: -1e9, lo: 1e9, r: {}, T: { 15: e * 1.0015, 25: e * 1.0025, 40: e * 1.004 } };
    o.pos.push(p); return p;
  };
  const net = (p, x) => (x * .9998 / (p.e * 1.0002) - 1) * 1e4;
  o.track = now => { for (const p of o.pos) { if (Object.keys(p.r).length === 3) continue; const b = o.bk[p.s], q = b.b[0][0], late = now >= p.t + 9e5;
    if (!late) { const m = (q / p.e - 1) * 1e4; if (m > p.hi) { p.hi = m; p.hiT = now; } if (m < p.lo) { p.lo = m; p.loT = now; } }
    for (const k of [15, 25, 40]) { if (p.r[k]) continue;
      if (late) p.r[k] = ['EXPIRED', now, vw(b.b), net(p, vw(b.b))];
      else if (q >= p.T[k]) p.r[k] = ['WIN', now, p.T[k], net(p, p.T[k])];
      else if (q <= p.stop) p.r[k] = ['STOP', now, vw(b.b), net(p, vw(b.b))]; } } };
  o.check = now => {
    if (now < o.hunt || now > o.end) return;
    const ok = s => o.cost(s) <= 10;
    if (!o.base) { o.base = true; for (const s of L) if (ok(s)) o.open(s, 'GRAY-BASE', now); }
    for (const s of L) { const x = o.sig(s, now); o.m[s] = x;
      o.g[s] = (x.ab || x.co) && !x.xh && x.cost <= 10 ? o.g[s] + 1 : 0;
      const n = x.xh ? 'RED' : o.g[s] >= 2 ? 'GREEN' : x.near ? 'YELLOW' : 'GRAY';
      if (n !== o.st[s]) { o.log.push([now, s, o.st[s], n, +x.A.I.toFixed(2), +x.A.d.toFixed(1), +x.C.I.toFixed(2), +x.C.d.toFixed(1), Math.round(x.A.B), Math.round(x.A.S), x.ab ? 'ABS' : '', x.co ? 'CONF' : '', +x.cost.toFixed(1)]); o.st[s] = n;
        if (n === 'GREEN' && !o.primary) { o.primary = o.open(s, 'PRIMARY', now); if (o.primary) o.primary.sig = o.log[o.log.length - 1]; }
        else if (n !== 'GRAY' && ok(s) && !o.seen[s + n]) { o.seen[s + n] = 1; o.open(s, 'SHADOW-' + n, now); } } }
  };
  o.tick = now => { o.track(now); if (now - o.last >= 5000) { o.last = now; o.check(now); } if (o.wait && o.wait.f(now)) { o.wait.r(); o.wait = null; } };
  return o;
})();

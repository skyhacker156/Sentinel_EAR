// Temporary page script on top of ORDERFLOW-003's unchanged observer (OB). Not infrastructure.
window.D = (o => {
  const D = { phase: 'warm', next: Infinity, rounds: [], max: 3, HUNT: 3e5, HOR: 9e5, g: {}, tk: [], px: {}, ctx: {}, gaps: [], bt: {}, lastMsg: { cb: 0, bus: 0 } };
  const L = o.L, lr = (a, b) => Math.log(a / b) * 1e4, f = (x, n = 1) => x == null || !isFinite(x) ? 'n/a' : x.toFixed(n);
  const vw = q => { let n = 3000, z = 0; for (const [p, a] of q) { const u = Math.min(n, p * a); n -= u; z += u / p; if (n <= 0) break; } return n > 0 ? NaN : 3000 / z; };
  const fl = a => { let B = 0, S = 0; for (const z of a) z.b ? B += z.v : S += z.v; const T = B + S; return { B, S, T, n: a.length, I: T ? (B - S) / T : 0, d: a.length ? lr(a[a.length - 1].p, a[0].p) : 0 }; };
  D.trade = (s, now, p) => { const a = D.px[s] = D.px[s] || []; a.push([now, p]); while (a.length > 2 && a[1][0] <= now - 3e5) a.shift(); };
  D.med = now => { const c = []; for (const s of L) { const a = D.px[s]; if (a && a[0][0] <= now - 3e5) c.push(lr(a[a.length - 1][1], a[0][1])); } c.sort((x, y) => x - y); const n = c.length; return n ? { n, m: n % 2 ? c[(n - 1) / 2] : (c[n / 2 - 1] + c[n / 2]) / 2, up: c.filter(x => x > 0).length, dn: c.filter(x => x < 0).length } : { n: 0, m: 0, up: 0, dn: 0 }; };
  D.eval = (s, now, mk) => {
    const a = o.tr[s].filter(z => now - z.t <= 18e4), A = fl(a), C = fl(a.filter(z => now - z.t <= 6e4));
    let lo = Infinity, hi = 0; for (const z of a) { lo = Math.min(lo, z.p); hi = Math.max(hi, z.p); }
    const q = a.length ? a[a.length - 1].p : NaN, offLo = lr(q, lo), offHi = lr(hi, q), M = A.T >= 5e4 && A.n >= 50, k = M && C.T >= 2e4;
    const sa = M && A.I <= -.3 && A.d >= -3 && offLo >= 5, bc = k && C.I >= .3 && C.d >= 3;
    const ba = M && A.I >= .3 && A.d <= 3 && offHi >= 5, sc = k && C.I <= -.3 && C.d <= -3;
    const up = sa || bc, dn = ba || sc, cost = o.cost(s), w = [];
    if (!M) w.push('flow too thin to measure'); if (!(cost <= 10)) w.push('cost above 10 bp');
    if (M && !up && !dn) w.push('no signal either way'); if (up && dn) w.push('signals conflict');
    const dir = up && !dn ? 1 : dn && !up ? -1 : 0;
    if (dir && dir * mk.m <= -3) w.push('market moving against it'); if (dir && dir * A.d >= 15) w.push('late: already moved 15 bp in 3 minutes');
    return { s, A, C, offLo, offHi, M, sa, bc, ba, sc, cost, w, raw: w.length ? 0 : dir };
  };
  const cases = (x, mk) => { const c = D.ctx[x.s] || {}, B = [], S = [];
    if (x.sa) B.push(`selling absorbed (I3 ${f(x.A.I, 2)}, price ${f(x.A.d)} bp)`); if (x.bc) B.push(`buying confirmed (I60 ${f(x.C.I, 2)}, ${f(x.C.d)} bp)`);
    if (x.ba) S.push(`buying absorbed (I3 ${f(x.A.I, 2)}, price ${f(x.A.d)} bp)`); if (x.sc) S.push(`selling confirmed (I60 ${f(x.C.I, 2)}, ${f(x.C.d)} bp)`);
    for (const [v, t, u] of [[x.A.I * 100, .1, 'flow 3m %'], [x.C.I * 100, .1, 'flow 60s %'], [x.A.d, .1, 'price 3m bp'], [mk.m, .1, 'market 5m bp'], [c.r15, .1, '15m bp'], [c.r60, .1, '1h bp'], [c.r240, .1, '4h bp']]) if (v >= t) B.push(`${u} +${f(v)}`); else if (v <= -t) S.push(`${u} ${f(v)}`);
    return [B.join('; ') || 'none', S.join('; ') || 'none']; };
  // both sides are opened for every eligible coin at every cutoff, so inverses are never selected afterwards
  D.open = (r, s, side, now, tag) => { const b = o.bk[s], e = side > 0 ? vw(b.a) : vw(b.b); const p = { r, s, side, tag, t: now, e, up: e * 1.0025, dn: e * .9975, mfe: -1e9, mae: 1e9, path: [], res: null }; D.tk.push(p); return p; };
  D.net = (p, x) => p.side > 0 ? (x * .9998 / (p.e * 1.0002) - 1) * 1e4 : (p.e * .9998 / (x * 1.0002) - 1) * 1e4 - 2;
  D.track = now => { for (const p of D.tk) { if (p.res) continue; const b = o.bk[p.s], q = p.side > 0 ? b.b[0][0] : b.a[0][0], ex = vw(p.side > 0 ? b.b : b.a), late = now >= p.t + D.HOR, m = p.side * lr(q, p.e);
    if (!late) { if (m > p.mfe) { p.mfe = m; p.mfeT = now; } if (m < p.mae) { p.mae = m; p.maeT = now; } }
    while (p.path.length < 15 && now >= p.t + (p.path.length + 1) * 6e4) p.path.push(+m.toFixed(1));
    const T = p.side > 0 ? p.up : p.dn, S = p.side > 0 ? p.dn : p.up;
    if (late) p.res = ['EXPIRED', now, ex]; else if (p.side * (q - T) >= 0) p.res = ['WIN', now, T]; else if (p.side * (q - S) <= 0) p.res = ['LOSS', now, ex];
    if (p.res) p.net = D.net(p, p.res[2]); } };
  const lastPx = () => Object.fromEntries(L.filter(s => D.px[s]).map(s => [s, D.px[s][D.px[s].length - 1][1]]));
  D.cut = (now, why, X, mk) => { const r = { n: D.rounds.length + 1, start: D.hs, cut: now, why, mk, px0: lastPx(), coins: [], orig: null, neu: null, later: null };
    for (const s of L) { const x = X[s]; if (!(x.cost <= 10)) continue; const call = x.raw && D.g[s] * x.raw >= 2 ? x.raw : 0, w = [...x.w]; if (!call && !w.length) w.push('signal not yet held for two checks');
      const [bull, bear] = cases(x, mk), orig = o.st[s] === 'GREEN' ? 'LONG' : 'NO TRADE', b = o.bk[s];
      r.coins.push({ s, call: call > 0 ? 'LONG' : call < 0 ? 'SHORT' : 'ABSTAIN', orig, origState: o.st[s], bull, bear, abstain: w.join('; ') || (call > 0 ? bear : bull), bid: b.b[0][0], ask: b.a[0][0], bookAge: now - (D.bt[s] || 0), buy: vw(b.a), sell: vw(b.b), cost: +x.cost.toFixed(1) });
      D.open(r.n, s, 1, now, 'CUT'); D.open(r.n, s, -1, now, 'CUT');
      if (call && !r.neu) r.neu = s; if (orig === 'LONG' && !r.orig) r.orig = s; }
    D.rounds.push(r); D.phase = 'hold'; };
  D.check = now => { const mk = D.med(now), X = {};
    for (const s of L) { const x = X[s] = D.eval(s, now, mk); D.g[s] = !x.raw ? 0 : (D.g[s] || 0) * x.raw > 0 ? D.g[s] + x.raw : x.raw; }
    if (D.phase === 'warm' && now >= D.next) { D.phase = 'hunt'; D.hs = now; }
    if (D.phase === 'hunt') { const t = L.some(s => X[s].cost <= 10 && (o.st[s] === 'GREEN' || (X[s].raw && Math.abs(D.g[s]) >= 2)));
      if (t) D.cut(now, 'signal', X, mk); else if (now >= D.hs + D.HUNT) D.cut(now, 'no signal in 5 minutes', X, mk); return; }
    if (D.phase === 'hold') { const r = D.rounds[D.rounds.length - 1];
      if (!r.orig && !r.later && now <= r.start + D.HUNT) { const s = L.find(s => o.st[s] === 'GREEN' && X[s].cost <= 10); if (s) { r.later = s; D.open(r.n, s, 1, now, 'ORIG-LATER'); D.open(r.n, s, -1, now, 'ORIG-LATER-INV'); } }
      if (now >= r.cut + D.HOR) { r.px1 = lastPx(); r.end = now; const v = Object.keys(r.px0).map(s => lr(r.px1[s], r.px0[s])).sort((a, b) => a - b); r.move = +v[v.length >> 1].toFixed(1); D.phase = D.rounds.length >= D.max ? 'done' : 'hunt'; D.hs = now; } } };
  const bt = o.tick; let seen = 0;
  o.tick = now => { D.track(now); bt(now); if (o.last !== seen) { seen = o.last; D.check(now); } };
  D.go = now => { o.hunt = now; o.end = Infinity; o.base = true; o.primary = {}; o.open = () => null; D.next = now + 3e5; };
  D.wait = (c, ms) => new Promise(r => { const e = Date.now() + ms; o.wait = { f: n => n >= e || c(), r }; setTimeout(r, ms + 3000); });
  return D;
})(window.OB);

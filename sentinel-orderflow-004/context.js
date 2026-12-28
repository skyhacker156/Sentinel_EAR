// Temporary page script, added to ORDERFLOW-003's unchanged observer (OB).
((o) => {
  o.px = {}; o.B = { per: {}, st: {}, log: [], primary: null, clock: 0, ctx: null, ctxLog: [], hold: [] };
  const B = o.B, baseCheck = o.check;
  o.tickPx = (id, t, m) => { const a = o.px[id] = o.px[id] || []; a.push([t, m]); while (a.length > 2 && a[1][0] <= t - 3e5) a.shift(); };
  o.chg = (id, now) => { const a = o.px[id]; if (!a) return null; let z = null; for (const x of a) { if (x[0] <= now - 3e5) z = x; else break; } return z ? (a[a.length - 1][1] / z[1] - 1) * 1e4 : null; };
  const elig = () => o.L.filter(s => o.cost(s) <= 10);
  const match = (p, k, now) => { for (const s of elig()) if (s !== p.s) o.open(s, 'MATCH-' + k, now); };
  o.check = now => {
    const hadA = o.primary; baseCheck(now);
    if (now < o.hunt || now > o.end) return;
    if (!hadA && o.primary) match(o.primary, 'A', now);
    if (now >= o.hunt + B.clock * 18e4) { B.clock++; for (const s of elig()) o.open(s, 'CLOCK', now); }
    const c = Object.keys(o.px).map(i => o.chg(i, now)).filter(x => x !== null).sort((x, y) => x - y), n = c.length;
    if (!n) return;
    const med = n % 2 ? c[(n - 1) / 2] : (c[n / 2 - 1] + c[n / 2]) / 2, adv = c.filter(x => x > 0).length / n;
    const dir = med >= 3 ? 'UP' : med <= -3 ? 'DOWN' : 'FLAT'; B.ctx = { n, med, adv, dir };
    if (!B.ctxLog.length || now - B.ctxLog[B.ctxLog.length - 1][0] >= 6e4) B.ctxLog.push([now, +med.toFixed(1), +adv.toFixed(2), dir]);
    for (const s of o.L) {
      const x = o.m[s], raw = (x.ab || x.co) && !x.xh && x.cost <= 10;
      if (!raw) { if (B.per[s]) B.hold.push([s, B.per[s], now - B.per[s]]); B.per[s] = 0; } else if (!B.per[s]) B.per[s] = now;
      const h = raw ? now - B.per[s] : 0, ch = o.chg(s + '-USD', now), rs = ch === null ? null : ch - med;
      const miss = [h < 3e4 && 'persist', dir === 'DOWN' && 'market', adv < .5 && 'breadth', !(rs >= 0) && 'strength'].filter(Boolean);
      const st = x.xh ? 'RED' : raw ? (miss.length ? 'YELLOW' : 'GREEN') : 'GRAY', key = st + (st === 'YELLOW' ? miss.join('+') : '');
      if (key !== (B.st[s] || 'GRAY')) { B.log.push([now, s, st, st === 'YELLOW' ? miss.join('+') : '', Math.round(h / 1e3), rs === null ? null : +rs.toFixed(1)]); B.st[s] = key;
        if (st === 'GREEN' && !B.primary) { B.primary = o.open(s, 'PRIMARY-B', now); if (B.primary) { B.primary.sig = { s, h, rs, ...B.ctx, ab: x.ab, co: x.co, B: x.A.B, S: x.A.S, I: x.A.I, d: x.A.d, I60: x.C.I, d60: x.C.d, cost: x.cost }; match(B.primary, 'B', now); } } }
    }
  };
})(window.OB);

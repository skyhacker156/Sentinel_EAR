// Synthetic checks only. Mirror = reciprocal prices, swapped aggressor side, swapped book sides.
const fs = require('fs'), vm = require('vm'), as = require('assert');
const mk = () => { const w = {}; const c = vm.createContext({ window: w, Math, Object, Date, Promise, setTimeout, Infinity, NaN, isFinite }); vm.runInContext(fs.readFileSync('observer.js', 'utf8'), c); c.OB = w.OB; vm.runInContext(fs.readFileSync('neutral.js', 'utf8'), c); return w; };
let seed = 1; const R = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const count = { LONG: 0, SHORT: 0, ABSTAIN: 0 }, res = {}; let flips = 0, vetoDiff = 0, origL = 0, later = 0;
for (let k = 1; k <= 60; k++) { seed = k * 7919; const a = mk(), b = mk(), S = ['BTC', 'ETH', 'SOL'], p = {}, dr = {}; S.forEach(s => p[s] = 100); a.D.go(0); b.D.go(0);
  const book = (w, s, q, n, inv) => { const B = [[q * .9999, 1e6]], A = [[q * 1.0001, 1e6]]; w.OB.bk[s] = inv ? { b: [[1e4 / A[0][0], 1e6]], a: [[1e4 / B[0][0], 1e6]] } : { b: B, a: A }; w.D.bt[s] = n; };
  let common = 0; for (let t = 500; t < 4.2e6; t += 500) { if (t % 60000 === 500) { common = (R() - .5) * .00012; S.forEach(s => dr[s] = (R() - .5) * 1.6); }
    for (const s of S) { p[s] *= 1 + common / 3 + (R() - .5) * .0003; const buy = R() < .5 + dr[s] / 2, v = 200 + R() * 2000; for (const [w, inv] of [[a, 0], [b, 1]]) { const q = inv ? 1e4 / p[s] : p[s]; book(w, s, p[s], t, inv); w.OB.tr[s].push({ t, p: q, v, b: inv ? !buy : buy }); w.D.trade(s, t, q); w.OB.tick(t); } } if (a.D.phase === 'done' && b.D.phase === 'done') break; }
  // evaluate mirror property directly at many states, independent of the original arm's trigger
  const F = { LONG: 'SHORT', SHORT: 'LONG', ABSTAIN: 'ABSTAIN' };
  a.D.rounds.forEach((r, i) => { const q = b.D.rounds[i]; r.coins.forEach(c => { count[c.call]++; if (c.orig === 'LONG') origL++; }); if (r.later) later++;
    if (q && q.cut === r.cut) r.coins.forEach((c, j) => { flips++; as.equal(q.coins[j].call, F[c.call]); }); else vetoDiff++; });
  for (const t of a.D.tk) { as(t.res); res[t.side + t.res[0]] = (res[t.side + t.res[0]] || 0) + 1; as(t.res[1] - t.t <= 9e5 + 1000); }
}
// signal-level mirror at random states
let sig = 0, nz = 0; for (let k = 0; k < 4000; k++) { seed = 13 + k * 104729; const a = mk0(), S = 'BTC', tr = [], tm = []; let p = 100; const bias = R(), d = (R() - .5) * .0002; for (let i = 0; i < 80; i++) { p *= 1 + d + (R() - .5) * .0001; const by = R() < bias, v = 1000 + R() * 500; tr.push({ t: 1000 + i * 2200, p, v, b: by }); tm.push({ t: 1000 + i * 2200, p: 1e4 / p, v, b: !by }); }
  const m = (R() - .5) * 12; a.OB.bk[S] = { b: [[99.99, 1e6]], a: [[100.01, 1e6]] }; a.OB.tr[S] = tr; const x = a.D.eval(S, 178000, { m }).raw; a.OB.tr[S] = tm; const y = a.D.eval(S, 178000, { m: -m }).raw; as(x === -y); sig++; if (x) nz++; }
function mk0() { return mk0.c = mk0.c || mk(); }
// path grading
{ const w = mk(), o = w.OB, D = w.D, bk = (b, a) => o.bk.BTC = { b: [[b, 1e6]], a: [[a, 1e6]] }; bk(100, 100.01); const l = D.open(1, 'BTC', 1, 0, 'x'), s = D.open(1, 'BTC', -1, 0, 'x'); bk(99.75, 99.76); D.track(1000); as.equal(l.res[0], 'LOSS'); as.equal(s.res, null); bk(99.74, 99.75); D.track(2000); as.equal(s.res[0], 'WIN'); as(Math.abs(s.net - (25.06 - 4 - 2)) < .1, s.net); as(Math.abs(l.net + 30) < .2, l.net); }
console.log({ count, origL, later, roundsCompared: flips, roundsWithDifferentCutoff: vetoDiff, signalMirror: sig, nonzero: nz, res });

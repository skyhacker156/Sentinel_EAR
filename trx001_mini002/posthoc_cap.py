"""POST-HOC cap check for TRX-001-MINI-002 (declared after results; fits nothing).
Regenerates the identical World B worlds (generator loop copied verbatim from mini002.py, only
logging eps, the uncapped value and the capped y) and reports on fold-0 test pairs: share of
outcomes at the 120 cap, realized mean |eps|, and the cap-aware irreducible MAE
mean(|min(120, f + eps) - f|) when predicting the uncapped median f."""
import sys, json, time, hashlib
import numpy as np
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
from math import exp
sys.path.insert(0, '.')
from mini002 import seed_of, EXCLUDED
def check(k):
    start = time.monotonic()
    SEED = seed_of(k)
    start = time.monotonic()
    days = [datetime(2024, 1, 1) + timedelta(days=i) for i in range(366)]

    def minute(day, zone):
        return int(day.replace(tzinfo=ZoneInfo(zone)).timestamp() // 60)

    bos, phx, noise, impair = [np.random.Generator(np.random.PCG64(x))
                               for x in np.random.SeedSequence(SEED).spawn(4)]

    def background(rng):
        down = False
        for m in range(240, 1410, 5):
            if rng.random() < (.12 if down else .035):
                down = not down
            yield m, int(rng.integers(42, 95) if down else rng.integers(0, 12))

    host, place, pairs, labels, gen = [], [], [], {}, {}
    prev = []
    for di, day in enumerate(days):
        base = minute(day, 'America/New_York')
        west = minute(day, 'America/Phoenix')
        u_day = float(impair.choice([0.5, 1.0, 1.5]))           # World B: hidden = True
        for m, y in background(phx):
            place.append((west + m, west + m + y, None))
        events = [(base + m, base + m + y, None) for m, y in background(bos)]
        turns = []
        for j in range(220):
            m = 300 + (j * 1040) // 220 + int(bos.integers(0, 4))
            r = int(bos.integers(2, 46))
            carrier = 'C%02d' % int(bos.integers(0, 13))
            key = f'BOS|{day.date()}|{carrier}|{j:03}|BOS|XXX|{m//60:02}{m%60:02}'
            turns.append((base + m - r, key, base + m, carrier, m // 60))
        carry = [e for e in prev if e[1] >= base - 600]
        for t, key, s, carrier, hour in sorted(turns):
            b = sum(a < t <= g for a, g, _ in events)
            r = s - t
            eps = int(noise.integers(-7, 8))
            y = 7 + min(85, 3 * b) + (46 - r) // 4 + eps
            kk = sum(max(0, g - a - 15) * exp(-(t - g) / 180)
                     for a, g, _ in carry + events if t - 360 <= g <= t - 61)
            imp = min(20, int(u_day * kk / 100))
            raw = y + imp
            y = min(120, raw)
            assert 0 <= y <= 120 and r + y >= 1
            events.append((s, s + y, key))
            if (day.month, day.day) not in EXCLUDED:
                pairs.append((key, t, r, carrier, hour, day.isoweekday(), day.month,
                              day.isocalendar().week, di))
                labels[key] = (y, b)
                gen[key] = (eps, raw, y, day.isocalendar().week, imp)
        host.extend(events)
        prev = events

    rows = [gen[p[0]] for p in pairs]
    eps = np.array([r[0] for r in rows]); raw = np.array([r[1] for r in rows]); y = np.array([r[2] for r in rows])
    wk = np.array([r[3] for r in rows]); te = wk % 4 == 0
    f = raw[te] - eps[te]
    imp = np.array([r[4] for r in rows])
    return dict(k=k, n_test=int(te.sum()), I_mean_test=float(imp[te].mean()), share_capped=float((raw[te] > 120).mean()),
                mean_abs_eps=float(np.abs(eps[te]).mean()),
                cap_aware_floor=float(np.abs(y[te] - f).mean()), seconds=time.monotonic() - start)
if __name__ == '__main__':
    out = [check(k) for k in (1, 2, 3)]
    print(json.dumps(out, indent=1))
    json.dump(out, open('posthoc_cap.json', 'w'), indent=1)

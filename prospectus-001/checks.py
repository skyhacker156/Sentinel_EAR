"""Checks behind PROSPECTUS.md. Standard library only. Synthetic inputs except LEARN (forecasts committed in a5a75b4)."""
import itertools, math, random
from collections import Counter

# --- E1 envelope: loss D grows at v*w; size w falls at most r per second; optional single jump J*w
def size_limit(R, v, r, J=0.0):
    """Largest w with v*w^2/(2r) + J*w <= R."""
    return max(0.0, (r / v) * (-J + math.sqrt(J * J + 2 * v * max(R, 0) / r)))

def run(rule, v, r=.5, cap=.20, J=0.0, jump_at=None, T=20, dt=1e-3):
    D, w, worst = 0.0, min(1.0, rule(0.0)), 0.0
    for k in range(int(T / dt)):
        t = min(1.0, rule(D))
        w = max(w - r * dt, t) if w > t else min(w + r * dt, t)
        D += v * w * dt
        if jump_at is not None and k == int(jump_at / dt): D += J * w
        worst = max(worst, D)
    return worst

def e1():
    cap, r = .20, .5
    print("E1  v     stop-at-cap  formula  braking")
    for v in (.02, .05, .10, .15):
        naive = run(lambda D: 1.0 if D < cap else 0.0, v)
        brake = run(lambda D: size_limit(cap - D, v, r), v)
        print(f"    {v:.2f}  {naive:.4f}       {cap+v/(2*r):.4f}   {brake:.4f}")
    v, J = .15, .05
    times = [i / 4 for i in range(0, 41)]
    a = max(run(lambda D: size_limit(cap - D, v, r), v, J=J, jump_at=t) for t in times)
    b = max(run(lambda D: size_limit(cap - D, v, r, J), v, J=J, jump_at=t) for t in times)
    print(f"    one 5% jump, worst of {len(times)} times: braking {a:.4f}, braking with jump allowance {b:.4f}")

# --- E2 overlapping windows: dF = F60(t) - F60(t-10)
def e2(W=60, lag=10, thr=.15, n=20000, seed=1):
    print(f"E2  even volume: dF = (lag/W)*(new - dropped); needed new - dropped >= {thr*W/lag:.2f} of a possible 2")
    rng = random.Random(seed); s1 = s2 = 0.0
    for _ in range(n):
        x = [rng.choice((-1, 1)) for _ in range(2 * W)]
        now = sum(x[W:]) / W
        s1 += (now - sum(x[W - lag:2 * W - lag]) / W) ** 2; s2 += (now - sum(x[:W]) / W) ** 2
    print(f"    SD ratio, overlapping to separate windows: {math.sqrt(s1/s2):.3f}; theory {math.sqrt(lag/W):.3f}")

# --- E3 formula defects in s3/claudemath.md
def H(rows):
    n = len(rows); return -sum(c / n * math.log2(c / n) for c in Counter(rows).values())
def e3(n=200000, seed=1):
    print("E3  SM = phi * dphi * (1-eta), eta=.2")
    for a, b in ((.3, .6), (-.3, -.6)): print(f"    phi {a:+.1f} -> {b:+.1f}: SM {b*(b-a)*.8:+.3f}")
    s = [abs(sum(q)) / 5 for q in itertools.product((-1, 1), repeat=5)]
    print(f"    P(CAI >= .8) for five coin flips: {sum(x>=.8 for x in s)/len(s):.4f}")
    rng = random.Random(seed); y = [0]
    for _ in range(n): y.append(y[-1] if rng.random() < .8 else 1 - y[-1])
    yt, yp, xp = y[1:], y[:-1], y[:-1]            # info series = copy of price, so it adds nothing
    doc = H(yt) + H(xp) - H(list(zip(yt, xp)))
    te = H(list(zip(yt, yp))) + H(list(zip(yp, xp))) - H(list(zip(yt, yp, xp))) - H(yp)
    print(f"    formula as written {doc:.3f} bits; transfer entropy {abs(te):.3f} bits")

# --- E4 value of agreement: with probability c all m share one draw, else independent
def e4():
    print("E4  P(right | all three agree)")
    for p in (.55, .60, .70):
        out = []
        for c in (0, .25, .5, 1):
            a = c * p + (1 - c) * p ** 3; b = c * (1 - p) + (1 - c) * (1 - p) ** 3; out.append(f"c={c}: {a/(a+b):.3f}")
        print(f"    p={p:.2f}  " + "  ".join(out))
    A  = [39,46,40,43,43,39,36,45,54,35,32,36,49,45,45,53]
    A2 = [37,44,36,39,40,35,32,43,54,32,29,34,49,45,45,53]
    print(f"    LEARN A vs A2: same side {sum((a>50)==(b>50) for a,b in zip(A,A2))}/16, mean gap {sum(abs(a-b) for a,b in zip(A,A2))/16:.1f} points")

if __name__ == "__main__": e1(); e2(); e3(); e4()

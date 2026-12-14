"""CGD-001-V: exact absorbing-boundary computation (stdlib only).

Wealth after w wins and l losses is W0*(1+b*f)^w*(1-f)^l, so the state (w, l)
is sufficient; absorption is checked after every trade (>= U target, <= L floor).
Optional: cost kappa in R units (win pays b-kappa, loss costs 1+kappa) and
lag-1 outcome persistence rho (two-state Markov chain, stationary win prob p).
Run: python cgd001.py
"""
EPS = 1e-9


def run(p, f, b=1.5, cost=0.0, rho=0.0, N=100, U=150.0, L=75.0, W0=100.0):
    up, dn = 1 + (b - cost) * f, 1 - (1 + cost) * f
    pww, pwl = p + rho * (1 - p), p * (1 - rho)
    alive, pT, pF = {(0, 0, None): 1.0}, 0.0, 0.0
    for _ in range(N):
        nxt = {}
        for (w, l, last), pr in alive.items():
            pw = p if last is None else (pww if last == "W" else pwl)
            for dw, dl, q, lab in ((1, 0, pw, "W"), (0, 1, 1 - pw, "L")):
                W, m = W0 * up ** (w + dw) * dn ** (l + dl), pr * q
                if W >= U - EPS:
                    pT += m
                elif W <= L + EPS:
                    pF += m
                else:
                    k = (w + dw, l + dl, lab)
                    nxt[k] = nxt.get(k, 0.0) + m
        alive = nxt
    return pT, pF, 1 - pT - pF


if __name__ == "__main__":
    for p in (0.40, 0.45, 0.50, 0.55):
        for f in (0.01, 0.02, 0.05, 0.10, 0.20):
            t, fl, u = run(p, f)
            print(f"p={p:.2f} f={f:.2f} target={t:.6f} floor={fl:.6f} unresolved={u:.6f}")

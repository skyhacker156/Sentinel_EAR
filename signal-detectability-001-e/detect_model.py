"""Reference model for SIGNAL-DETECTABILITY-001-E. Synthetic only; no data, no network.

Environment = participation N (1..256). At each of T=8 independent times,
K ~ Binomial(N, q), q = 0.5; K = 0 gives no observation. Given K > 0 the
observation is Y_t = s_t + Gaussian noise with variance
V(N, K) = N(1 + rho(N-1)) + c_meas/K.

Reference detector (recovered by reconstruction, not stated in the dispatch):
the detector does not see K. It alarms if any usable Y_t exceeds c_N, where c_N
makes the false-alarm probability over the whole window exactly 5%.
"""
import numpy as np
from scipy.optimize import brentq, linprog
from scipy.stats import binom, norm

T = 8
ALPHA = 0.05
NS = np.arange(1, 257)
NAMES = ("original", "weak", "decaying", "collective")


def per_obs_alpha():
    return 1.0 - (1.0 - ALPHA) ** (1.0 / T)


def signals(N):
    """The four dispatch signals in environment N."""
    t = np.arange(T)
    return {
        "original": np.full(T, 4.0),
        "weak": np.full(T, 2.0),
        "decaying": 4.0 * np.exp(-t / 2.0),
        "collective": np.full(T, N / 4.0),
    }


class Env:
    """One environment: K distribution, noise scale and calibrated threshold."""

    def __init__(self, N, rho, c_meas=16.0, q=0.5):
        k = np.arange(1, N + 1)
        self.N = N
        self.pk = binom.pmf(k, N, q)                       # sums to 1 - P(K=0)
        self.sd = np.sqrt(N * (1.0 + rho * (N - 1)) + c_meas / k)
        target = per_obs_alpha()
        if self.pk.sum() <= target:
            raise ValueError("availability too low to spend the false-alarm budget")
        hi = 50.0 * self.sd.max()
        self.c = brentq(lambda c: self.pk @ norm.sf(c / self.sd) - target, -hi, hi, xtol=1e-12)

    def per_obs(self, s):
        """P(alarm at one time) for each mean in s."""
        s = np.atleast_1d(np.asarray(s, dtype=float))
        return norm.sf((self.c - s[:, None]) / self.sd[None, :]) @ self.pk

    def detect(self, signal):
        """Window detection probability for length-T means."""
        return float(1.0 - np.prod(1.0 - self.per_obs(signal)))

    def delay(self, signal):
        """Expected first-alarm time in 1..T; a missed event counts as T+1."""
        return float(1.0 + np.cumprod(1.0 - self.per_obs(signal)).sum())

    def slope(self):
        """d(per-observation alarm probability)/d(amplitude) at amplitude 0."""
        return float(self.pk @ (norm.pdf(self.c / self.sd) / self.sd))


def environments(rho, c_meas=16.0, q=0.5, ns=NS):
    return [Env(int(N), rho, c_meas, q) for N in ns]


def curves(envs):
    """Exact detection probability per environment for each dispatch signal."""
    return {k: np.array([e.detect(signals(e.N)[k]) for e in envs]) for k in NAMES}


def probe_select(curve, reps, episodes, rng):
    """Pick the environment with the best empirical 'original'-probe rate; score exactly."""
    p = curve["original"]
    hits = rng.binomial(episodes, p, size=(reps, len(p)))
    chosen = np.argmax(hits + rng.random(hits.shape) * 0.5, axis=1)   # random tie-break
    return {k: float(v[chosen].mean()) for k, v in curve.items()}, chosen


def minimax_regret(perf):
    """Minimax expected regret. perf[j, i] = detection of scenario j in environment i.

    Returns (q, value): q is a distribution over environments."""
    J, I = perf.shape
    cost = np.r_[np.zeros(I), 1.0]
    res = linprog(cost, A_ub=np.c_[-perf, -np.ones(J)], b_ub=-perf.max(axis=1),
                  A_eq=np.r_[np.ones(I), 0.0][None, :], b_eq=[1.0],
                  bounds=[(0, None)] * I + [(None, None)], method="highs")
    if not res.success:
        raise RuntimeError(res.message)
    return res.x[:I], float(res.x[-1])


def envelope_scenarios(envs, lo, hi):
    """Worst cases for signals whose amplitude in each environment is anywhere in [lo, hi]:
    scenario m puts hi in environment m and lo everywhere else."""
    low = np.array([e.detect(np.full(T, lo)) for e in envs])
    perf = np.tile(low, (len(envs), 1))
    np.fill_diagonal(perf, [e.detect(np.full(T, hi)) for e in envs])
    return perf


def unrestricted_minimax(envs):
    """Limit case: a signal of arbitrarily large strength confined to one environment.

    Detection then tends to P(at least one usable time) = 1 - P(K=0)^T there and stays
    at ALPHA elsewhere. The minimax rule equalizes (1 - q_m) * gain_m over its support;
    environments whose whole gain is below the value get q_m = 0."""
    gain = np.array([1.0 - (1.0 - e.pk.sum()) ** T for e in envs]) - ALPHA
    keep = np.ones(len(envs), dtype=bool)
    while True:
        value = (keep.sum() - 1) / np.sum(1.0 / gain[keep])
        drop = keep & (gain < value)
        if not drop.any():
            break
        keep &= ~drop
    q = np.where(keep, 1.0 - value / gain, 0.0)
    return q, float(value)

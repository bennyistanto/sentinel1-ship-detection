"""Tail of z = (X - mean)/sd for speckle models, by Monte Carlo and exact gamma tails."""
import numpy as np
from scipy import stats
rng = np.random.default_rng(1)
N = 20_000_000
for L in (4.4, 3.4):
    g = stats.gamma(L, scale=1 / L)
    sd = np.sqrt(1 / L)
    print(f"single channel, gamma L={L}: sd/mean {sd:.3f}; " + ", ".join(
        f"P(z>{t}) {g.sf(1 + t * sd):.1e}" for t in (5, 10, 20, 80)) + f"; z at 1e-6: {(g.isf(1e-6) - 1) / sd:.1f}")
    a = rng.gamma(L, 1 / L, N); b = rng.gamma(L, 1 / L, N); p = a * b
    sdp = np.sqrt((1 + 1 / L) ** 2 - 1)
    zp = (p - 1) / sdp
    print(f"  product of two independent: sd/mean {sdp:.3f} (MC {p.std():.3f}); " + ", ".join(
        f"P(z>{t}) {(zp > t).mean():.1e}" for t in (5, 10, 20)) + f"; z at 1e-6 {np.quantile(zp, 1 - 1e-6):.1f}; max z in {N:.0e}: {zp.max():.1f}")
    # cap at 6 dB (4 x mean) as pass 2 does: sd of capped ring pixels
    pc = np.minimum(p, 4.0); ac = np.minimum(a, 4.0)
    print(f"  cap at 4 x mean: share capped product {(p > 4).mean():.2e}, sd capped {pc.std():.3f} vs {p.std():.3f}"
          f" (z inflated x{p.std() / pc.std():.3f}); single channel capped share {(a > 4).mean():.2e}")
# K distribution (gamma texture x gamma speckle), shape nu
for nu in (1.0, 3.0, 10.0):
    L = 4.4
    k = rng.gamma(nu, 1 / nu, N) * rng.gamma(L, 1 / L, N)
    zk = (k - 1) / k.std()
    print(f"K, L={L}, nu={nu}: sd/mean {k.std():.2f}; " + ", ".join(f"P(z>{t}) {(zk > t).mean():.1e}" for t in (5, 10, 20)))

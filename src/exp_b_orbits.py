"""Experiment B: are any exoplanet period ratios 'too exact' or 'too coded' for natural dynamics?

Data: NASA Exoplanet Archive pscomppars (data/pscomppars.csv; one row per planet, default parameter set).

Tests
  B1 exactness: for adjacent pairs, offset Delta = (P2/P1)/(p/q) - 1 from the nearest low-order rational
     (q <= 7, p - q <= 3).  Count pairs with |Delta| < eps for eps in 1e-2..1e-5 and compare with two nulls:
       N1 'shuffle': periods drawn from other systems of the same multiplicity (pure chance alignment)
       N2 'ratio-resample': adjacent ratios drawn from the empirical ratio distribution, smoothed by a log-normal
           jitter of 3% (keeps the broad shape incl. resonance pile-ups at the 3% scale, destroys finer structure).
     Natural migration produces resonances with |Delta| ~ 1e-3 - 3e-2 (TRAPPIST-1, Kepler-223, TOI-178).
     The anomaly we look for is |Delta| consistent with zero at the 1e-5 level, i.e. far tighter than libration.
  B2 coded chains: systems (>=3 planets with periods) in which EVERY period is an integer multiple (n<=30) of the
     innermost within tolerance, or the chain of adjacent nearest rationals forms an arithmetic/prime/Fibonacci
     pattern.  Compared with N1/N2.
  B3 equal spacing: dispersion of log period ratios in >=4-planet systems vs N2 (natural 'peas in a pod' expected).
Validation
  - known resonant chains must be flagged at the 1e-2/1e-3 level (TRAPPIST-1, Kepler-223, TOI-178, HD 110067,
    Kepler-60, K2-138, TOI-1136);
  - injections: replace the outer member of random real pairs by an exact p/q multiple, perturbed by the catalogued
    measurement error, and measure recovery at each eps as a function of period precision.
"""
import json, sys
from fractions import Fraction
import numpy as np, pandas as pd

rng = np.random.default_rng(20261219)
df = pd.read_csv("data/pscomppars.csv")
df = df[np.isfinite(df.pl_orbper) & (df.pl_orbper > 0)].copy()
df["sigP"] = np.nanmean(np.abs(df[["pl_orbpererr1", "pl_orbpererr2"]].values), axis=1)
systems = {h: g.sort_values("pl_orbper") for h, g in df.groupby("hostname") if len(g) >= 2}

FRACS = sorted({Fraction(p, q) for q in range(1, 8) for p in range(q + 1, q + 4)} |
               {Fraction(n, 1) for n in range(2, 11)})
FR = np.array([float(f) for f in FRACS])


def nearest(r):
    """nearest low-order rational to each ratio r; returns (index, Delta)"""
    r = np.atleast_1d(r)
    lr = np.log(r)[:, None] - np.log(FR)[None, :]
    k = np.argmin(np.abs(lr), axis=1)
    return k, r / FR[k] - 1


def pairs_of(per_list):
    out = []
    for P in per_list:
        P = np.sort(P)
        out.append(P[1:] / P[:-1])
    return np.concatenate(out) if out else np.array([])


# ---------- real pairs ----------
rows = []
for h, g in systems.items():
    P = g.pl_orbper.values; s = g.sigP.values
    for i in range(len(P) - 1):
        r = P[i + 1] / P[i]
        sr = r * np.sqrt(np.nan_to_num(s[i] / P[i]) ** 2 + np.nan_to_num(s[i + 1] / P[i + 1]) ** 2)
        k, d = nearest(r)
        rows.append(dict(host=h, inner=g.pl_name.values[i], outer=g.pl_name.values[i + 1], P1=P[i], P2=P[i + 1],
                         ratio=r, sig_ratio=sr, frac=str(FRACS[k[0]]), delta=d[0],
                         sig_delta=sr / FR[k[0]], method=g.discoverymethod.values[i + 1],
                         has_err=bool(np.isfinite(s[i]) and np.isfinite(s[i + 1]) and s[i] > 0 and s[i + 1] > 0)))
pairs = pd.DataFrame(rows)
pairs = pairs[pairs.ratio <= 10.5]          # rational grid only meaningful here
EPS = [1e-2, 3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5]

# ---------- nulls ----------
by_mult = {}
for h, g in systems.items():
    by_mult.setdefault(len(g), []).append(g.pl_orbper.values)
allP_by_mult = {m: np.concatenate(v) for m, v in by_mult.items()}
emp_lr = np.log(pairs.ratio.values)


def null_N1():
    out = []
    for m, plist in by_mult.items():
        pool = allP_by_mult[m]
        for _ in plist:
            out.append(rng.choice(pool, m, replace=False))
    return out


def null_N2(jit=0.03):
    out = []
    for m, plist in by_mult.items():
        for P in plist:
            p0 = np.min(P)
            lr = rng.choice(emp_lr, m - 1) + rng.normal(0, jit, m - 1)
            out.append(p0 * np.exp(np.concatenate([[0], np.cumsum(lr)])))
    return out


def count_eps(ratios):
    ratios = ratios[(ratios > 1) & (ratios <= 10.5)]
    _, d = nearest(ratios)
    return np.array([(np.abs(d) < e).sum() for e in EPS]), len(ratios)


real_counts, nreal = count_eps(pairs.ratio.values)
NSIM = 300
sims = {"N1": [], "N2": []}
for _ in range(NSIM):
    for nm, f in (("N1", null_N1), ("N2", null_N2)):
        c, n = count_eps(pairs_of(f()))
        sims[nm].append(c * nreal / max(n, 1))
B1 = {"n_pairs": int(nreal), "eps": EPS, "real": real_counts.tolist()}
for nm in sims:
    a = np.array(sims[nm])
    B1[nm + "_mean"] = a.mean(0).round(2).tolist()
    B1[nm + "_p_ge"] = [float((a[:, j] >= real_counts[j]).mean()) for j in range(len(EPS))]

# precision-aware 'too exact' list: |Delta| < 1e-4 and also within 3 sigma of zero with sigma < 1e-4
pairs["z_exact"] = np.abs(pairs.delta) / pairs.sig_delta
tight = pairs[(np.abs(pairs.delta) < 3e-4)].sort_values(by="delta", key=np.abs)

# ---------- B2 coded chains ----------
def harmonic(P, tol=2e-3, nmax=30):
    x = np.sort(P) / np.min(P)
    n = np.round(x)
    return bool(np.all(n <= nmax) and np.all(np.abs(x / n - 1) < tol) and len(P) >= 3)


def chain_pattern(P, tol=5e-3):
    P = np.sort(P); r = P[1:] / P[:-1]
    k, d = nearest(r)
    if len(r) < 2 or np.any(np.abs(d) > tol):
        return None
    return [str(FRACS[i]) for i in k]


def b2_counts(plist):
    h = sum(harmonic(P) for P in plist if len(P) >= 3)
    ch = [chain_pattern(P) for P in plist if len(P) >= 3]
    ch = [c for c in ch if c]
    same = sum(len(set(c)) == 1 for c in ch)
    return h, len(ch), same


real_plist = [g.pl_orbper.values for g in systems.values()]
b2_real = b2_counts(real_plist)
b2_sims = {"N1": np.array([b2_counts(null_N1()) for _ in range(NSIM)]),
           "N2": np.array([b2_counts(null_N2()) for _ in range(NSIM)])}
harm_list = [h for h, g in systems.items() if len(g) >= 3 and harmonic(g.pl_orbper.values)]
chain_list = {h: chain_pattern(g.pl_orbper.values) for h, g in systems.items()
              if len(g) >= 3 and chain_pattern(g.pl_orbper.values)}
B2 = {"labels": ["harmonic_all_integer_multiples(tol2e-3,n<=30)", "all_adjacent_within5e-3_of_rational",
                 "all_adjacent_same_rational"], "real": list(map(int, b2_real))}
for nm, a in b2_sims.items():
    B2[nm + "_mean"] = a.mean(0).round(3).tolist()
    B2[nm + "_p_ge"] = [float((a[:, j] >= b2_real[j]).mean()) for j in range(3)]
B2["harmonic_systems"] = harm_list
B2["chains"] = chain_list

# ---------- B3 equal spacing ----------
def disp(plist):
    v = []
    for P in plist:
        if len(P) >= 4:
            lr = np.diff(np.log(np.sort(P)))
            v.append(np.std(lr) / np.mean(lr))
    return np.array(v)


d_real = disp(real_plist)
d_n2 = np.array([np.median(disp(null_N2())) for _ in range(NSIM)])
B3 = {"n_systems": int(len(d_real)), "median_cv_real": float(np.median(d_real)),
      "median_cv_N2_mean": float(d_n2.mean()), "p_N2_le_real": float((d_n2 <= np.median(d_real)).mean()),
      "most_regular": sorted([(h, float(np.std(np.diff(np.log(g.pl_orbper.values))) /
                                    np.mean(np.diff(np.log(g.pl_orbper.values)))))
                              for h, g in systems.items() if len(g) >= 4], key=lambda t: t[1])[:8]}

# ---------- validation ----------
known = ["TRAPPIST-1", "Kepler-223", "TOI-178", "HD 110067", "Kepler-60", "K2-138", "TOI-1136"]
val = {}
for h in known:
    if h in systems:
        sub = pairs[pairs.host == h]
        val[h] = {"n_pairs": int(len(sub)), "abs_delta": np.abs(sub.delta).round(5).tolist(),
                  "fracs": sub.frac.tolist(), "chain_flag": h in chain_list}
inj = []
good = pairs[pairs.has_err & (pairs.ratio < 4)].reset_index(drop=True)
for _ in range(3000):
    row = good.iloc[rng.integers(len(good))]
    f = FRACS[rng.integers(len(FRACS))]
    if float(f) > 4:
        continue
    srel = row.sig_ratio / row.ratio
    r_inj = float(f) * (1 + rng.normal(0, srel))
    _, d = nearest(r_inj)
    inj.append((srel, abs(d[0])))
inj = np.array(inj)
bins = [0, 1e-6, 1e-5, 1e-4, 1e-3, 1]
comp = {}
for lo, hi in zip(bins[:-1], bins[1:]):
    m = (inj[:, 0] >= lo) & (inj[:, 0] < hi)
    comp[f"sig_rel[{lo:g},{hi:g})"] = {"n": int(m.sum()),
                                       **{f"rec_eps{e:g}": float((inj[m, 1] < e).mean()) if m.sum() else None
                                          for e in (1e-3, 1e-4, 1e-5)}}
prec = good.sig_ratio / good.ratio
out = dict(B1=B1, B2=B2, B3=B3, validation_known=val, injection_completeness=comp,
           pair_precision_quantiles={q: float(np.quantile(prec, q)) for q in (0.1, 0.5, 0.9)},
           n_systems=len(systems))
json.dump(out, open("results/exp_b_summary.json", "w"), indent=1, default=str)
pairs.sort_values(by="delta", key=np.abs).to_csv("results/exp_b_pairs.csv", index=False)
tight.to_csv("results/exp_b_tightest.csv", index=False)
print(json.dumps({k: out[k] for k in ("B1", "B3", "injection_completeness", "pair_precision_quantiles")}, indent=1))
print("B2", {k: v for k, v in B2.items() if k != "chains"})
print(tight[["host", "frac", "ratio", "delta", "sig_delta", "z_exact", "method"]].head(25).to_string())
print(json.dumps(val, indent=0))

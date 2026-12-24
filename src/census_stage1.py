"""Census stage 1: every near-Earth-asteroid pair with similar orbits, short arcs included, with a randomised control.

Sample: all NEAs in the JPL SBDB (data/sbdb_nea_2026-12-24.json, 43,495 objects, elements + 1-sigma uncertainties).
Pairs: KD-tree pre-filter in (q, e, 2 sin(i/2)) with radius 0.04, then the exact Southworth-Hawkins D_SH.
Uncertainty: sigma_D from linear propagation of each object's element sigmas (diagonal; correlations ignored), so a
short-arc pair can be judged against its own errors.
Duplicate check: mean longitude lambda = Omega + omega + M propagated two-body to a common epoch (JD 2461200.5);
a pair with tiny D_SH *and* |dlambda| within the propagated along-track uncertainty may be one object designated twice
(flag possible_duplicate).
Control: 20 realisations with every object's node Omega randomised (the C3 primary control); counts of pairs below
each D threshold, overall and by arc class (both arcs >= 30 d; at least one < 30 d).
Output: results/census/stage1_pairs.csv (D < 0.05), results/census/stage1_summary.json
"""
import json, os
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "census"); os.makedirs(OUT, exist_ok=True)
EP = 2461200.5
THR = [0.002, 0.005, 0.01, 0.02, 0.03, 0.05]


def load():
    d = json.load(open(os.path.join(ROOT, "data/sbdb_nea_2026-12-24.json")))
    df = pd.DataFrame(d["data"], columns=d["fields"])
    num = ["a", "e", "i", "om", "w", "ma", "epoch", "q", "H", "data_arc", "n_obs_used", "moid", "sigma_e", "sigma_q", "sigma_i",
           "sigma_om", "sigma_w", "sigma_ma", "sigma_a"]
    for c in num:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["a", "e", "i", "om", "w", "ma", "q", "epoch"]).reset_index(drop=True)
    df = df[(df.e < 1) & (df.a > 0)].reset_index(drop=True)
    df["full_name"] = df.full_name.str.strip()
    for c in ["sigma_e", "sigma_q", "sigma_i", "sigma_om", "sigma_w"]:
        df[c] = df[c].fillna(df[c].median() * 100)   # missing sigma -> treat as very uncertain
    n = 0.9856076686 / df.a ** 1.5   # deg/day
    df["lam"] = (df.om + df.w + df.ma + n * (EP - df.epoch)) % 360
    # along-track sigma at EP: dominated by sigma_a -> sigma_n * dt, plus sigma_ma
    sig_n = 1.5 * n * df.sigma_a.fillna(df.a * 1e-2) / df.a
    df["sig_lam"] = np.hypot(df.sigma_ma.fillna(10), sig_n * np.abs(EP - df.epoch))
    return df


def dsh(A, B):
    """Southworth-Hawkins D for arrays of element tuples (q, e, i, om, w in deg)."""
    q1, e1, i1, O1, w1 = A; q2, e2, i2, O2, w2 = B
    I1, I2 = np.radians(i1), np.radians(i2); dO = np.radians(O2 - O1)
    cosI = np.cos(I1) * np.cos(I2) + np.sin(I1) * np.sin(I2) * np.cos(dO)
    I21 = np.arccos(np.clip(cosI, -1, 1))
    pi21 = np.radians(w2 - w1) + 2 * np.arcsin(np.clip(np.cos((I2 + I1) / 2) * np.sin(dO / 2) / np.maximum(np.cos(I21 / 2), 1e-12), -1, 1))
    D2 = (e2 - e1) ** 2 + (q2 - q1) ** 2 + (2 * np.sin(I21 / 2)) ** 2 + ((e2 + e1) / 2 * 2 * np.sin(pi21 / 2)) ** 2
    return np.sqrt(D2)


def pairs(df, om=None, r=0.04):
    X = np.c_[df.q, df.e, 2 * np.sin(np.radians(df.i) / 2)]
    P = cKDTree(X).query_pairs(r, output_type="ndarray")
    O = df.om.values if om is None else om
    E = lambda idx: (df.q.values[idx], df.e.values[idx], df.i.values[idx], O[idx], df.w.values[idx])
    D = dsh(E(P[:, 0]), E(P[:, 1]))
    return P, D


def sigma_D(df, P, D):
    """Numerical propagation: perturb each element of each member by its sigma, add in quadrature."""
    base = lambda idx: [df.q.values[idx], df.e.values[idx], df.i.values[idx], df.om.values[idx], df.w.values[idx]]
    sig = {"q": "sigma_q", "e": "sigma_e", "i": "sigma_i", "om": "sigma_om", "w": "sigma_w"}
    var = np.zeros(len(P))
    for side in (0, 1):
        for k, name in enumerate(["q", "e", "i", "om", "w"]):
            A = base(P[:, 0]); B = base(P[:, 1])
            tgt = A if side == 0 else B
            tgt[k] = tgt[k] + df[sig[name]].values[P[:, side]]
            var += (dsh(A, B) - D) ** 2
    return np.sqrt(var)


if __name__ == "__main__":
    df = load()
    long_arc = (df.data_arc.fillna(0) >= 30).values
    P, D = pairs(df)
    keep = D < 0.05; P, D = P[keep], D[keep]
    sD = sigma_D(df, P, D)
    both_long = long_arc[P[:, 0]] & long_arc[P[:, 1]]
    dl = np.abs((df.lam.values[P[:, 1]] - df.lam.values[P[:, 0]] + 180) % 360 - 180)
    sl = np.hypot(df.sig_lam.values[P[:, 0]], df.sig_lam.values[P[:, 1]])
    out = pd.DataFrame(dict(obj1=df.full_name.values[P[:, 0]], obj2=df.full_name.values[P[:, 1]], D_SH=D, sigma_D=sD,
                            dlambda_deg=dl, sigma_dlambda_deg=sl,
                            H1=df.H.values[P[:, 0]], H2=df.H.values[P[:, 1]], arc1_d=df.data_arc.values[P[:, 0]], arc2_d=df.data_arc.values[P[:, 1]],
                            cc1=df.condition_code.values[P[:, 0]], cc2=df.condition_code.values[P[:, 1]],
                            a=df.a.values[P[:, 0]], e=df.e.values[P[:, 0]], i=df.i.values[P[:, 0]], both_arcs_ge30d=both_long))
    out["possible_duplicate"] = (out.D_SH < 0.003) & (out.dlambda_deg < 3 * out.sigma_dlambda_deg + 0.5)
    out = out.sort_values("D_SH").reset_index(drop=True)
    out.to_csv(os.path.join(OUT, "stage1_pairs.csv"), index=False)
    real = {lab: [int(((D < t) & m).sum()) for t in THR] for lab, m in (("all", np.ones(len(D), bool)), ("both_ge30d", both_long), ("short", ~both_long))}
    rng = np.random.default_rng(7); ctl = {k: [] for k in real}
    for k in range(20):
        Pc, Dc = pairs(df, om=rng.uniform(0, 360, len(df)))
        bl = long_arc[Pc[:, 0]] & long_arc[Pc[:, 1]]
        for lab, m in (("all", np.ones(len(Dc), bool)), ("both_ge30d", bl), ("short", ~bl)):
            ctl[lab].append([int(((Dc < t) & m).sum()) for t in THR])
        print("control", k, flush=True)
    summ = dict(n_nea=int(len(df)), n_long_arc=int(long_arc.sum()), thresholds=THR, real=real,
                control_mean={k: np.mean(v, 0).round(2).tolist() for k, v in ctl.items()},
                control_max={k: np.max(v, 0).tolist() for k, v in ctl.items()},
                n_possible_duplicates=int(out.possible_duplicate.sum()))
    json.dump(summ, open(os.path.join(OUT, "stage1_summary.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))
    print(out.head(40).to_string())

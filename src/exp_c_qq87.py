"""Robustness check for the L5-tadpole candidate (2005 QQ87): longer integration (+-YEARS), smaller step, and a fuller
planetary model (Mercury, Venus, EMB, Mars, Jupiter, Saturn).  Validation objects: 2010 TK7, 2020 XL5 (known L4 Earth
Trojans) and 2002 AA29 (known horseshoe/quasi-satellite)."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, "src")
import exp_c_coorbital_integrate as C
C.M.update({"Mercury": 1.660114e-7, "Mars": 3.227156e-7, "Saturn": 2.858860e-4})
C.EL.update({"Mercury": (0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593,
                         0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081),
             "Mars": (1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891,
                      0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343),
             "Saturn": (9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448,
                        -0.00125060, -0.00050991, 0.00193609, 1220.49401213, -0.41897216, -0.28867794)})
YEARS = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
DT = 0.2
targets = "2005 QQ87|2010 TK7|2020 XL5|2002 AA29"
d = json.load(open("data/sbdb_neo.json"))
df = pd.DataFrame(d["data"], columns=d["fields"])
r = df[df.full_name.str.contains(targets)].reset_index(drop=True)
el = np.array([[float(x[c]) for c in ["a", "e", "i", "om", "w", "ma"]] for _, x in r.iterrows()]).T
ep = float(r.epoch.iloc[0])
names = list(C.M)
iE = names.index("EMB") + 1
P = np.array([C.planet_state(n, ep)[0] for n in names]); V = np.array([C.planet_state(n, ep)[1] for n in names])
m = np.array([C.M[n] for n in names]) * C.GM_SUN
Ps = -(m[:, None] * P).sum(0) / C.GM_SUN; Vs = -(m[:, None] * V).sum(0) / C.GM_SUN
gm = np.r_[C.GM_SUN, m]
res = {}
for sgn in (1, -1):
    bp = np.vstack([Ps, P + Ps]); bv = np.vstack([Vs, V + Vs])
    tp, tv = C.kep2cart(*el, C.GM_SUN); xp = tp + Ps; xv = tv + Vs
    h = sgn * DT
    def acc(bp, xp):
        dB = bp[None] - bp[:, None]; rB = np.linalg.norm(dB, axis=-1) + np.eye(len(bp))
        aB = (gm[None, :, None] * dB / rB[..., None] ** 3).sum(1)
        dX = bp[None] - xp[:, None]; rX = np.sqrt((dX ** 2).sum(-1) + 1e-10)
        return aB, (gm[None, :, None] * dX / rX[..., None] ** 3).sum(1)
    aB, aX = acc(bp, xp)
    ser = []
    every = int(365.25 / DT)
    for k in range(int(YEARS * 365.25 / DT)):
        bv += .5 * h * aB; xv += .5 * h * aX; bp += h * bv; xp += h * xv
        aB, aX = acc(bp, xp); bv += .5 * h * aB; xv += .5 * h * aX
        if k % every == 0:
            lp, _ = C.mean_long(xp - bp[0], xv - bv[0], C.GM_SUN)
            le, _ = C.mean_long((bp[iE] - bp[0])[None], (bv[iE] - bv[0])[None], C.GM_SUN + gm[iE])
            ser.append(((lp - le + 180) % 360) - 180)
    res[sgn] = np.array(ser)
S = np.vstack([res[-1][::-1], res[1]])
yrs = np.r_[-np.arange(len(res[-1]))[::-1], np.arange(len(res[1]))]
out = {}
for j, nm in enumerate(r.full_name.str.strip()):
    s = S[:, j]
    # windows of 500 yr: min/max per window to show regime changes
    win = [(int(yrs[a]), float(s[a:a + 500].min()), float(s[a:a + 500].max())) for a in range(0, len(s), 500)]
    out[nm] = dict(min=float(s.min()), max=float(s.max()), mean=float(s.mean()), windows=win)
json.dump(out, open(f"results/exp_c4_robust_{YEARS}yr.json", "w"), indent=1)
pd.DataFrame(S, columns=r.full_name.str.strip()).assign(year=yrs).iloc[::5].to_csv(
    f"results/exp_c4_robust_{YEARS}yr_series.csv", index=False)
print(json.dumps(out, indent=1))

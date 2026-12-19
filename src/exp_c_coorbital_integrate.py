"""C4: classify Earth co-orbital candidates by integrating the resonant angle dlam = lambda - lambda_Earth.

Model: Sun + Venus + Earth-Moon barycentre + Jupiter as massive bodies integrated self-consistently (N-body, 4+1),
test particles = all NEOs with |a - 1| < 0.02 au and arc >= 30 d at the common SBDB epoch.  Kick-drift-kick leapfrog
in heliocentric->barycentric coordinates, dt = 0.25 d, +-300 yr.  This is a classification tool, not an ephemeris:
close Earth encounters are handled crudely (softening 1e-4 au), and objects with encounters < 0.01 au are labelled
'encounter-dominated'.
Classes from the dlam(t) series:
   tadpole (Trojan): dlam never crosses 0 or 180 and its mean |dlam| lies in 30-110 deg
   quasi-satellite: |dlam| < 90 throughout and mean near 0
   horseshoe: crosses 180 never, crosses 0... (sweeps between the L3 side, avoids 0)
   transient/other.
Validation: 2010 TK7 (Ushas) and 2020 XL5 must come out tadpole; Kamo'oalewa quasi-satellite/horseshoe; 2002 AA29
and 2015 SO2 horseshoe/QS (published).
"""
import json
import numpy as np, pandas as pd

GM_SUN = 2.9591220828559115e-4   # au^3/d^2
M = {"Venus": 2.447838e-6, "EMB": 3.040432e-6, "Jupiter": 9.547919e-4}
# J2000 mean elements (Standish 1992) a, e, I, L, varpi, Omega  + rates per century
EL = {"Venus": (0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255,
                0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418),
      "EMB": (1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0,
              0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0),
      "Jupiter": (5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909,
                  -0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106)}


def kep2cart(a, e, i, O, w, Mo, gm):
    i, O, w, Mo = (np.radians(x) for x in (i, O, w, Mo))
    E = Mo.copy() if np.ndim(Mo) else np.array(Mo, float)
    for _ in range(50):
        E = E - (E - e * np.sin(E) - Mo) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e ** 2) * np.sin(E)
    n = np.sqrt(gm / a ** 3)
    vx, vy = -a * n * np.sin(E) / (1 - e * np.cos(E)), a * n * np.sqrt(1 - e ** 2) * np.cos(E) / (1 - e * np.cos(E))
    cO, sO, ci, si, cw, sw = np.cos(O), np.sin(O), np.cos(i), np.sin(i), np.cos(w), np.sin(w)
    R = np.array([[cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci],
                  [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci],
                  [sw * si, cw * si]])
    pos = np.einsum("ij...,j...->i...", R, np.array([x, y]))
    vel = np.einsum("ij...,j...->i...", R, np.array([vx, vy]))
    return pos.T, vel.T


def planet_state(name, jd):
    T = (jd - 2451545.0) / 36525
    a, e, I, L, wb, O, da, de, dI, dL, dwb, dO = EL[name]
    a += da * T; e += de * T; I += dI * T; L += dL * T; wb += dwb * T; O += dO * T
    p, v = kep2cart(np.array([a]), np.array([e]), np.array([I]), np.array([O]), np.array([wb - O]),
                    np.array([(L - wb) % 360]), GM_SUN * (1 + M[name]))
    return p[0], v[0]


def mean_long(pos, vel, gm):
    r = np.linalg.norm(pos, axis=-1); v2 = (vel ** 2).sum(-1)
    a = 1 / (2 / r - v2 / gm)
    h = np.cross(pos, vel)
    ev = np.cross(vel, h) / gm - pos / r[..., None]
    e = np.linalg.norm(ev, axis=-1)
    nvec = np.stack([-h[..., 1], h[..., 0], np.zeros_like(r)], -1)
    O = np.arctan2(nvec[..., 1], nvec[..., 0])
    hn = np.linalg.norm(h, axis=-1)
    inc = np.arccos(np.clip(h[..., 2] / hn, -1, 1))
    # true longitude -> mean longitude via eccentric anomaly
    varpi = np.arctan2(ev[..., 1], ev[..., 0]) if True else 0
    # approximate: lambda = varpi + M; compute M from true anomaly in plane
    cosnu = np.clip((ev * pos).sum(-1) / (e * r + 1e-30), -1, 1)
    nu = np.arccos(cosnu); nu = np.where((pos * vel).sum(-1) < 0, 2 * np.pi - nu, nu)
    E = 2 * np.arctan2(np.sqrt(1 - np.clip(e, 0, 0.999)) * np.sin(nu / 2), np.sqrt(1 + np.clip(e, 0, 0.999)) * np.cos(nu / 2))
    Mn = E - e * np.sin(E)
    # proper lambda = Omega + omega + M (omega measured in the orbital plane from the ascending node)
    nn = np.linalg.norm(nvec, axis=-1) + 1e-30
    cosw = np.clip((nvec * ev).sum(-1) / (nn * (e + 1e-30)), -1, 1)
    w = np.arccos(cosw); w = np.where(ev[..., 2] < 0, 2 * np.pi - w, w)
    om_plus_w = O + w
    return np.degrees(om_plus_w + Mn) % 360, a


def run(years=300, dt=0.25):
    d = json.load(open("data/sbdb_neo.json"))
    df = pd.DataFrame(d["data"], columns=d["fields"])
    for c in ["a", "e", "i", "om", "w", "ma", "epoch", "data_arc", "H"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    ep = df.epoch.mode()[0]
    co = df[(np.abs(df.a - 1) < 0.02) & (df.epoch == ep) & ((df.data_arc >= 30) | df.full_name.str.contains("Kamo|TK7|XL5"))].reset_index(drop=True)
    tp, tv = kep2cart(co.a.values, co.e.values, co.i.values, co.om.values, co.w.values, co.ma.values, GM_SUN)
    names = list(M)
    P = np.array([planet_state(n, ep)[0] for n in names]); V = np.array([planet_state(n, ep)[1] for n in names])
    m = np.array([M[n] for n in names]) * GM_SUN
    # barycentric frame: include Sun explicitly
    Ps = -(m[:, None] * P).sum(0) / GM_SUN; Vs = -(m[:, None] * V).sum(0) / GM_SUN
    bodies_p = np.vstack([Ps, P + Ps]); bodies_v = np.vstack([Vs, V + Vs]); gm = np.r_[GM_SUN, m]
    tp = tp + Ps; tv = tv + Vs
    out = {}
    for sgn in (+1, -1):
        bp, bv, xp, xv = bodies_p.copy(), bodies_v.copy(), tp.copy(), tv.copy()
        h = sgn * dt
        nstep = int(years * 365.25 / dt)
        rec_every = int(5 * 365.25 / dt / 5)  # ~1 yr sampling
        dl, minE = [], np.full(len(xp), 9.0)

        def acc(bp, xp):
            dB = bp[None, :, :] - bp[:, None, :]
            rB = np.linalg.norm(dB, axis=-1) + np.eye(len(bp))
            aB = (gm[None, :, None] * dB / rB[..., None] ** 3).sum(1)
            dX = bp[None, :, :] - xp[:, None, :]
            rX = np.sqrt((dX ** 2).sum(-1) + 1e-8)
            aX = (gm[None, :, None] * dX / rX[..., None] ** 3).sum(1)
            return aB, aX, rX[:, 2]
        aB, aX, rE = acc(bp, xp)
        for k in range(nstep):
            bv += 0.5 * h * aB; xv += 0.5 * h * aX
            bp += h * bv; xp += h * xv
            aB, aX, rE = acc(bp, xp)
            bv += 0.5 * h * aB; xv += 0.5 * h * aX
            minE = np.minimum(minE, rE)
            if k % rec_every == 0:
                hp, hv = xp - bp[0], xv - bv[0]
                lp, _ = mean_long(hp, hv, GM_SUN)
                le, _ = mean_long((bp[2] - bp[0])[None], (bv[2] - bv[0])[None], GM_SUN + gm[2])
                dl.append(((lp - le + 180) % 360) - 180)
        out[sgn] = (np.array(dl), minE)
    series = np.vstack([out[-1][0][::-1], out[1][0]])
    minE = np.minimum(out[1][1], out[-1][1])
    res = []
    for j in range(len(co)):
        s = series[:, j]
        cross0 = np.any(np.abs(np.diff(np.sign(s))) == 2 & (np.abs(s[:-1]) < 90))
        unw = np.unwrap(np.radians(s))
        circ = np.ptp(unw) > 2 * np.pi  # circulates
        mx, mn = s.max(), s.min()
        if circ:
            cls = "circulating/transient"
        elif mn > 5 and mx < 175:
            cls = "tadpole_L4"
        elif mx < -5 and mn > -175:
            cls = "tadpole_L5"
        elif np.max(np.abs(s)) < 90:
            cls = "quasi-satellite"
        elif np.min(np.abs(s)) > 5:
            cls = "horseshoe"
        else:
            cls = "compound/other"
        res.append(dict(name=co.full_name[j].strip(), a=co.a[j], e=co.e[j], i=co.i[j], H=co.H[j], arc=co.data_arc[j],
                        cls=cls, dlam_min=float(mn), dlam_max=float(mx), dlam_mean=float(np.mean(s)),
                        min_earth_dist=float(minE[j]), encounter=bool(minE[j] < 0.01)))
    r = pd.DataFrame(res)
    r.to_csv("results/exp_c4_coorbital_classes.csv", index=False)
    summ = dict(n=int(len(r)), years=f"+-{years}", classes=r.cls.value_counts().to_dict(),
                validation=r[r.name.str.contains("TK7|XL5|Kamo|2002 AA29|2015 SO2|2016 HO3")].to_dict("records"),
                tadpoles=r[r.cls.str.startswith("tadpole")].to_dict("records"),
                quasi_satellites=r[r.cls == "quasi-satellite"].to_dict("records"))
    json.dump(summ, open("results/exp_c4_summary.json", "w"), indent=1, default=float)
    print(json.dumps({k: summ[k] for k in ("n", "classes", "validation")}, indent=1, default=float))
    print(r[r.cls.isin(["tadpole_L4", "tadpole_L5", "quasi-satellite", "horseshoe"])].to_string())


if __name__ == "__main__":
    import sys
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 300)

"""C5b: C5 repeated with 200 clones per body and a random Yarkovsky drift per clone.

Changes from C5: each clone gets a transverse acceleration A2 / r^2 (r in au, A2 in au/d^2) along h x r, with A2 drawn
uniformly in [-A2max, +A2max], A2max = 4.6e-14 * (0.49 km / D) (Bennu's measured A2 scaled as 1/D), D from H for albedo
0.15.  Outputs go to results/exp_c5b_*.  Everything else as in C5 (docstring below).

C5: backward-integration convergence test for NEO-pair candidates from C3.

For each object, the nominal barycentric state at T0 = JD 2461000.5 comes from JPL Horizons (its own perturbed orbit).
Clones are drawn from the SBDB covariance (e, q, tp, node, peri, i at the covariance epoch); each clone's deviation
from nominal is mapped to T0 with two-body motion and added to the Horizons state.  Sun + Venus + EMB + Mars +
Jupiter + Saturn (Horizons states at T0) and all particles are integrated back together with a kick-drift-kick
leapfrog (dt = 1 d, Plummer softening 1e-4 au).  Every 5 yr the heliocentric node Omega and longitude of
perihelion varpi are recorded.  Statistic: the combined
secular-angle distance d = hypot(dOmega, dvarpi); a clone pair "converges" when d < 0.2 deg at some epoch more than
50 yr in the past (the secular-angle test for young pairs, e.g. Pravec et al. 2019, made stricter here because
these pairs are already within about 1 deg today).
Controls: the published young pair 2012 QG8 - 2024 GE1 (Liu et al. 2026, ApJ 1007, 50: about 1 kyr) and
2005 TF - 2024 WS19 (listed by Shober 2026, ApJ 1000, 254) must converge; two similar-D_SH pairs from our own list
(2010 RB130 - 2014 SS1, D = 0.011; 2007 RS12 - 2019 LG5, D = 0.012) are the chance-pair comparison.
This is a screening integration, not a precise age: close Earth encounters are only roughly resolved at dt = 1 d,
and no Yarkovsky drift is modelled.
Run: .venv/bin/python src/exp_c5_pair_convergence.py [years=10000] [nclones=50]
"""
import json, sys, time
import numpy as np, requests

T0 = 2461000.5
GMS = 2.9591220828559115e-4
BODIES = {"10": 1.0, "299": 1 / 408523.71, "3": 1 / 328900.56, "4": 1 / 3098708.0, "5": 1 / 1047.3486, "6": 1 / 3497.898}
PAIRS = [("2011 GC", "2021 GC6", "candidate"), ("2020 VU4", "2025 TR11", "candidate"),
         ("2012 QG8", "2024 GE1", "positive control (Liu+2026)"), ("2005 TF", "2024 WS19", "published (Shober 2026)"),
         ("2010 RB130", "2014 SS1", "chance comparison"), ("2007 RS12", "2019 LG5", "chance comparison")]
OUTTAG = "results/exp_c5b"   # output prefix; census_stage2_clones.py overrides PAIRS and OUTTAG


def get(url, params, tries=5):
    for t in range(tries):
        try:
            r = requests.get(url, params=params, timeout=120)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        time.sleep(5 * (t + 1))
    raise RuntimeError(url)


def horizons(cmd):
    r = get("https://ssd.jpl.nasa.gov/api/horizons.api", dict(format="json", COMMAND=f"'{cmd}'", EPHEM_TYPE="VECTORS",
            CENTER="'500@0'", TLIST=f"'{T0}'", OUT_UNITS="'AU-D'", REF_PLANE="'ECLIPTIC'", VEC_TABLE="'2'", OBJ_DATA="NO"))["result"]
    s = r[r.find("$$SOE"):r.find("$$EOE")]
    v = [float(x.split("=")[1]) for x in s.replace("VX=", "|VX=").replace("VY=", "|VY=").replace("VZ=", "|VZ=")
         .replace(" Y =", "| Y =").replace(" Z =", "| Z =").replace(" X =", "| X =").split("|")[1:]]
    return np.array(v[:3]), np.array(v[3:6])


def kep(e, q, tp, node, peri, inc, t):
    """Heliocentric ecliptic position/velocity at time t from (e, q, tp, node, peri, i); vectorised; e < 1."""
    a = q / (1 - e); n = np.sqrt(GMS / a ** 3); Mo = n * (t - tp)
    E = Mo.copy()
    for _ in range(60):
        E = E - (E - e * np.sin(E) - Mo) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e ** 2) * np.sin(E)
    den = 1 - e * np.cos(E)
    vx, vy = -a * n * np.sin(E) / den, a * n * np.sqrt(1 - e ** 2) * np.cos(E) / den
    O, w, i = np.radians(node), np.radians(peri), np.radians(inc)
    cO, sO, ci, si, cw, sw = np.cos(O), np.sin(O), np.cos(i), np.sin(i), np.cos(w), np.sin(w)
    R = np.array([[cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci], [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci],
                  [sw * si, cw * si]])
    return np.einsum("ijk,jk->ki", R, np.array([x, y])), np.einsum("ijk,jk->ki", R, np.array([vx, vy]))


H_CACHE = {}


def clones(des, n, rng):
    d = get("https://ssd-api.jpl.nasa.gov/sbdb.api", {"sstr": des, "cov": "mat", "full-prec": "1", "phys-par": "1"})
    c = d["orbit"]["covariance"]
    lab = c["labels"][:6]
    el = {x["name"]: float(x["value"]) for x in c["elements"]}
    mu = np.array([el[k] for k in ("e", "q", "tp", "om", "w", "i")])
    C = np.array(c["data"], float)[:6, :6]
    S = rng.multivariate_normal(np.zeros(6), C, size=n)
    order = {k: j for j, k in enumerate(lab)}
    S = S[:, [order[k] for k in ("e", "q", "tp", "node", "peri", "i")]]
    X = np.vstack([mu, mu + S])
    p, v = kep(X[:, 0], X[:, 1], X[:, 2], X[:, 3], X[:, 4], X[:, 5], T0)
    p0, v0 = horizons(f"DES={des};")
    H_CACHE[des] = next((float(x["value"]) for x in d.get("phys_par", []) if x["name"] == "H"), None)
    return p0 + (p - p[0]), v0 + (v - v[0]), dict(arc=d["orbit"].get("data_arc"), cov_epoch=float(c["epoch"]),
                                                  sig_q=float(np.sqrt(C[order["q"], order["q"]])))


def angles(p, v, gm):
    h = np.cross(p, v); r = np.linalg.norm(p, axis=-1)
    ev = np.cross(v, h) / gm - p / r[:, None]
    O = np.degrees(np.arctan2(h[:, 0], -h[:, 1]))
    nvec = np.stack([-h[:, 1], h[:, 0], 0 * r], -1)
    e = np.linalg.norm(ev, axis=-1); nn = np.linalg.norm(nvec, axis=-1)
    w = np.degrees(np.arccos(np.clip((nvec * ev).sum(-1) / (nn * e), -1, 1)))
    w = np.where(ev[:, 2] < 0, 360 - w, w)
    return O % 360, (O + w) % 360


def main(years=10000, ncl=50, dt=1.0, rec_yr=5):
    rng = np.random.default_rng(42)
    bp, bv = map(np.array, zip(*[horizons(k) for k in BODIES]))
    gm = GMS * np.array(list(BODIES.values()))
    objs = sorted({o for a, b, _ in PAIRS for o in (a, b)})
    P, V, meta, idx = [], [], {}, {}
    for o in objs:
        p, v, m = clones(o, ncl, rng); meta[o] = m
        idx[o] = slice(sum(len(x) for x in P), sum(len(x) for x in P) + len(p)); P.append(p); V.append(v)
        print(o, m, flush=True)
    xp, xv = np.vstack(P), np.vstack(V)
    A2 = np.zeros(len(xp))
    for o in objs:
        Dkm = 1329 / np.sqrt(0.15) * 10 ** (-(H_CACHE[o] or 22) / 5)
        A2max = 4.6e-14 * 0.49 / Dkm
        A2[idx[o]] = rng.uniform(-A2max, A2max, idx[o].stop - idx[o].start); A2[idx[o].start] = 0.0   # nominal: no drift

    def acc(bp, xp):
        dB = bp[None] - bp[:, None]; rB = np.linalg.norm(dB, axis=-1) + np.eye(len(bp))
        aB = (gm[None, :, None] * dB / rB[..., None] ** 3).sum(1)
        dX = bp[None] - xp[:, None]; rX = np.sqrt((dX ** 2).sum(-1) + 1e-8)
        aX = (gm[None, :, None] * dX / rX[..., None] ** 3).sum(1)
        rs = xp - bp[0]; vs = xv - bv[0]; r2 = (rs ** 2).sum(1)
        h = np.cross(rs, vs); t = np.cross(h, rs); t /= np.linalg.norm(t, axis=1)[:, None]
        return aB, aX + (A2 / r2)[:, None] * t, rX[:, 2]
    h = -dt; nstep = int(years * 365.25 / dt); every = int(rec_yr * 365.25 / dt)
    aB, aX, rE = acc(bp, xp); minE = np.full(len(xp), 9.0)
    IA = np.concatenate([np.arange(idx[a].start, idx[a].stop) for a, b, _ in PAIRS])
    IB = np.concatenate([np.arange(idx[b].start, idx[b].stop) for a, b, _ in PAIRS])
    minS = np.full(len(IA), 9.0); minS_t = np.zeros(len(IA)); minS_v = np.zeros(len(IA))
    Om, Vp, T = [], [], []
    t0 = time.time()
    for k in range(nstep + 1):
        if k % every == 0:
            O, vp = angles(xp - bp[0], xv - bv[0], GMS); Om.append(O); Vp.append(vp); T.append(-k * dt / 365.25)
        bv += 0.5 * h * aB; xv += 0.5 * h * aX; bp += h * bv; xp += h * xv
        aB, aX, rE = acc(bp, xp); bv += 0.5 * h * aB; xv += 0.5 * h * aX
        minE = np.minimum(minE, rE)
        if k * dt > 50 * 365.25:
            sep = np.linalg.norm(xp[IA] - xp[IB], axis=-1); bet = sep < minS
            if bet.any():
                minS[bet] = sep[bet]; minS_t[bet] = -(k + 1) * dt / 365.25
                minS_v[bet] = np.linalg.norm(xv[IA[bet]] - xv[IB[bet]], axis=-1)
        if k % 365000 == 0:
            print(f"{k * dt / 365.25:.0f} yr, {time.time() - t0:.0f} s", flush=True)
    Om, Vp, T = np.array(Om), np.array(Vp), np.array(T)
    out = []
    for a, b, role in PAIRS:
        ia, ib = idx[a], idx[b]
        dO = np.abs((Om[:, ia] - Om[:, ib] + 180) % 360 - 180)
        dV = np.abs((Vp[:, ia] - Vp[:, ib] + 180) % 360 - 180)
        dist = np.hypot(dO, dV)
        conv = (dist < 0.2) & (T[:, None] < -50)
        first = [float(T[np.argmax(conv[:, j])]) if conv[:, j].any() else None for j in range(conv.shape[1])]
        ages = [x for x in first if x is not None]
        j0 = sum(idx[q].stop - idx[q].start for q, _, _ in PAIRS[:PAIRS.index((a, b, role))])
        js = slice(j0, j0 + (ia.stop - ia.start))
        AU_KM, AUD_MS = 1.495978707e8, 1.495978707e11 / 86400
        sep_km, vrel = minS[js] * AU_KM, minS_v[js] * AUD_MS
        out.append(dict(pair=f"{a} - {b}", role=role, n_clone_pairs=int(conv.shape[1]),
                        frac_converge=float(conv.any(0).mean()), nominal_converges=bool(conv[:, 0].any()),
                        nominal_first_convergence_yr=first[0],
                        median_first_convergence_yr=float(np.median(ages)) if ages else None,
                        convergence_range_yr=[float(np.percentile(ages, 5)), float(np.percentile(ages, 95))] if ages else None,
                        nominal_now_dOmega=float(dO[0, 0]), nominal_now_dvarpi=float(dV[0, 0]),
                        nominal_min_dist_deg=float(dist[:, 0].min()), nominal_min_dist_at_yr=float(T[np.argmin(dist[:, 0])]),
                        nominal_min_sep_km=float(sep_km[0]), nominal_min_sep_at_yr=float(minS_t[js][0]),
                        nominal_vrel_at_min_ms=float(vrel[0]),
                        frac_encounter_lt_1e5km=float((sep_km < 1e5).mean()),
                        frac_encounter_lt_1e4km_v_lt_1ms=float(((sep_km < 1e4) & (vrel < 1)).mean()),
                        median_min_sep_km=float(np.median(sep_km)),
                        encounter_epochs_yr_5_50_95=[float(x) for x in np.percentile(minS_t[js][sep_km < 1e5], [5, 50, 95])] if (sep_km < 1e5).any() else None,
                        min_earth_dist_au=[float(minE[ia].min()), float(minE[ib].min())],
                        arcs_d=[meta[a]["arc"], meta[b]["arc"]]))
        print(json.dumps(out[-1]), flush=True)
    json.dump(dict(T0=T0, years=years, n_clones=ncl, dt_d=dt, pairs=out), open(OUTTAG + "_pair_convergence_yarko.json", "w"), indent=1)
    np.savez_compressed(OUTTAG + "_nominal_series.npz", T=T,
                        **{f"{a}|{b}|{q}": (Om if q == "Om" else Vp)[:, [idx[a].start, idx[b].start]] for a, b, _ in PAIRS for q in ("Om", "Vp")})


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10000, int(sys.argv[2]) if len(sys.argv) > 2 else 200)

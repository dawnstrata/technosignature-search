"""C7a: look for unlinked detections of the pair 2011 GC / 2021 GC6 in the MPC Isolated Tracklet File (ITF).

Inputs:
  results/fo/<obj>/eph_2004_2026.txt   Find_Orb geocentric daily ephemerides (DE440) with 1-sigma position uncertainty,
                                       from gravity-only fits to each object's MPC astrometry
  ITF parquet (MPC ITF of 2026-12-19, parsed by the itf_linking project; read-only), path given as argv[1]
Match: an ITF detection within 3 sigma + 120" (topocentric parallax allowance) of the interpolated prediction, at an
epoch where the prediction is usable (3 sigma < 2 deg) and the object is plausibly visible (predicted V < 23.5), with a
reported magnitude within 2 mag of the prediction (when given).  Matched tracklets are then tested for motion: the
tracklet's rate and direction (first to last detection) must agree with the predicted motion to 30% and 30 deg.
Positive control: the known MPC observations of each object, run through the same matcher, must be recovered
(they are not in the ITF, so the control uses the object's own observation file).
Run with a Python that has pyarrow (e.g. the itf_linking venv):  python src/exp_c7_itf_precovery.py <itf.parquet>
"""
import json, os, re, sys
import numpy as np
import pyarrow.parquet as pq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parse_sig(s):
    m = re.match(r"([\d.]+)([\"'dm°]?)", s)
    v = float(m.group(1)); u = m.group(2)
    return v * {"": 1, '"': 1, "'": 60, "m": 60, "d": 3600, "°": 3600}[u]


def read_eph(path):
    rows = []
    for l in open(path).read().splitlines()[3:]:
        p = l.split()
        if len(p) < 14:
            continue
        y, mo, d = int(p[0]), int(p[1]), int(p[2])
        a = (14 - mo) // 12; yy = y + 4800 - a; mm = mo + 12 * a - 3
        mjd = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045 - 2400001
        ra = (float(p[3]) + float(p[4]) / 60 + float(p[5]) / 3600) * 15
        de = (abs(float(p[6])) + float(p[7]) / 60 + float(p[8]) / 3600) * (-1 if p[6].startswith("-") else 1)
        try:
            sig = parse_sig(p[13])
        except Exception:
            sig = 1e9
        rows.append((mjd, ra, de, float(p[9]), float(p[12]), sig))
    return np.array(rows)


def predict(E, t):
    ra = np.degrees(np.unwrap(np.radians(E[:, 1])))
    r = np.interp(t, E[:, 0], ra) % 360; d = np.interp(t, E[:, 0], E[:, 2])
    V = np.interp(t, E[:, 0], E[:, 4]); s = np.interp(t, E[:, 0], E[:, 5])
    # motion (deg/day) from the daily grid
    dr = np.interp(t, E[:-1, 0] + 0.5, np.diff(ra)) * np.cos(np.radians(d)); dd = np.interp(t, E[:-1, 0] + 0.5, np.diff(E[:, 2]))
    return r, d, V, s, dr, dd


def sep(r1, d1, r2, d2):
    r1, d1, r2, d2 = map(np.radians, (r1, d1, r2, d2))
    return np.degrees(np.arccos(np.clip(np.sin(d1) * np.sin(d2) + np.cos(d1) * np.cos(d2) * np.cos(r1 - r2), -1, 1))) * 3600


def own_obs(path):
    t, r, d = [], [], []
    for l in open(path):
        if len(l) < 80 or l[14] in "sv":
            continue
        y, mo = int(l[15:19]), int(l[20:22]); dd = float(l[23:32])
        a = (14 - mo) // 12; yy = y + 4800 - a; mm = mo + 12 * a - 3
        t.append(int(dd) + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045 - 2400001 + dd % 1)
        r.append((float(l[32:34]) + float(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15)
        d.append((abs(float(l[44:47])) + float(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == "-" else 1))
    return np.array(t), np.array(r), np.array(d)


def main(itf):
    T = pq.read_table(itf, columns=["trk", "trksub", "mjd", "ra", "dec", "mag", "obs"]).to_pydict()
    mjd = np.array(T["mjd"]); ra = np.array(T["ra"]); de = np.array(T["dec"]); mag = np.array(T["mag"], dtype=float)
    trk = np.array(T["trk"]); obs = np.array(T["obs"]); sub = np.array(T["trksub"])
    out = {}
    for obj0 in ("2011_GC", "2021_GC6"):
      E0 = read_eph(os.path.join(ROOT, "results/fo", obj0, "eph_2004_2026.txt"))
      ot, orr, od = own_obs(os.path.join(ROOT, "data/obs", obj0 + ".obs80"))
      pr0, pd0, _, ps0, _, _ = predict(E0, ot)
      out[obj0 + "_positive_control"] = dict(n_own_obs=int(len(ot)), n_recovered=int((sep(orr, od, pr0, pd0) < 3 * ps0 + 120).sum()))
      print(obj0, out[obj0 + "_positive_control"], flush=True)
      for shift in (0, -6, -3, 3, 6):
        obj = obj0 if shift == 0 else f"{obj0}_shift{shift:+d}deg"
        E = E0.copy(); E[:, 1] = (E[:, 1] + shift) % 360
        inwin = (mjd >= E[0, 0]) & (mjd <= E[-1, 0])
        idx = np.where(inwin)[0]
        pr, pd_, pV, ps, pdr, pdd = predict(E, mjd[idx])
        usable = (3 * ps < 7200) & (pV < 23.5)
        idx, pr, pd_, pV, ps, pdr, pdd = (x[usable] for x in (idx, pr, pd_, pV, ps, pdr, pdd))
        # cheap box cut first
        box = (np.abs(((ra[idx] - pr + 180) % 360 - 180) * np.cos(np.radians(pd_))) * 3600 < 3 * ps + 120) & (np.abs(de[idx] - pd_) * 3600 < 3 * ps + 120)
        idx, pr, pd_, pV, ps, pdr, pdd = (x[box] for x in (idx, pr, pd_, pV, ps, pdr, pdd))
        s = sep(ra[idx], de[idx], pr, pd_)
        ok = (s < 3 * ps + 120) & (np.isnan(mag[idx]) | (np.abs(mag[idx] - pV) < 2))
        hits = idx[ok]
        cands = []
        for t in np.unique(trk[hits]):
            m = np.where(trk == t)[0]; m = m[np.argsort(mjd[m])]
            if len(m) < 2 or mjd[m[-1]] - mjd[m[0]] < 0.005:
                continue
            dt = mjd[m[-1]] - mjd[m[0]]
            vr = ((ra[m[-1]] - ra[m[0]] + 180) % 360 - 180) * np.cos(np.radians(de[m[0]])) / dt; vd = (de[m[-1]] - de[m[0]]) / dt
            r0, d0, V0, s0, er, ed = predict(E, np.array([mjd[m[0]]]))
            rate_p, rate_o = np.hypot(er[0], ed[0]), np.hypot(vr, vd)
            ang = abs((np.degrees(np.arctan2(vr, vd) - np.arctan2(er[0], ed[0])) + 180) % 360 - 180)
            good = abs(rate_o / rate_p - 1) < 0.3 and ang < 30
            cands.append(dict(trk=int(t), trksub=str(sub[m[0]]), obs=str(obs[m[0]]), mjd0=float(mjd[m[0]]), n=int(len(m)),
                              sep_arcsec=float(sep(ra[m[0]], de[m[0]], r0[0], d0[0])), sig_pred_arcsec=float(s0[0]),
                              mag=float(np.nanmean(mag[m])) if np.isfinite(mag[m]).any() else None, V_pred=float(V0[0]),
                              rate_ratio=float(rate_o / rate_p), dir_diff_deg=float(ang), motion_ok=bool(good)))
        out[obj] = dict(n_itf_in_window=int(inwin.sum()), n_usable_epochs_detections=int(usable.sum()), n_position_hits=int(len(hits)),
                        n_tracklets=len(cands), motion_consistent=[c for c in cands if c["motion_ok"]], all_tracklets=cands)
        print(obj, {k: v for k, v in out[obj].items() if k != "all_tracklets"}, flush=True)
    json.dump(out, open(os.path.join(ROOT, "results/exp_c7_itf_precovery.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])

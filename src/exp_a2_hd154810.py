"""A2: is the 22-um excess of HD 154810 (Gaia DR3 5963381431304985344) a disc or structured Galactic background?

AllWISE (IRSA TAP) around the star versus a control sample of W4-tested stars from experiment A that have similar W1
(5.5-8.5), lie near the plane (|b| < 6 deg) and show no W4 excess (|chi| < 2).  Two diagnostics, each compared with
the controls:
  n_knots   AllWISE sources within 60" that are W4 detections (w4snr > 5) on faint stars (w1mpro > 11) and have W4 < 8.5:
            such "sources" are almost always knots of nebular / cirrus emission, not stellar 22-um emission.
  growth    w4mag_1 - w4mag_8 for the star itself (AllWISE fixed-aperture magnitudes, apertures 5.5" and 24.75" radius):
            a point source has a fixed value; extended emission around the star makes it larger.
Run: .venv/bin/python src/exp_a2_hd154810.py
"""
import glob, io, json, os, time
import numpy as np, pandas as pd, requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = 5963381431304985344
IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"


def field(ra, dec, r=60):
    q = (f"SELECT ra,dec,w1mpro,w4mpro,w4snr,w4mag_1,w4mag_8,ph_qual FROM allwise_p3as_psd "
         f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{r / 3600}))=1")
    for t in range(8):
        try:
            x = requests.get(IRSA, params=dict(QUERY=q, FORMAT="csv"), timeout=300)
            if x.status_code == 200 and x.text.lstrip().lower().startswith("ra"):
                f = pd.read_csv(io.StringIO(x.text))
                f["sep"] = np.hypot((f.ra - ra) * np.cos(np.radians(dec)), f.dec - dec) * 3600
                return f
        except Exception:
            pass
        time.sleep(10 * (t + 1))
    return None


def stats(f):
    f = f.sort_values("sep"); me = f.iloc[0]
    others = f.iloc[1:]
    knots = others[(others.w4snr > 5) & (others.w1mpro > 11) & (others.w4mpro < 8.5)]
    return dict(n_knots=int(len(knots)), growth=float(me.w4mag_1 - me.w4mag_8), self_sep=float(me.sep), w4=float(me.w4mpro))


if __name__ == "__main__":
    chi = pd.read_csv(os.path.join(ROOT, "results/exp_a_chi_W4.csv.gz"))
    ids = set(chi.source_id)
    rows = []
    for fn in sorted(glob.glob(os.path.join(ROOT, "data/gaia_wise_plx10/chunk*.csv.gz"))):
        d = pd.read_csv(fn, usecols=["source_id", "ra", "dec", "b", "w1mpro"])
        rows.append(d[d.source_id.isin(ids)])
    st = pd.concat(rows).merge(chi, on="source_id").drop_duplicates("source_id")
    tgt = st[st.source_id == TARGET].iloc[0]
    ctl = st[(st.b.abs() < 6) & (st.chi.abs() < 2) & st.w1mpro.between(5.5, 8.5)].sample(30, random_state=1)
    ft = field(tgt.ra, tgt.dec)
    if ft is None:
        raise SystemExit("IRSA query for the target failed")
    out = dict(target=dict(source_id=TARGET, **stats(ft)), controls=[])
    print(out["target"], flush=True)
    for _, r in ctl.iterrows():
        f = field(r.ra, r.dec)
        if f is None or not len(f):
            continue
        s = stats(f); s.update(source_id=int(r.source_id), b=float(r.b)); out["controls"].append(s); print(s, flush=True)
    c = pd.DataFrame(out["controls"])
    out["summary"] = dict(n_controls=int(len(c)), knots_median=float(c.n_knots.median()), knots_frac_ge_target=float((c.n_knots >= out["target"]["n_knots"]).mean()),
                          growth_median=float(c.growth.median()), growth_p95=float(c.growth.quantile(0.95)),
                          growth_frac_ge_target=float((c.growth >= out["target"]["growth"]).mean()))
    print(out["summary"])
    json.dump(out, open(os.path.join(ROOT, "results/exp_a2_hd154810.json"), "w"), indent=1)

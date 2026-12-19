"""Experiment E: do stars inside the Earth Transit Zone (ETZ; |ecliptic latitude| < 0.264 deg, Heller & Pudritz 2016)
differ in any measured property from stars outside it?

Sample: Gaia DR3 x AllWISE, parallax > 10 mas (same stream as Experiment A; no quality cuts so that astrometric-noise
statistics are not censored).
Properties (fractions or medians):
   ruwe>1.4, ipd_frac_multi_peak>2, non_single_star>0, phot_variable_flag==VARIABLE, W3 excess (chi>5, from Exp A),
   median BP-RP, median dMG (height above the main sequence), median distance, median tangential velocity,
   known exoplanet host (NASA archive, 5 arcsec match), WISE var_flag (any band >= 5).
Nulls:
   N_par: 16 strips parallel to the ecliptic, same width, 0.53 deg < |beta| < 4.8 deg (same Gaia scanning-law regime
          and same Galactic-plane crossings; the fair control for instrument-driven metrics);
   N_gc : 500 random great-circle strips of the same width (fair for sky-isotropic properties; not for Gaia metrics,
          which depend on ecliptic latitude through the scanning law).
Look-elsewhere: Bonferroni over properties x nulls.
Validation (power): inject an enhancement factor into the ETZ for each binary property and find the factor at which
   the N_par test reaches p < 0.05/Ntests in 80% of trials.
Known positive control: K2 observed along the ecliptic, so known-planet hosts must be over-represented within a few
   degrees of the ecliptic relative to random great circles (selection effect, natural/instrumental).
"""
import glob, json
import numpy as np, pandas as pd

rng = np.random.default_rng(5)
HW = 0.264
import sys
EXT = len(sys.argv) > 1 and sys.argv[1] == "ext"
df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("data/gaia_wise_plx10/chunk*.csv.gz"))], ignore_index=True)
if EXT:
    # 200 pc extension: plx > 10 (all) + 5 < plx <= 10 within |beta| < 5 deg; only the parallel-strip null applies
    ext = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("data/gaia_wise_plx5to10_ecl5/chunk*.csv.gz"))],
                    ignore_index=True)
    df = pd.concat([df[np.abs(df.ecl_lat) < 5], ext], ignore_index=True)
    for c in ["parallax", "phot_g_mean_mag", "bp_rp", "ruwe", "ecl_lat", "ecl_lon", "pmra", "pmdec", "ra", "dec",
              "ipd_frac_multi_peak", "non_single_star"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df[df.parallax.notna() & df.ecl_lat.notna()]
df["MG"] = df.phot_g_mean_mag + 5 * np.log10(df.parallax / 100)
b = np.arange(-0.2, 5.0, 0.1)
ok = df.bp_rp.notna() & (df.ruwe < 1.4)
ib = np.digitize(df.bp_rp[ok], b)
med = pd.Series(df.MG[ok].values).groupby(ib).median()
df["dMG"] = df.MG - np.interp(df.bp_rp, b[med.index.values.clip(1, len(b) - 1) - 1] + 0.05, med.values)
df["dist"] = 1000 / df.parallax
df["vtan"] = 4.74047 * np.hypot(df.pmra, df.pmdec) / df.parallax
cand = pd.read_csv("results/exp_a_candidates.csv")
df["w3x"] = df.source_id.isin(cand[cand.band == "W3"].source_id)
chi3 = pd.read_csv("results/exp_a_chi_W3.csv.gz")
df = df.merge(chi3.rename(columns={"chi": "chi3"}), on="source_id", how="left")
vf = df.var_flag.fillna("nnnn").astype(str)
df["wvar"] = vf.str.contains("[5-9]")
# exoplanet hosts
pl = pd.read_csv("data/pscomppars.csv").drop_duplicates("hostname")
from astropy.coordinates import SkyCoord
import astropy.units as u
c1 = SkyCoord(df.ra.values * u.deg, df.dec.values * u.deg)
c2 = SkyCoord(pl.ra.values * u.deg, pl.dec.values * u.deg)
i, d2, _ = c2.match_to_catalog_sky(c1)
host = np.zeros(len(df), bool); host[i[d2.arcsec < 5]] = True
df["host"] = host

props = {
    "frac_ruwe_gt1.4": lambda s: (s.ruwe > 1.4).mean(),
    "frac_multipeak": lambda s: (s.ipd_frac_multi_peak > 2).mean(),
    "frac_nss": lambda s: (s.non_single_star > 0).mean(),
    "frac_gaia_variable": lambda s: (s.phot_variable_flag == "VARIABLE").mean(),
    "frac_w3_chi_gt3": lambda s: (s.chi3.dropna() > 3).mean(),
    "median_w3_chi": lambda s: s.chi3.median(),
    "frac_wise_var": lambda s: s.wvar.mean(),
    "frac_planet_host": lambda s: s.host.mean(),
    "median_bp_rp": lambda s: s.bp_rp.median(),
    "median_dMG": lambda s: s.dMG.median(),
    "median_dist": lambda s: s.dist.median(),
    "median_vtan": lambda s: s.vtan.median(),
}
xyz = np.c_[np.cos(np.radians(df.ecl_lat)) * np.cos(np.radians(df.ecl_lon)),
            np.cos(np.radians(df.ecl_lat)) * np.sin(np.radians(df.ecl_lon)),
            np.sin(np.radians(df.ecl_lat))]


def stats(sel):
    s = df[sel]
    return {k: float(f(s)) for k, f in props.items()}, int(sel.sum())


etz = np.abs(df.ecl_lat) < HW
real, n_etz = stats(etz)
par = []
for k in range(1, 9):
    for sgn in (1, -1):
        lo = HW + (k - 1) * 2 * HW + 2 * HW * 0  # strips start just outside the ETZ
        c0 = sgn * (HW * (2 * k + 1))
        sel = np.abs(df.ecl_lat - c0) < HW
        par.append(stats(sel)[0])
gc = []
for _ in range(0 if EXT else 500):
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    sel = np.abs(np.degrees(np.arcsin(xyz @ v))) < HW
    gc.append(stats(sel)[0])
res = {"n_etz": n_etz, "n_total": int(len(df)), "etz": real, "tests": {}}
ntest = len(props) * 2
for k in props:
    a_par = np.array([p[k] for p in par]); a_gc = np.array([g[k] for g in gc]) if gc else np.array([np.nan])
    zpar = (real[k] - a_par.mean()) / a_par.std(ddof=1)
    p_gc = min(1.0, 2 * min((a_gc >= real[k]).mean(), (a_gc <= real[k]).mean()))
    rank_par = int((a_par < real[k]).sum())  # 0..16 among the 16 parallel strips
    res["tests"][k] = dict(etz=real[k], par_mean=float(a_par.mean()), par_std=float(a_par.std(ddof=1)),
                           z_par=float(zpar), rank_among_16_par=rank_par, gc_median=float(np.median(a_gc)), p_gc_two_sided=float(p_gc),
                           gc_rank_frac=float((a_gc < real[k]).mean()))
# power: binary properties. Simulate an ETZ sample of the same size drawn with p = (parallel-strip mean) x factor and
# find the smallest factor detected at z > 3 (vs the parallel-strip mean/std) in >= 80% of trials.
power = {}
for k in ("frac_ruwe_gt1.4", "frac_nss", "frac_gaia_variable", "frac_multipeak", "frac_planet_host", "frac_wise_var"):
    a_par = np.array([p[k] for p in par]); p0 = a_par.mean(); sd = a_par.std(ddof=1)
    found = None
    for fac in (1.1, 1.2, 1.3, 1.5, 2.0, 3.0, 5.0, 10.0):
        f = rng.binomial(n_etz, min(p0 * fac, 1), 2000) / n_etz
        if ((f - p0) / sd > 3).mean() >= 0.8:
            found = fac; break
    power[k] = {"par_mean_frac": float(p0), "factor_for_80pct_power_at_z3": found}
res["power"] = power
res["n_tests"] = ntest
json.dump(res, open("results/exp_e_ext_summary.json" if EXT else "results/exp_e_summary.json", "w"), indent=1)
print(json.dumps(res, indent=1))
(df[etz] if not EXT else df[etz].iloc[:0])[["source_id", "ra", "dec", "ecl_lat", "parallax", "phot_g_mean_mag", "bp_rp", "ruwe", "w3x", "host"]].to_csv(
    "results/exp_e_etz_stars.csv", index=False)

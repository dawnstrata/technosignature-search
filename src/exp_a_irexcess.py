"""Experiment A: mid-IR (WISE W3 12um / W4 22um) excess on clean main-sequence stars within 100 pc
(Gaia DR3 x AllWISE best neighbour), with three controls:
  (1) symmetric-tail control: the number of stars with chi < -5 estimates the non-astrophysical false-excess rate
      (photometric outliers scatter both ways; a real excess only adds flux);
  (2) chance-alignment control: for every star we compute the W3 (W4) magnitude a background source must have to
      create the measured excess, and the expected number of such sources inside the WISE beam from AllWISE number
      counts measured in random fields (results/wise_counts.json). Sum = expected contaminated 'excess' stars;
  (3) Gaia-blend control: excess rate for RUWE > 1.4 / multi-peak stars vs clean stars.
Validation: injected W3/W4 excess at fractional levels 5-100% into clean stars; recovery of literature WISE-excess
stars (Patel et al. 2014, J/ApJS/212/10) that fall in the sample.
"""
import glob, json, os, sys
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
PLX = sys.argv[1] if len(sys.argv) > 1 else "10"
files = sorted(glob.glob(f"data/gaia_wise_plx{PLX}/chunk*.csv.gz"))
df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
N0 = len(df)
df["MG"] = df.phot_g_mean_mag + 5 * np.log10(df.parallax / 100)
pq = df.ph_qual.fillna("UUUU").astype(str).str.pad(4, fillchar="U")
cc = df.cc_flags.fillna("????").astype(str).str.pad(4, fillchar="?")
for k, band in enumerate("1234"):
    df[f"q{band}"] = pq.str[k]
    df[f"cc{band}"] = cc.str[k]

# --- sample definition ---
base = ((df.parallax_over_error > 10) & df.bp_rp.notna() & (df.angular_distance < 1.0)
        & (df.ext_flag == 0) & df.q1.isin(["A"]) & (df.cc1 == "0") & (df.w1mpro > 5.0))
# main-sequence band: running median of MG vs colour, keep within +1.0/-1.2 mag
ms = df[base & (df.ruwe < 1.4)]
bins = np.arange(-0.2, 5.0, 0.1)
idx = np.digitize(ms.bp_rp, bins)
med = pd.Series(ms.MG.values).groupby(idx).median()
centers = bins[med.index.values.clip(1, len(bins) - 1) - 1] + 0.05
MGfit = np.interp(df.bp_rp, centers, med.values)
df["dMG"] = df.MG - MGfit
df["on_ms"] = (df.dMG > -1.2) & (df.dMG < 1.0) & (df.bp_rp > 0.3) & (df.bp_rp < 4.5)
clean = base & df.on_ms & (df.ruwe < 1.4) & (df.ipd_frac_multi_peak <= 2) & (df.number_of_neighbours == 1)
blend = base & df.on_ms & ((df.ruwe >= 1.4) | (df.ipd_frac_multi_peak > 2))


PRED_LIM = {"3": 9.5, "4": 7.0}


def excess(band, sel, mag_min):
    """chi of W1-Wband colour relative to the photospheric locus (running median vs BP-RP)."""
    good = sel & df[f"q{band}"].isin(["A", "B", "C", "U"]) & (df[f"cc{band}"] == "0") & (df[f"w{band}mpro"] > mag_min)
    d = df[good].copy()
    col = d.w1mpro - d[f"w{band}mpro"]
    err = np.sqrt(d.w1mpro_error.fillna(0.03) ** 2 + d[f"w{band}mpro_error"].fillna(0.1) ** 2)
    b = np.arange(0.3, 4.6, 0.1)
    ib = np.digitize(d.bp_rp, b)
    loc = col.groupby(ib).median()
    mad = (col - col.groupby(ib).transform("median")).abs().groupby(ib).median() * 1.4826
    c_loc = np.interp(d.bp_rp, b[np.clip(loc.index.values, 1, len(b) - 1) - 1] + 0.05, loc.values)
    # intrinsic scatter: robust total scatter minus median photometric error, floor 0.02
    phot_med = err.groupby(ib).median()
    intr = np.sqrt(np.clip(mad.values ** 2 - phot_med.values ** 2, 0.02 ** 2, None))
    c_int = np.interp(d.bp_rp, b[np.clip(loc.index.values, 1, len(b) - 1) - 1] + 0.05, intr)
    d["col"] = col; d["col_phot"] = c_loc; d["sig"] = np.sqrt(err ** 2 + c_int ** 2)
    d["chi"] = (col - c_loc) / d.sig
    d["pred_w"] = d.w1mpro - c_loc   # predicted photospheric W mag
    # Eddington/Malmquist guard: test only stars whose PHOTOSPHERE alone is well above the detection limit
    # (AllWISE 5-sigma ~11.3 in W3, ~8.0 in W4), so that detection does not select upward fluctuations.
    return d[d.pred_w < PRED_LIM[band]]


wc = json.load(open("results/wise_counts.json"))
grid = np.array(wc["mag_grid"])
R_BEAM = {"3": 3.25 / 3600, "4": 6.0 / 3600}   # half-FWHM radii in deg (W3 6.5", W4 12")
out = {"n_rows_fetched": int(N0), "n_clean_ms": int(clean.sum()), "n_blend_ms": int(blend.sum())}
cand_all = []
for band, mmin in (("3", 3.8), ("4", -0.4)):
    d = excess(band, clean | blend, mmin)
    d["is_clean"] = clean[d.index]
    dc = d[d.is_clean]
    db = d[~d.is_clean]
    # chance alignment: background must supply excess flux >= F_obs - F_pred at chi=5 threshold
    f_star = 10 ** (-0.4 * dc.pred_w)
    f_need = f_star * (10 ** (0.4 * 5 * dc.sig) - 1)       # flux that pushes chi to 5
    m_need = -2.5 * np.log10(f_need)
    lat = np.where(np.abs(dc.b) > 20, "hiLat", "loLat")
    Ncum = np.where(lat == "hiLat", np.interp(m_need, grid, wc[f"W{band}_hiLat"]),
                    np.interp(m_need, grid, wc[f"W{band}_loLat"]))
    p_chance = Ncum * np.pi * R_BEAM[band] ** 2
    exp_contam = float(p_chance.sum())
    # per-candidate chance probability using the actual observed excess flux
    f_obs_ex = 10 ** (-0.4 * dc[f"w{band}mpro"]) - f_star
    m_obs_ex = -2.5 * np.log10(np.clip(f_obs_ex, 1e-30, None))
    Nobs = np.where(lat == "hiLat", np.interp(m_obs_ex, grid, wc[f"W{band}_hiLat"]),
                    np.interp(m_obs_ex, grid, wc[f"W{band}_loLat"]))
    dc = dc.assign(p_chance_obs=Nobs * np.pi * R_BEAM[band] ** 2, excess_frac=f_obs_ex / f_star)
    pos, neg = int((dc.chi > 5).sum()), int((dc.chi < -5).sum())
    # injections into clean stars with chi in [-2,2]
    pool = dc[np.abs(dc.chi) < 2]
    inj = {}
    for frac in (0.05, 0.1, 0.2, 0.5, 1.0):
        s = pool.sample(min(3000, len(pool)), random_state=1)
        new = s.col + 2.5 * np.log10(1 + frac)
        chi_new = (new - s.col_phot) / s.sig
        inj[str(frac)] = float((chi_new > 5).mean())
    out[f"W{band}"] = dict(n_tested_clean=int(len(dc)), n_chi_gt5=pos, n_chi_lt_m5=neg,
                           expected_chance_alignment=round(exp_contam, 2),
                           n_tested_blend=int(len(db)), n_blend_chi_gt5=int((db.chi > 5).sum()),
                           blend_rate=float((db.chi > 5).mean()) if len(db) else None,
                           clean_rate=float((dc.chi > 5).mean()), injection_recovery_chi5=inj,
                           median_sig=float(dc.sig.median()))
    dc[["source_id", "chi"]].to_csv(f"results/exp_a_chi_W{band}.csv.gz", index=False, compression="gzip")
    c = dc[dc.chi > 5].copy(); c["band"] = "W" + band
    cand_all.append(c)
cand = pd.concat(cand_all)
keep = ["source_id", "band", "ra", "dec", "l", "b", "parallax", "phot_g_mean_mag", "bp_rp", "MG", "dMG", "ruwe",
        "w1mpro", "w2mpro", "w3mpro", "w3mpro_error", "w4mpro", "w4mpro_error", "ph_qual", "chi", "excess_frac",
        "p_chance_obs", "non_single_star", "phot_variable_flag"]
cand = cand[keep].sort_values("chi", ascending=False)
cand.to_csv("results/exp_a_candidates.csv", index=False)
out["n_candidates_any_band"] = int(cand.source_id.nunique())
out["n_both_bands"] = int((cand.groupby("source_id").band.nunique() == 2).sum())
json.dump(out, open("results/exp_a_summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
pd.set_option("display.width", 250)
print(cand.head(40).to_string())

# ---------------- validation against Patel et al. 2014 (WISE excess Hipparcos stars within 75 pc) ----------------
from astropy.coordinates import SkyCoord
import astropy.units as u
pt = pd.read_csv("data/patel2014_wise_excess.csv")
ra_w = df.ra - (df.pmra.fillna(0) / 3.6e6) * 5.5 / np.cos(np.radians(df.dec))   # back to WISE epoch ~2010.5
de_w = df.dec - (df.pmdec.fillna(0) / 3.6e6) * 5.5
cs = SkyCoord(ra_w.values * u.deg, de_w.values * u.deg)
cp = SkyCoord(pt._RA.values * u.deg, pt._DE.values * u.deg)
ii, dd, _ = cp.match_to_catalog_sky(cs)
pt["sid"] = np.where(dd.arcsec < 5, df.source_id.values[ii], -1)
val = {"patel_total": int(len(pt)), "patel_in_stream": int((pt.sid > 0).sum())}
for band in ("3", "4"):
    d = excess(band, clean | blend, 3.8 if band == "3" else -0.4)
    exc_col = "Exc12" if band == "3" else "Exc22"
    # Patel Exc12/Exc22 = excess in magnitudes over the photosphere; literature-excess = > 0.10 (W3) / 0.15 (W4) mag
    lit = pt[(pt.sid > 0) & (pt[exc_col] > (0.10 if band == "3" else 0.15))]
    tested = lit[lit.sid.isin(d.source_id)]
    flagged = tested[tested.sid.isin(d[d.chi > 5].source_id)]
    # also at a lower threshold
    flagged3 = tested[tested.sid.isin(d[d.chi > 3].source_id)]
    val[f"W{band}"] = dict(lit_excess_in_stream=int(len(lit)), lit_in_tested_set=int(len(tested)),
                           recovered_chi5=int(len(flagged)), recovered_chi3=int(len(flagged3)),
                           lit_excess_mag_of_tested=[float(x) for x in tested[exc_col]],
                           missed=[int(x) for x in tested.HIP[~tested.sid.isin(d[d.chi > 5].source_id)]][:30])
out["validation_patel2014"] = val
json.dump(out, open("results/exp_a_summary.json", "w"), indent=1)
print(json.dumps(val, indent=1))

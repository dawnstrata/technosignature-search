"""Experiment F: 'too faint for their colour' main-sequence stars within 100 pc (a Gaia DR3 version of the
Zackrisson et al. 2018 idea: a star partly enclosed by an opaque, grey swarm would look under-luminous at the same
colour, and if the swarm re-radiates at ~300 K it would also show a mid-IR excess).

Selection: parallax > 10 mas, parallax_over_error > 20, RUWE < 1.2, ipd_frac_multi_peak <= 1, BP/RP excess within
the 3-sigma photometric-quality locus (Riello et al. 2021 C* style, approximated with a running MAD), 0.5 < BP-RP < 4.
Statistic: dMG = MG - running median MG(BP-RP).  Candidates: dMG > +1.5 mag (under-luminous), but not on the white
dwarf/MS-WD sequence (dMG < 4), and not kinematically halo-like (v_tan < 85 km/s).
Controls:
  - kinematic control: metal-poor subdwarfs are under-luminous AND fast; the fraction with dMG > 1.5 is computed for
    v_tan > 150 km/s (positive control: should be high) and v_tan < 50 km/s (where natural under-luminosity is rare);
  - astrometric control: candidates are re-tested at parallax_over_error > 50, where spurious parallaxes vanish;
  - symmetric control: the over-luminous tail (dMG < -1.5) is dominated by binaries/young stars (known natural).
Natural explanations of survivors: young stars seen through edge-on discs (scattered light), unresolved MS+WD,
spurious parallax, very metal-poor thin-disc star, grey extinction by a nearby cloud.
"""
import glob, json
import numpy as np, pandas as pd

df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("data/gaia_wise_plx10/chunk*.csv.gz"))], ignore_index=True)
df["MG"] = df.phot_g_mean_mag + 5 * np.log10(df.parallax / 100)
df["vtan"] = 4.74047 * np.hypot(df.pmra, df.pmdec) / df.parallax
s = df[(df.parallax_over_error > 20) & (df.ruwe < 1.2) & (df.ipd_frac_multi_peak <= 1) & df.bp_rp.between(0.5, 4.0)].copy()
# BP/RP excess-factor quality: residual from running median vs colour
b = np.arange(0.5, 4.05, 0.1)
ib = np.digitize(s.bp_rp, b)
ef = s.phot_bp_rp_excess_factor
r = ef - ef.groupby(ib).transform("median")
mad = r.abs().groupby(ib).transform("median") * 1.4826
s = s[np.abs(r) < 3 * mad]
ib = np.digitize(s.bp_rp, b)
thin = s.vtan < 50
med = s[thin].groupby(ib[thin.values]).MG.median()
cen = b[np.clip(med.index.values, 1, len(b) - 1) - 1] + 0.05
s["dMG"] = s.MG - np.interp(s.bp_rp, cen, med.values)
out = {"n_selected": int(len(s))}
for nm, sel in (("vtan<50", s.vtan < 50), ("50-85", s.vtan.between(50, 85)), ("85-150", s.vtan.between(85, 150)),
                ("vtan>150", s.vtan > 150)):
    t = s[sel]
    out[f"frac_underlum_{nm}"] = dict(n=int(len(t)), n_under=int(((t.dMG > 1.5) & (t.dMG < 4)).sum()),
                                      frac=float(((t.dMG > 1.5) & (t.dMG < 4)).mean()),
                                      n_over=int((t.dMG < -1.5).sum()))
cand = s[(s.dMG > 1.5) & (s.dMG < 4) & (s.vtan < 85)].copy()
cand["robust_plx"] = cand.parallax_over_error > 50
cand3 = pd.read_csv("results/exp_a_candidates.csv")
cand["w3_excess"] = cand.source_id.isin(cand3.source_id)
cols = ["source_id", "ra", "dec", "l", "b", "parallax", "parallax_over_error", "phot_g_mean_mag", "bp_rp", "MG", "dMG",
        "vtan", "ruwe", "w1mpro", "w3mpro", "w4mpro", "ph_qual", "phot_variable_flag", "non_single_star", "robust_plx",
        "w3_excess"]
cand = cand.sort_values("dMG", ascending=False)[cols]
cand.to_csv("results/exp_f_underluminous.csv", index=False)
out["n_candidates_vtan<85"] = int(len(cand))
out["n_candidates_robust_plx"] = int(cand.robust_plx.sum())
out["n_candidates_with_w3_excess"] = int(cand.w3_excess.sum())
json.dump(out, open("results/exp_f_summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
pd.set_option("display.width", 250)
print(cand.head(40).to_string())

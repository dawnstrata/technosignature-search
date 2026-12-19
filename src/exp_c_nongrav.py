"""Experiment C1: asteroids (no coma reported, SBDB kind 'a') whose fitted non-gravitational accelerations cannot be
explained by solar radiation pressure (SRP) on a rock of their size, or by Yarkovsky drift.

For SBDB asteroid solutions with a radial A1 (JPL asteroid model g(r) = (1 au/r)^2):
   a_rad(1 au) [m/s^2] = A1 [au/d^2] * AU/day^2
   implied area-to-mass  A/m = a_rad / (P0 (1+p_refl)),  P0 = 4.56e-6 N/m^2, take 1+p = 1.3 (mid; range 1-2)
   expected A/m of a sphere = 1.5/(rho D)  with D from H and albedo
We report the implied bulk density rho_imp = 1.5/(D * A/m) for albedo 0.05..0.5 (D range), and flag
   rho_imp(max over albedo range, 1+p=2) < 0.1 g/cc  as 'not a plain rock under SRP' (natural options: outgassing
   'dark comet', fluffy/aggregate, wrong H, mis-modelled astrometry; human options: spent rocket stages -> e.g. 2020 SO
   was identified this way).
Transverse A2 is compared with the Yarkovsky envelope: |A2| <= A2max(D) using the empirical scaling
   |A2| ~ 2.5e-14 au/d^2 * (1 km / D)  (an upper envelope of Farnocchia+2013 / Greenberg+2020 detections, D in km,
   for rho ~ 1-2 g/cc, obliquity-optimal) -- objects above 10x envelope are flagged.
Validation: published SRP detections of small natural NEOs (2009 BD, 2012 LA, 2011 MD, 2012 TC4, 2015 TC25) should
not be flagged as extreme; published dark comets (Seligman+2023: 2003 RM, 1998 KY26, 2005 VL1, 2016 NJ33, 2010 VL65,
2006 RH120, 2010 RF12) should land in the flagged region when their A1 or A2 are significant.
'Control': the full population distribution of A2*D (robust outlier test).
"""
import json
import numpy as np, pandas as pd

AU, DAY = 1.495978707e11, 86400.0
P0 = 4.56e-6
d = json.load(open("data/sbdb_ast_nongrav.json"))
df = pd.DataFrame(d["data"], columns=d["fields"])
for c in ["A1", "A1_sigma", "A2", "A2_sigma", "A3", "A3_sigma", "H", "diameter", "albedo", "a", "e", "i", "q",
          "n_obs_used", "data_arc"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df = df[~df.full_name.str.contains("Oumuamua")]   # interstellar, handled in literature


def D_km(H, p):
    return 1329.0 / np.sqrt(p) * 10 ** (-H / 5)


df["D_lo"] = np.where(df.diameter.notna(), df.diameter, D_km(df.H, 0.5))
df["D_hi"] = np.where(df.diameter.notna(), df.diameter, D_km(df.H, 0.05))
# --- radial ---
r = df[df.A1.notna()].copy()
r["A1_snr"] = r.A1 / r.A1_sigma
r["a_rad"] = r.A1 * AU / DAY ** 2
r["Am_mid"] = r.a_rad / (P0 * 1.3)
for tag, D in (("lo", "D_lo"), ("hi", "D_hi")):
    # most generous density: large D and reflectivity factor 2 lowers A/m
    r[f"rho_imp_{tag}"] = 1.5 / (r[D] * 1e3 * (r.a_rad / (P0 * 2.0))) / 1e3  # g/cc
r["rho_imp_max"] = r[["rho_imp_lo", "rho_imp_hi"]].max(axis=1)
r["flag_radial"] = (r.A1_snr > 3) & ((r.A1 < 0) | (r.rho_imp_max < 0.1))
# --- transverse vs Yarkovsky ---
t = df[df.A2.notna()].copy()
t["A2_snr"] = np.abs(t.A2 / t.A2_sigma)
t["A2_env"] = 2.5e-14 / t.D_lo  # use the SMALL diameter (most generous envelope)
t["A2_over_env"] = np.abs(t.A2) / t.A2_env
t["flag_transverse"] = (t.A2_snr > 3) & (t.A2_over_env > 10)
# out-of-plane A3: neither SRP nor Yarkovsky gives a large normal component
a3 = df[df.A3.notna()].copy()
a3["A3_snr"] = np.abs(a3.A3 / a3.A3_sigma)
a3["flag_normal"] = a3.A3_snr > 3
# robust population outlier on log|A2|*D_lo
x = np.log10(np.abs(t.A2) * t.D_lo)
med, mad = np.nanmedian(x), 1.4826 * np.nanmedian(np.abs(x - np.nanmedian(x)))
t["A2D_robust_z"] = (x - med) / mad

dark = ["2003 RM", "1998 KY26", "2005 VL1", "2016 NJ33", "2010 VL65", "2006 RH120", "2010 RF12",
        # Seligman+2024 (arXiv:2412.07603) additions found in its tables
        "2001 ME1", "2005 UY6", "1998 FR11", "2012 UR158", "2016 GW221", "2013 XY20", "2013 BA74", "2014 XK6"]
later_comet = ["2008 GO98", "1998 SH2"]  # NG anomaly preceded/accompanied detection of activity (362P; P/1998 SH2 2025)
srp_nat = ["2009 BD", "2012 LA", "2011 MD", "2012 TC4", "2015 TC25"]


def has(names, s):
    return any(f"({n})" in s or n in s for n in names)


val = {}
for n in dark + srp_nat + later_comet:
    rr = r[r.full_name.str.contains(n, regex=False)]
    tt = t[t.full_name.str.contains(n, regex=False)]
    val[n] = dict(in_db=bool(len(rr) or len(tt)),
                  A1_snr=float(rr.A1_snr.iloc[0]) if len(rr) else None,
                  rho_imp_max=float(rr.rho_imp_max.iloc[0]) if len(rr) else None,
                  flag_radial=bool(rr.flag_radial.iloc[0]) if len(rr) else None,
                  A2_snr=float(tt.A2_snr.iloc[0]) if len(tt) else None,
                  A2_over_env=float(tt.A2_over_env.iloc[0]) if len(tt) else None,
                  flag_transverse=bool(tt.flag_transverse.iloc[0]) if len(tt) else None,
                  A3_snr=float(a3[a3.full_name.str.contains(n, regex=False)].A3_snr.iloc[0]) if a3.full_name.str.contains(n, regex=False).any() else None,
                  group="dark_comet" if n in dark else ("later_active" if n in later_comet else "srp_natural"))
    v = val[n]; v["flagged_any"] = bool(v["flag_radial"] or v["flag_transverse"] or (v["A3_snr"] or 0) > 3)
cols_r = ["full_name", "class", "H", "D_lo", "D_hi", "A1", "A1_snr", "Am_mid", "rho_imp_max", "data_arc", "n_obs_used",
          "flag_radial"]
cols_t = ["full_name", "class", "H", "D_lo", "A2", "A2_snr", "A2_over_env", "A2D_robust_z", "flag_transverse"]
r.sort_values("rho_imp_max")[cols_r].to_csv("results/exp_c1_radial.csv", index=False)
t.sort_values("A2_over_env", ascending=False)[cols_t].to_csv("results/exp_c1_transverse.csv", index=False)
dk = [v for v in val.values() if v["group"] == "dark_comet" and v["in_db"]]
completeness = dict(dark_in_db=len(dk), dark_flagged=sum(v["flagged_any"] for v in dk),
                    srp_natural_flagged=sum(v["flagged_any"] for v in val.values() if v["group"] == "srp_natural"),
                    later_active_flagged=sum(v["flagged_any"] for v in val.values() if v["group"] == "later_active"))
known = dark + srp_nat + later_comet
def unknown(names): return [n for n in names if not any(k in n for k in known)]
summ = dict(completeness=completeness, normal_A3_flagged=a3[a3.flag_normal][["full_name","A3","A3_snr"]].to_dict("records"),
            unexplained_flags=unknown(list(r[r.flag_radial].full_name) + list(t[t.flag_transverse].full_name)),n_with_A1=int(len(r)), n_A1_gt3sig=int((r.A1_snr > 3).sum()), n_flag_radial=int(r.flag_radial.sum()),
            n_with_A2=int(len(t)), n_A2_gt3sig=int((t.A2_snr > 3).sum()), n_flag_transverse=int(t.flag_transverse.sum()),
            validation=val,
            flagged_radial=r[r.flag_radial][cols_r].to_dict("records"),
            flagged_transverse=t[t.flag_transverse].sort_values("A2_over_env", ascending=False)[cols_t].to_dict("records"))
json.dump(summ, open("results/exp_c1_summary.json", "w"), indent=1, default=float)
pd.set_option("display.width", 250)
print({k: v for k, v in summ.items() if k.startswith("n_")})
print(r.sort_values("rho_imp_max")[cols_r].to_string())
print(t[t.flag_transverse].sort_values("A2_over_env", ascending=False)[cols_t].to_string())
print(json.dumps(val, indent=0))

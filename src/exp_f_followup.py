"""F follow-up on the bright (G<17), robust-parallax, v_tan<85 km/s under-luminous shortlist:
 (1) Gaia DR3 radial velocity -> total space velocity (subdwarfs hide behind low v_tan);
 (2) GALEX GUVcat (VizieR II/335/galex_ais) NUV within 5": a white-dwarf companion makes a K/M dwarf UV-bright,
     compared with a control of normal main-sequence stars of the same colour (|dMG|<0.3);
Writes results/exp_f_followup.csv and summary json."""
import glob, json, time
import numpy as np, pandas as pd
from astroquery.vizier import Vizier
from astropy.coordinates import SkyCoord
import astropy.units as u
sl = pd.read_csv("results/exp_f_shortlist.csv")
df = pd.concat([pd.read_csv(f, usecols=["source_id", "radial_velocity", "pmra", "pmdec", "parallax", "phot_g_mean_mag",
                                        "bp_rp", "ruwe", "ra", "dec"]) for f in glob.glob("data/gaia_wise_plx10/*.gz")])
sl = sl.merge(df[["source_id", "radial_velocity", "pmra", "pmdec"]], on="source_id", how="left")
sl["vtot"] = np.sqrt(sl.vtan ** 2 + sl.radial_velocity ** 2)
# control: normal MS stars, same colour range, G<17, matched count x3
ms = df[(df.phot_g_mean_mag < 17) & df.bp_rp.between(sl.bp_rp.min(), sl.bp_rp.max()) & (df.ruwe < 1.2)].copy()
ms["MG"] = ms.phot_g_mean_mag + 5 * np.log10(ms.parallax / 100)
ctl = ms.sample(3 * len(sl), random_state=2)
v = Vizier(columns=["NUVmag", "FUVmag", "_r"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu", timeout=120)
def nuv(t):
    dt = -9.0  # Gaia 2016 -> GALEX ~2007
    ra = t.ra + t.pmra.fillna(0) / 3.6e6 * dt / np.cos(np.radians(t.dec)); de = t.dec + t.pmdec.fillna(0) / 3.6e6 * dt
    c = SkyCoord(ra.values * u.deg, de.values * u.deg)
    for k in range(4):
        try:
            r = v.query_region(c, radius=5 * u.arcsec, catalog="II/335/galex_ais"); break
        except Exception:
            time.sleep(10 * 2 ** k); r = None
    out = np.full(len(t), np.nan)
    if r and len(r):
        x = r[0].to_pandas().sort_values("_r").drop_duplicates("_q")
        for _, row in x.iterrows():
            out[int(row._q) - 1] = row.NUVmag
    return out
sl["NUV"] = nuv(sl); ctl["NUV"] = nuv(ctl)
sl["NUV_G"] = sl.NUV - sl.phot_g_mean_mag; ctl["NUV_G"] = ctl.NUV - ctl.phot_g_mean_mag
# colour-matched comparison: residual NUV-G relative to control running median vs bp_rp
cb = np.arange(1.5, 4.1, 0.25)
med = ctl.groupby(np.digitize(ctl.bp_rp, cb)).NUV_G.median()
sl["NUV_G_resid"] = sl.NUV_G - np.interp(sl.bp_rp, cb[np.clip(med.index.values, 1, len(cb) - 1) - 1] + 0.125, med.values)
sl.to_csv("results/exp_f_followup.csv", index=False)
out = dict(n=int(len(sl)), n_rv=int(sl.radial_velocity.notna().sum()), n_vtot_gt85=int((sl.vtot > 85).sum()),
           n_nuv=int(sl.NUV.notna().sum()), n_nuv_ctl=int(ctl.NUV.notna().sum()), n_ctl=int(len(ctl)),
           frac_nuv_detected=float(sl.NUV.notna().mean()), frac_nuv_detected_ctl=float(ctl.NUV.notna().mean()),
           n_uv_bright_resid_lt_m1=int((sl.NUV_G_resid < -1).sum()))
json.dump(out, open("results/exp_f_followup.json", "w"), indent=1)
print(json.dumps(out, indent=1))
pd.set_option("display.width", 250)
print(sl[["source_id", "phot_g_mean_mag", "bp_rp", "dMG", "vtan", "radial_velocity", "vtot", "NUV", "NUV_G_resid"]].to_string())

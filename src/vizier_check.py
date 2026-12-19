"""Candidate cross-checks through VizieR (CfA mirror) while SIMBAD is unavailable.
For each candidate position: nearest entry within R arcsec in
  VIII/65/nvss (NVSS 1.4 GHz; radio counterpart => background AGN / dusty galaxy, the Hephaistos contamination test),
  VIII/92/first14 (FIRST),  B/vsx/vsx (AAVSO VSX variables),  J/ApJS/212/10 (Patel+14 WISE excess),
  J/AJ/162/282? (skip)  II/328/allwise neighbours count within 10" (crowding),
  V/154/sdss16 galaxies within 6" (class=3)  [northern only]
Usage: python src/vizier_check.py results/<file>.csv [radius_arcsec]"""
import sys, time
import numpy as np, pandas as pd
from astroquery.vizier import Vizier
import astropy.units as u
from astropy.coordinates import SkyCoord
CATS = {"nvss": ("VIII/65/nvss", 15), "first": ("VIII/92/first14", 5), "vsx": ("B/vsx/vsx", 5),
        "allwise_n10": ("II/328/allwise", 10), "sdss_gal": ("V/154/sdss16", 6), "patel14": ("J/ApJS/212/10/catalog", 5)}
v = Vizier(columns=["*", "_r"], row_limit=50, vizier_server="vizier.cfa.harvard.edu", timeout=60)
fn = sys.argv[1]
df = pd.read_csv(fn).drop_duplicates("source_id")
rows = []
for _, r in df.iterrows():
    c = SkyCoord(r.ra * u.deg, r.dec * u.deg)
    rec = {"source_id": r.source_id}
    for key, (cat, rad) in CATS.items():
        res = None
        for t in range(3):
            try:
                res = v.query_region(c, radius=rad * u.arcsec, catalog=cat); break
            except Exception:
                time.sleep(5 * 2 ** t)
        if res is None:
            rec[key] = "ERR"; continue
        if len(res) == 0:
            rec[key] = 0 if key == "allwise_n10" else ""; continue
        t_ = res[0]
        if key == "allwise_n10":
            rec[key] = len(t_)
        elif key == "sdss_gal":
            g = t_[t_["class"] == 3] if "class" in t_.colnames else t_[:0]
            rec[key] = f"{len(g)} gal" if len(g) else ""
        elif key == "vsx":
            rec[key] = f"{t_['Name'][0]} ({t_['Type'][0]})"
        elif key in ("nvss", "first"):
            fcol = "S1.4" if "S1.4" in t_.colnames else ("Fint" if "Fint" in t_.colnames else t_.colnames[3])
            rec[key] = f"{float(t_[fcol][0]):.1f} mJy @ {float(t_['_r'][0]) * (3600 if float(t_['_r'][0]) < 1 else 1):.1f}"
        else:
            rec[key] = f"HIP {t_['HIP'][0]}"
    rows.append(rec); print(rec, flush=True)
out = df.merge(pd.DataFrame(rows), on="source_id")
out.to_csv(fn.replace(".csv", "_vizier.csv"), index=False)

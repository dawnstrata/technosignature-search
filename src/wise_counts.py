"""Background-source number counts in WISE W3 and W4 from AllWISE (IRSA TAP), in random high-latitude fields
(|b| > 20 deg) and a few low-latitude fields, to estimate how often an unrelated source inside the WISE beam
would mimic a stellar mid-IR excess (the contamination mechanism found for Project Hephaistos candidates).
Output: results/wise_counts.json with cumulative surface densities N(>F) per deg^2 for W3, W4."""
import json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from net import tap, IRSA
rng = np.random.default_rng(3)
fields = []
while len(fields) < 12:
    l, b = rng.uniform(0, 360), np.degrees(np.arcsin(rng.uniform(-1, 1)))
    if abs(b) > 20:
        fields.append((l, b))
fields += [(30.0, 5.0), (120.0, -8.0), (250.0, 10.0)]
from astropy.coordinates import SkyCoord
import astropy.units as u
R = 0.5  # deg radius
res = {"fields": [], "radius_deg": R}
w3all, w4all, area_hi = [], [], 0.0
w3lo, w4lo, area_lo = [], [], 0.0
for l, b in fields:
    c = SkyCoord(l=l * u.deg, b=b * u.deg, frame="galactic").icrs
    q = (f"SELECT w3mpro, w3snr, w4mpro, w4snr, ext_flg FROM allwise_p3as_psd WHERE "
         f"CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{c.ra.deg},{c.dec.deg},{R}))=1")
    df = tap(IRSA, q, timeout=300)
    a = np.pi * R ** 2
    w3 = df.w3mpro[df.w3snr > 3].values; w4 = df.w4mpro[df.w4snr > 3].values
    if abs(b) > 20:
        w3all += list(w3); w4all += list(w4); area_hi += a
    else:
        w3lo += list(w3); w4lo += list(w4); area_lo += a
    res["fields"].append(dict(l=l, b=b, n=len(df), n_w3=len(w3), n_w4=len(w4)))
    print(l, b, len(df), len(w3), len(w4), flush=True)
grid = np.arange(4.0, 13.01, 0.25)
res["mag_grid"] = grid.tolist()
for nm, arr, area in (("W3_hiLat", w3all, area_hi), ("W4_hiLat", w4all, area_hi),
                      ("W3_loLat", w3lo, area_lo), ("W4_loLat", w4lo, area_lo)):
    arr = np.array(arr)
    res[nm] = [float((arr < m).sum() / area) for m in grid]
json.dump(res, open("results/wise_counts.json", "w"), indent=1)

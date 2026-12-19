"""Stream Gaia DR3 x AllWISE (best neighbour) for stars with parallax > PLX_MIN mas, in source_id (HEALPix) chunks.
Resumable: one small parquet-free CSV.gz per chunk under data/gaia_wise/, ledger = existing files.
Usage: python src/fetch_gaia_wise.py [nchunks] [plx_min]
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from net import tap, GAIA

N = int(sys.argv[1]) if (len(sys.argv) > 1 and __name__ == '__main__') else 384
PLX = float(sys.argv[2]) if (len(sys.argv) > 2 and __name__ == '__main__') else 10.0
NPIX12 = 12 * 4 ** 12
STEP = 34359738368  # source_id per level-12 pixel
out = f"data/gaia_wise_plx{PLX:g}"
os.makedirs(out, exist_ok=True)
COLS = ("g.source_id,g.ra,g.dec,g.l,g.b,g.ecl_lon,g.ecl_lat,g.parallax,g.parallax_over_error,g.pmra,g.pmdec,"
        "g.phot_g_mean_mag,g.bp_rp,g.ruwe,g.ipd_frac_multi_peak,g.ipd_gof_harmonic_amplitude,"
        "g.phot_bp_rp_excess_factor,g.non_single_star,g.phot_variable_flag,g.radial_velocity,"
        "a.angular_distance,a.number_of_neighbours,w.w1mpro,w.w1mpro_error,w.w2mpro,w.w2mpro_error,w.w3mpro,w.w3mpro_error,"
        "w.w4mpro,w.w4mpro_error,w.ph_qual,w.cc_flags,w.ext_flag,w.var_flag")
if __name__ == '__main__':
  for k in range(N):
      fn = f"{out}/chunk{k:04d}.csv.gz"
      if os.path.exists(fn):
          continue
      lo = (NPIX12 * k // N) * STEP
      hi = (NPIX12 * (k + 1) // N) * STEP - 1
      q = (f"SELECT {COLS} FROM gaiadr3.gaia_source g JOIN gaiadr3.allwise_best_neighbour a USING (source_id) "
           f"JOIN gaiadr1.allwise_original_valid w ON a.allwise_oid = w.allwise_oid "
           f"WHERE g.source_id BETWEEN {lo} AND {hi} AND g.parallax > {PLX}")
      t0 = time.time()
      try:
          df = tap(GAIA, q, timeout=120, tries=2)
      except Exception as e:
          # fall back to 8 sub-ranges (some chunks make the ESA join slow)
          import pandas as pd
          parts, ok = [], True
          for s_ in range(8):
              l2 = lo + (hi - lo) * s_ // 8; h2 = lo + (hi - lo) * (s_ + 1) // 8 - (0 if s_ == 7 else 1)
              q2 = q.replace(f"BETWEEN {lo} AND {hi}", f"BETWEEN {l2} AND {h2}")
              try:
                  parts.append(tap(GAIA, q2, timeout=120, tries=3))
              except Exception as e2:
                  ok = False; print(k, s_, "SUBFAILED", e2, flush=True); break
          if not ok:
              continue
          df = pd.concat(parts, ignore_index=True)
      if len(df) >= 49999:
          print(k, "WARNING row cap hit", flush=True)
      df.to_csv(fn, index=False, compression="gzip")
      print(k, len(df), f"{time.time()-t0:.0f}s", flush=True)

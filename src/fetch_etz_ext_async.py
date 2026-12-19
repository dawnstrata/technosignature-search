"""Extension for Experiment E: stars at 100-200 pc (5 < parallax <= 10 mas) within 5 deg of the ecliptic: one ESA TAP async job per chunk range,
several jobs in flight, results saved with the same chunk file names as fetch_gaia_wise.py.
Usage: python src/fetch_gaia_wise_async.py first last [inflight]"""
import io, os, sys, time
import requests, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from fetch_gaia_wise import COLS, NPIX12, STEP, N  # noqa
out = "data/gaia_wise_plx5to10_ecl5"; os.makedirs(out, exist_ok=True)
BASE = "https://gea.esac.esa.int/tap-server/tap/async"
first, last = int(sys.argv[1]), int(sys.argv[2])
inflight = int(sys.argv[3]) if len(sys.argv) > 3 else 4
todo = [k for k in range(first, last + 1) if not os.path.exists(f"{out}/chunk{k:04d}.csv.gz")]
jobs = {}
def submit(k):
    lo = (NPIX12 * k // N) * STEP; hi = (NPIX12 * (k + 1) // N) * STEP - 1
    q = (f"SELECT {COLS} FROM gaiadr3.gaia_source g JOIN gaiadr3.allwise_best_neighbour a USING (source_id) "
         f"JOIN gaiadr1.allwise_original_valid w ON a.allwise_oid = w.allwise_oid "
         f"WHERE g.source_id BETWEEN {lo} AND {hi} AND g.parallax > 5 AND g.parallax <= 10 AND ABS(g.ecl_lat) < 5")
    r = requests.post(BASE, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "PHASE": "RUN", "QUERY": q},
                      allow_redirects=False, timeout=60)
    loc = r.headers.get("Location")
    if not loc:
        raise RuntimeError(f"submit failed {r.status_code} {r.text[:200]}")
    return loc, time.time()
while todo or jobs:
    while todo and len(jobs) < inflight:
        k = todo.pop(0)
        try:
            jobs[k] = submit(k); print("submitted", k, flush=True)
        except Exception as e:
            print("submit error", k, e, flush=True); todo.append(k); time.sleep(20); break
    time.sleep(10)
    for k in list(jobs):
        loc, t0 = jobs[k]
        try:
            ph = requests.get(loc + "/phase", timeout=30).text.strip()
        except Exception:
            continue
        if ph == "COMPLETED":
            txt = requests.get(loc + "/results/result", timeout=300).text
            df = pd.read_csv(io.StringIO(txt))
            df.to_csv(f"{out}/chunk{k:04d}.csv.gz", index=False, compression="gzip")
            print(k, len(df), f"{time.time()-t0:.0f}s async", flush=True); del jobs[k]
        elif ph in ("ERROR", "ABORTED"):
            print("job", k, ph, requests.get(loc + "/error", timeout=30).text[:200], flush=True)
            del jobs[k]; todo.append(k)

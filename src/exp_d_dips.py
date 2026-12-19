"""Experiment D: aperiodic, non-transit-like dimming events in TESS light curves of Earth-Transit-Zone stars vs a
matched control strip.

Sample  : stars from the Exp A/E Gaia x AllWISE stream (parallax > 10 mas), G < 15.
          ETZ = |beta| < 0.264 deg.  Control = parallel strips 0.8 < |beta| < 3.0 deg, matched 1:1 in G and BP-RP.
Data    : SPOC 2-min light curves (product type LC) and TESS-SPOC FFI HLSP light curves from MAST, streamed into memory
          one file at a time and discarded (only event rows are kept).
Search  : PDCSAP flux, quality == 0, per-sector normalisation, 1.5-day running-median detrend, binned to 30 min;
          events = runs of >= 3 consecutive 30-min bins below -4 sigma (robust).  For every event we record time,
          depth, duration and an asymmetry index (time from start to minimum / total duration).
Classification:
          'systematic'  -- event time shared (within 0.5 d) by >= 3 other stars in the same sector (spacecraft);
          'periodic'    -- >= 2 events of similar depth/duration in the star consistent with a fixed period (EB/planet);
          'edge'        -- within 0.5 d of a data gap or sector edge (scattered light / thermal settling);
          'aperiodic'   -- everything else (the interesting class).
Injection: Boyajian-like dips (skewed Gaussian shape, depth 1-20 %, duration 0.5-4 d) injected into each light curve
          (one per sector, away from the real events) and searched with the identical code -> completeness.
Ledger  : results/exp_d/ledger.jsonl (resumable).
"""
import io, json, os, sys, time, glob
import numpy as np, pandas as pd, requests
from astropy.io import fits

OUT = "results/exp_d"
os.makedirs(OUT, exist_ok=True)
LEDGER = f"{OUT}/ledger.jsonl"
rng = np.random.default_rng(99)
MAXSEC = 3


def build_sample():
    fn = f"{OUT}/sample.csv"
    if os.path.exists(fn):
        return pd.read_csv(fn)
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("data/gaia_wise_plx10/chunk*.csv.gz"))], ignore_index=True)
    df = df[(df.phot_g_mean_mag < 15) & df.bp_rp.notna()]
    etz = df[np.abs(df.ecl_lat) < 0.264].copy(); etz["group"] = "ETZ"
    pool = df[(np.abs(df.ecl_lat) > 0.8) & (np.abs(df.ecl_lat) < 3.0)].copy()
    used = set(); ctl = []
    for _, r in etz.iterrows():
        d = np.hypot(pool.phot_g_mean_mag - r.phot_g_mean_mag, 2 * (pool.bp_rp - r.bp_rp))
        for j in np.argsort(d.values):
            sid = pool.source_id.values[j]
            if sid not in used:
                used.add(sid); ctl.append(pool.iloc[j]); break
    ctl = pd.DataFrame(ctl); ctl["group"] = "CTL"
    s = pd.concat([etz, ctl])[["source_id", "ra", "dec", "pmra", "pmdec", "ecl_lat", "phot_g_mean_mag", "bp_rp",
                               "parallax", "group"]]
    s.to_csv(fn, index=False)
    return s


def tic_lookup(sample):
    """TIC v8.2 (VizieR IV/39/tic82, CfA mirror): nearest TIC within 3 arcsec of the Gaia position propagated to J2000."""
    fn = f"{OUT}/tic.csv"
    if os.path.exists(fn):
        return pd.read_csv(fn)
    from astroquery.vizier import Vizier
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    v = Vizier(columns=["TIC", "RAJ2000", "DEJ2000", "Tmag", "_r"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu",
               timeout=120)
    dt = -16.0
    ra0 = sample.ra + sample.pmra.fillna(0) / 3.6e6 * dt / np.cos(np.radians(sample.dec))
    de0 = sample.dec + sample.pmdec.fillna(0) / 3.6e6 * dt
    rows = []
    for k in range(0, len(sample), 100):
        c = SkyCoord(ra0.values[k:k + 100] * u.deg, de0.values[k:k + 100] * u.deg)
        for t in range(4):
            try:
                res = v.query_region(c, radius=3 * u.arcsec, catalog="IV/39/tic82")
                break
            except Exception as e:  # noqa
                print("vizier tic error", e, flush=True); time.sleep(10 * 2 ** t); res = None
        if res and len(res):
            t_ = res[0].to_pandas()
            t_ = t_.sort_values("_r").drop_duplicates("_q")
            for _, r in t_.iterrows():
                rows.append(dict(GAIA=int(sample.source_id.values[k + int(r._q) - 1]), ID=int(r.TIC), Tmag=r.Tmag))
        print("tic", k, len(rows), flush=True)
    t = pd.DataFrame(rows)
    t.to_csv(fn, index=False)
    return t


def sectors_for(sample):
    from tess_stars2px import tess_stars2px_function_entry as t2p
    out = t2p(np.arange(len(sample)), sample.ra.values, sample.dec.values)
    d = {}
    for i, sec in zip(out[0], out[3]):
        d.setdefault(int(sample.tic.values[i]), set()).add(int(sec))
    return {k: sorted(v) for k, v in d.items()}


def hlsp_uri(tic, sec):
    t = f"{tic:016d}"
    return (f"https://archive.stsci.edu/hlsps/tess-spoc/s{sec:04d}/target/{t[0:4]}/{t[4:8]}/{t[8:12]}/{t[12:16]}/"
            f"hlsp_tess-spoc_tess_phot_{t}-s{sec:04d}_tess_v1_lc.fits")


def lc_products(tic):
    from astroquery.mast import Observations
    for t in range(4):
        try:
            obs = Observations.query_criteria(target_name=str(tic), dataproduct_type="timeseries",
                                              obs_collection=["TESS", "HLSP"])
            if len(obs) == 0:
                return []
            obs = obs[[p in ("SPOC", "TESS-SPOC") for p in obs["provenance_name"]]]
            if len(obs) == 0:
                return []
            prods = Observations.get_product_list(obs)
            urls = []
            for p in prods:
                f = p["productFilename"]
                if f.endswith("_lc.fits") or (f.endswith("llc.fits") and "tess-spoc" in f):
                    urls.append(p["dataURI"])
            urls = sorted(set(urls), key=lambda u: ("HLSP" in u, u))   # 2-min SPOC first
            return urls
        except Exception:  # noqa
            time.sleep(10 * 2 ** t)
    return None


def fetch_lc(uri):
    url = uri if uri.startswith("http") else "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + uri
    for t in range(4):
        try:
            r = requests.get(url, timeout=120)
            if r.status_code == 404:
                return None
            if r.status_code == 200:
                with fits.open(io.BytesIO(r.content)) as h:
                    d = h[1].data; hdr = h[0].header
                    tt = np.array(d["TIME"], float); f = np.array(d["PDCSAP_FLUX"], float)
                    q = np.array(d["QUALITY"], int)
                    sector = hdr.get("SECTOR", -1)
                m = np.isfinite(tt) & np.isfinite(f) & (q == 0)
                return sector, tt[m], f[m]
        except Exception:  # noqa
            pass
        time.sleep(5 * 2 ** t)
    return None


def prep(t, f):
    """normalise, detrend with 1.5-d running median, bin to 30 min"""
    f = f / np.nanmedian(f)
    edges = np.arange(t.min(), t.max() + 1 / 48, 1 / 48)
    idx = np.digitize(t, edges)
    g = pd.DataFrame({"i": idx, "t": t, "f": f}).groupby("i").mean()
    tb, fb = g.t.values, g.f.values
    trend = pd.Series(fb).rolling(72, center=True, min_periods=12).median().values
    r = fb - trend
    return tb, r


def find_events(tb, r, k=4.0, nmin=3):
    good = np.isfinite(r)
    tb, r = tb[good], r[good]
    if len(r) < 100:
        return [], np.nan
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    low = r < -k * sig
    ev = []
    i = 0
    gaps = np.where(np.diff(tb) > 0.5)[0]
    gap_t = np.r_[tb[0], tb[gaps], tb[gaps + 1], tb[-1]]
    while i < len(r):
        if low[i]:
            j = i
            while j + 1 < len(r) and low[j + 1] and tb[j + 1] - tb[j] < 0.05:
                j += 1
            if j - i + 1 >= nmin:
                seg = slice(i, j + 1)
                imin = i + np.argmin(r[seg])
                dur = tb[j] - tb[i] + 1 / 48
                ev.append(dict(t0=float(tb[imin]), depth=float(-r[imin]), dur=float(dur), snr=float(-r[imin] / sig),
                               asym=float((tb[imin] - tb[i] + 1 / 96) / dur),
                               edge=bool(np.min(np.abs(gap_t - tb[imin])) < 0.5)))
            i = j + 1
        else:
            i += 1
    return ev, float(sig)


def inject(tb, r, sig):
    """skewed dip; returns injected residuals and truth"""
    depth = 10 ** rng.uniform(np.log10(0.002), np.log10(0.2))
    dur = rng.uniform(0.5, 4.0)
    t0 = rng.uniform(tb.min() + dur, tb.max() - dur)
    skew = rng.choice([0.25, 0.5, 0.75])
    x = tb - t0
    w1, w2 = dur * skew / 2.5, dur * (1 - skew) / 2.5
    prof = np.where(x < 0, np.exp(-0.5 * (x / w1) ** 2), np.exp(-0.5 * (x / w2) ** 2))
    return r - depth * prof, dict(t0=t0, depth=depth, dur=dur, snr_true=depth / sig if sig else np.nan)


def batch_products(tics):
    """one MAST query per 40 TICs -> {tic: [uris]} (2-min SPOC first, then TESS-SPOC FFI HLSP)"""
    fn = f"{OUT}/products.json"
    cache = json.load(open(fn)) if os.path.exists(fn) else {}
    from astroquery.mast import Observations
    todo = [t for t in tics if str(t) not in cache]
    for k in range(0, len(todo), 40):
        grp = [str(t) for t in todo[k:k + 40]]
        for att in range(4):
            try:
                obs = Observations.query_criteria(target_name=grp, dataproduct_type="timeseries",
                                                  obs_collection=["TESS", "HLSP"])
                obs = obs[[p in ("SPOC", "TESS-SPOC") for p in obs["provenance_name"]]]
                prods = Observations.get_product_list(obs) if len(obs) else []
                res = {g: [] for g in grp}
                for p in prods:
                    f = p["productFilename"]
                    if not f.endswith("_lc.fits"):
                        continue
                    tic = str(int(f.split("-")[1].split("_")[-1])) if "hlsp" in f else str(int(f.split("-")[2]))
                    if tic in res:
                        res[tic].append(p["dataURI"])
                for g in res:
                    res[g] = sorted(set(res[g]), key=lambda u: ("HLSP" in u, u))
                cache.update(res); break
            except Exception as e:  # noqa
                print("mast batch error", e, flush=True); time.sleep(15 * 2 ** att)
        json.dump(cache, open(fn, "w"))
        print("products", k + len(grp), "/", len(todo), flush=True)
    return cache


PRODUCTS = {}
SECTORS = {}
MAXSECTOR = 99   # tess-point also lists planned sectors; unreleased ones just return 404


def process_star(row):
    secs = SECTORS.get(int(row.tic), [])
    prods = [hlsp_uri(int(row.tic), sc) for sc in sorted(secs, reverse=True) if sc <= MAXSECTOR]
    rec = dict(source_id=int(row.source_id), tic=int(row.tic), group=row.group, n_lc=0, events=[], inj=[], sigmas=[])
    if prods is None:
        rec["error"] = "mast"; return rec
    seen = set()
    for uri in prods:
        if len(seen) >= MAXSEC:
            break

        x = fetch_lc(uri)
        if x is None or len(x[1]) < 500:
            continue
        sector, t, f = x
        key = (sector, "ffi")
        if sector in seen:      # keep one product per sector (2-min preferred: sorted list puts HLSP first, so allow
            continue            # override below)
        seen.add(sector)
        tb, r = prep(t, f)
        ev, sig = find_events(tb, r)
        for e in ev:
            e["sector"] = int(sector); e["prod"] = key[1]
        rec["events"] += ev; rec["sigmas"].append((int(sector), sig)); rec["n_lc"] += 1
        # one injection per sector
        good = np.isfinite(r)
        if good.sum() > 200 and np.isfinite(sig):
            ri, truth = inject(tb[good], r[good], sig)
            ev2, _ = find_events(tb[good], ri)
            truth["recovered"] = any(abs(e["t0"] - truth["t0"]) < truth["dur"] / 2 for e in ev2)
            truth["sector"] = int(sector)
            rec["inj"].append(truth)
    return rec


def main(limit=None, worker=0, nworkers=1):
    s = build_sample()
    tic = tic_lookup(s)
    s = s.merge(tic.drop_duplicates("GAIA"), left_on="source_id", right_on="GAIA", how="inner").rename(columns={"ID": "tic"})
    done = set()
    if os.path.exists(LEDGER):
        for line in open(LEDGER):
            done.add(json.loads(line)["source_id"])
    todo = s[~s.source_id.isin(done)]
    # interleave groups so a partial run is balanced
    todo = todo.assign(k=todo.groupby("group").cumcount()).sort_values(["k", "group"])
    if limit:
        todo = todo[todo.k < limit // 2]
    SECTORS.update(sectors_for(todo))
    print(f"sample {len(s)}, done {len(done)}, todo {len(todo)}", flush=True)
    todo = todo.iloc[worker::nworkers]
    for n, (_, row) in enumerate(todo.iterrows()):
        t0 = time.time()
        rec = process_star(row)
        with open(LEDGER, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(n, row.group, row.tic, rec["n_lc"], len(rec["events"]), f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None,
         int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(sys.argv[3]) if len(sys.argv) > 3 else 1)

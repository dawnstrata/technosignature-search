"""SIMBAD look-up of candidates by Gaia DR3 identifier, falling back to a 5-arcsec cone (CDS, then CfA mirror).
Usage: python src/simbad_check.py results/<file>.csv [source_id column] -> writes <file>_simbad.csv"""
import sys, time, io
import pandas as pd, requests
URLS = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
def tap(q):
    for u in URLS:
        for t in range(2):
            try:
                r = requests.post(u, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=60)
                if r.status_code == 200:
                    return pd.read_csv(io.StringIO(r.text))
            except Exception:
                pass
            time.sleep(2)
    return None
def lookup(sid, ra, dec):
    q = (f"SELECT b.main_id, b.otype, b.sp_type, b.ra, b.dec FROM ident i JOIN basic b ON i.oidref=b.oid "
         f"WHERE i.id = 'Gaia DR3 {sid}'")
    t = tap(q)
    if t is not None and len(t):
        r = t.iloc[0]; how = "gaia_id"
    else:
        q = (f"SELECT TOP 3 main_id, otype, sp_type, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep "
             f"FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{5/3600}))=1 ORDER BY sep")
        t = tap(q)
        if t is None or not len(t):
            return dict(simbad_id=None, otype=None, sp_type=None, how="none")
        r = t.iloc[0]; how = "cone5"
    # bibliography count
    nref = None  # bibliography count dropped: too slow on the CfA mirror
    return dict(simbad_id=r.main_id, otype=r.otype, sp_type=r.get("sp_type"), how=how, n_refs=nref)
if __name__ == "__main__":
    fn = sys.argv[1]; col = sys.argv[2] if len(sys.argv) > 2 else "source_id"
    df = pd.read_csv(fn).drop_duplicates(col)
    rows = []
    for _, r in df.iterrows():
        rows.append(dict(lookup(r[col], r.ra, r.dec), **{col: r[col]})); print(rows[-1], flush=True)
    out = df.merge(pd.DataFrame(rows), on=col)
    out.to_csv(fn.replace(".csv", "_simbad.csv"), index=False)
    print(out[[col, "simbad_id", "otype", "sp_type", "how", "n_refs"]].to_string())

"""Small network helpers: ESA Gaia TAP (sync) and VizieR/IRSA TAP with retry and backoff."""
import io, time
import requests
import pandas as pd

GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"
VIZ = ["https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync", "http://vizier.cfa.harvard.edu/TAPVizieR/tap/sync"]
HDR = {"User-Agent": "technosignature-search/0.1 (open science; github dawnstrata)"}


def tap(url, query, timeout=300, tries=5, fmt="csv"):
    last = None
    for k in range(tries):
        try:
            r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": query},
                              timeout=timeout, headers=HDR)
            if r.status_code == 200 and not r.text.lstrip().startswith("<?xml"):
                return pd.read_csv(io.StringIO(r.text))
            last = f"HTTP {r.status_code}: {r.text[:300]}"
        except Exception as e:  # noqa
            last = repr(e)
        time.sleep(5 * 2 ** k)
    raise RuntimeError(last)


def vizier(query, **kw):
    err = None
    for u in VIZ:
        try:
            return tap(u, query, tries=3, **kw)
        except Exception as e:  # noqa
            err = e
    raise RuntimeError(err)

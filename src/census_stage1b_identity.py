"""Census stage 1b: is each close pair two bodies, or one body designated twice?

For every stage-1 pair with D_SH < 0.01: fetch both objects' MPC astrometry (MPC get-obs API, cached in
data/obs/census/), relabel the second object's lines with the first object's designation, and fit the merged set as one
object with Find_Orb (gravity only, DE440).  Verdict:
  identity      nearly all merged observations used (>= max(N-2, 0.95 N)) and mean residual < 1.0" -> the two designations are very
                probably the same object (an unlinked identification; to be checked against the MPC before reporting)
  two_bodies    the merged fit rejects one object's observations or leaves residuals > 1.0"
Each object is also fitted alone, as the reference residual.
Output: results/census/stage1b_identity.csv
"""
import json, os, re, shutil, subprocess, tempfile, time
import pandas as pd, requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FO = os.environ.get("FIND_ORB", os.path.join(ROOT, "tools", "find_orb", "fo"))   # Find_Orb command-line binary
OD = os.path.join(ROOT, "data", "obs", "census"); os.makedirs(OD, exist_ok=True)
WD = os.environ.get("FO_WORKDIR", os.path.join(tempfile.gettempdir(), "census_fo"))


def desig(full):
    m = re.search(r"\(([^)]+)\)", full)
    return m.group(1) if m else full.split()[0]


def obs80(d):
    fn = os.path.join(OD, d.replace(" ", "_") + ".obs80")
    if not os.path.exists(fn):
        for t in range(5):
            try:
                r = requests.get("https://data.minorplanetcenter.net/api/get-obs", json={"desigs": [d], "output_format": ["OBS80"]}, timeout=120)
                if r.status_code == 200:
                    open(fn, "w").write(r.json()[0]["OBS80"]); break
            except Exception:
                pass
            time.sleep(5 * (t + 1))
    return [l for l in open(fn).read().splitlines() if len(l) >= 80] if os.path.exists(fn) else []


def fit(lines, tag):
    w = os.path.join(WD, tag); shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
    f = os.path.join(w, "in.obs"); open(f, "w").write("\n".join(lines) + "\n")
    for x in ("hints.txt", "orbits.sof"):
        p = os.path.expanduser(f"~/.find_orb/{x}")
        if os.path.exists(p):
            os.remove(p)
    subprocess.run([FO, f, "-O", w, "-q", "-i"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    try:
        t = open(os.path.join(w, "elements.txt")).read()
    except FileNotFoundError:
        return None
    m = re.search(r"(\d+) of (\d+) observations (.+?); mean residual (\d*)\"(\.\d+)", t)
    if m:
        return dict(n_used=int(m.group(1)), n_obs=int(m.group(2)), rms=float(m.group(4) + m.group(5)))
    m = re.search(r"From (\d+) observations (.+?); mean residual (\d*)\"(\.\d+)", t)
    return dict(n_used=int(m.group(1)), n_obs=int(m.group(1)), rms=float(m.group(3) + m.group(4))) if m else None


if __name__ == "__main__":
    P = pd.read_csv(os.path.join(ROOT, "results/census/stage1_pairs.csv"))
    P = P[P.D_SH < 0.01]
    rows = []
    for _, r in P.iterrows():
        d1, d2 = desig(r.obj1), desig(r.obj2)
        L1, L2 = obs80(d1), obs80(d2)
        if not L1 or not L2:
            rows.append(dict(obj1=r.obj1, obj2=r.obj2, D_SH=r.D_SH, verdict="no_obs")); continue
        key = "     TESTPAI"   # one neutral designation for every line, so Find_Orb treats each set as one object
        A, B = [key + l[12:] for l in L1], [key + l[12:] for l in L2]
        f1, f2, fm = fit(A, "a"), fit(B, "b"), fit(A + B, "m")
        v = "fit_failed"
        if fm:
            v = "identity" if (fm["n_used"] >= max(fm["n_obs"] - 2, 0.95 * fm["n_obs"]) and fm["rms"] < 1.0) else "two_bodies"
        rows.append(dict(obj1=r.obj1, obj2=r.obj2, D_SH=r.D_SH, dlambda_deg=r.dlambda_deg, H1=r.H1, H2=r.H2,
                         n1=len(L1), n2=len(L2), rms1=f1 and f1["rms"], rms2=f2 and f2["rms"],
                         merged_used=fm and fm["n_used"], merged_n=fm and fm["n_obs"], merged_rms=fm and fm["rms"], verdict=v))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(ROOT, "results/census/stage1b_identity.csv"), index=False)

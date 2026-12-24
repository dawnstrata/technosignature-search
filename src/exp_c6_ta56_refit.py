"""C6: does 2016 TA56's transverse non-gravitational term A2 survive without the 2007 precovery night?

Open question on Skydex (asteroid-area-to-mass-census-2026: "Refit 2016 TA56 without the 2007 night. Does A2 survive?").
Independent orbit fits with Find_Orb (Bill Gray; JPL DE440 planets + Moon, no asteroid perturbers) of the MPC
astrometry (data/obs/2016_TA56.obs80, fetched from the MPC get-obs API; designations normalised so Find_Orb treats
all lines as one object).  For each data set we fit (i) gravity only and (ii) gravity + A1 + A2 (r^-2 radial and
transverse terms; Find_Orb would not fit A2 alone, and A1 comes out consistent with zero).
Data sets: all observations; without 2007; without 2007 and with Find_Orb's automatic outlier rejection as is.
Comparison: A2 / sigma(A2); mean residual; and dchi2 ~ N_used * (rms_grav^2 - rms_ng^2) / sigma0^2 with sigma0 = the
non-grav fit's rms (a crude likelihood-ratio proxy; Find_Orb's weights are not exported here).
Run: .venv/bin/python src/exp_c6_ta56_refit.py
"""
import json, os, re, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FO = os.path.join(ROOT, "tools", "find_orb", "fo")
OBS = os.path.join(ROOT, "data", "obs", "2016_TA56_norm.obs80")
FOD = os.path.expanduser("~/.find_orb")
KEY = "~16Zj       "


def run(tag, rng=None, nongrav=False):
    od = os.path.join(ROOT, "results", "fo", tag); shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
    for f in ("hints.txt", "orbits.sof"):
        if os.path.exists(os.path.join(FOD, f)):
            os.remove(os.path.join(FOD, f))
    base = [FO, OBS, "-O", od, "-q"] + (["-R", rng] if rng else [])
    subprocess.run(base + ["-i", "-X"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800)
    if nongrav:   # refit from the stored gravity-only solution with A1, A2 switched on
        open(os.path.join(FOD, "hints.txt"), "w").write(f"{KEY} A2=0\n")
        subprocess.run(base, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800)
    t = open(os.path.join(od, "elements.txt")).read()
    m = re.search(r"(\d+) of (\d+) observations (.+?); mean residual (\d*)\"(\.\d+)", t)
    r = dict(tag=tag, range=rng or "all", nongrav=nongrav, n_used=int(m.group(1)), n_obs=int(m.group(2)), span=m.group(3),
             rms=float(m.group(4) + m.group(5)))
    a = re.search(r"A1: \(([-\d.]+) \+/- ([\d.]+)\)e([-\d]+)\s+A2: \(([-\d.]+) \+/- ([\d.]+)\)e([-\d]+)", t)
    if a:
        s1, s2 = 10 ** int(a.group(3)), 10 ** int(a.group(6))
        r.update(A1=float(a.group(1)) * s1, A1_sig=float(a.group(2)) * s1, A2=float(a.group(4)) * s2, A2_sig=float(a.group(5)) * s2)
        r["A2_snr"] = r["A2"] / r["A2_sig"]
    return r


if __name__ == "__main__":
    sets = [("all", None), ("no2007", "2008jan1,2030jan1"), ("no2007_no2026", "2008jan1,2025dec31"),
            ("only2016_2017_onward", "2016jan1,2030jan1")]
    out = []
    for name, rng in sets:
        g = run(f"ta56_{name}_grav", rng, False); n = run(f"ta56_{name}_ng", rng, True)
        n["dchi2_proxy"] = n["n_used"] * (g["rms"] ** 2 - n["rms"] ** 2) / n["rms"] ** 2
        out += [g, n]
        print(json.dumps(g)); print(json.dumps(n), flush=True)
    jpl = dict(A2=-3.19e-12, A2_sig=0.36e-12, note="JPL SBDB solution used in C1")
    json.dump(dict(object="2016 TA56 (883607)", jpl=jpl, fits=out), open(os.path.join(ROOT, "results", "exp_c6_ta56_refit.json"), "w"), indent=1)
    for f in ("hints.txt", "orbits.sof"):
        if os.path.exists(os.path.join(FOD, f)):
            os.remove(os.path.join(FOD, f))

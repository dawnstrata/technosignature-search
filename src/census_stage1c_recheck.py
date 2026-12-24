"""Census stage 1c: closer look at the stage-1b identity verdicts for the closest pairs.

For each pair, fit the merged astrometry as one object (Find_Orb, gravity only) twice: once from the default initial
orbit, and once starting from object 1's own fitted orbit and then adding object 2's data.  Report, per object, how many
of its observations the merged fit keeps and their rms.  Identity = both objects' data kept (>= 90%) with rms < 1".
Output: results/census/stage1c_recheck.csv
"""
import json, math, os, re, shutil, subprocess, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from census_stage1b_identity import FO, WD, desig, obs80

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = [("(2026 SW11)", "(2026 SA12)"), ("(2018 NC15)", "(2026 LD1)"), ("(2022 MY3)", "(2022 OP8)"), ("(2017 RB15)", "(2026 RG39)"),
         ("(2026 VO)", "(2026 VR1)"), ("(2007 VE138)", "(2026 VV15)"), ("(2010 VL65)", "(2021 UA12)"), ("(2015 FO33)", "(2015 YZ)")]


def jd(l):
    y, mo, d = int(l[15:19]), int(l[20:22]), float(l[23:32])
    a = (14 - mo) // 12; yy = y + 4800 - a; mm = mo + 12 * a - 3
    return int(d) + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045 - 0.5 + d % 1


def run(lines, w, seed_sof=None):
    shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
    f = os.path.join(w, "in.obs"); open(f, "w").write("\n".join(lines) + "\n")
    for x in ("hints.txt", "orbits.sof"):
        p = os.path.expanduser(f"~/.find_orb/{x}")
        if os.path.exists(p):
            os.remove(p)
    args = [FO, f, "-O", w, "-q"]
    if seed_sof:
        shutil.copy(seed_sof, os.path.expanduser("~/.find_orb/orbits.sof")); args += ["-X"]
    else:
        args += ["-i", "-X"]
    subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    try:
        return list(json.load(open(os.path.join(w, "total.json")))["objects"].values())[0]["observations"]["residuals"]
    except Exception:
        return None


def per_obj(res, J2):
    out = {}
    for k, sel in (("1", lambda r: not any(abs(r["JD"] - j) < 2e-5 for j in J2)), ("2", lambda r: any(abs(r["JD"] - j) < 2e-5 for j in J2))):
        rr = [r for r in res if sel(r)]; inc = [r for r in rr if r["incl"]]
        out["n" + k] = len(rr); out["kept" + k] = len(inc)
        out["rms" + k] = round(math.sqrt(sum(r["dRA"] ** 2 + r["dDec"] ** 2 for r in inc) / max(len(inc), 1)), 2) if inc else None
        out["rms_all" + k] = round(math.sqrt(sum(r["dRA"] ** 2 + r["dDec"] ** 2 for r in rr) / max(len(rr), 1)), 2) if rr else None
    return out


if __name__ == "__main__":
    rows = []
    for o1, o2 in PAIRS:
        key = "     TESTPAI"
        A = [key + l[12:] for l in obs80(desig(o1))]; B = [key + l[12:] for l in obs80(desig(o2))]
        J2 = [jd(l) for l in B]
        for mode in ("default", "seed1"):
            w = os.path.join(WD, "rc_" + mode)
            if mode == "seed1":
                run(A, os.path.join(WD, "rc_seed")); sof = os.path.expanduser("~/.find_orb/orbits.sof")
                shutil.copy(sof, os.path.join(WD, "seed.sof")) if os.path.exists(sof) else None
                res = run(A + B, w, os.path.join(WD, "seed.sof"))
            else:
                res = run(A + B, w)
            r = dict(obj1=o1, obj2=o2, mode=mode)
            if res:
                r.update(per_obj(res, J2))
                r["identity"] = bool(r["kept1"] >= 0.9 * r["n1"] and r["kept2"] >= 0.9 * r["n2"] and max(r["rms1"] or 9, r["rms2"] or 9) < 1.0)
            rows.append(r); print(r, flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(ROOT, "results/census/stage1c_recheck.csv"), index=False)

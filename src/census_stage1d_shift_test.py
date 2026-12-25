"""Census stage 1d: sensitivity check for the proposed designation identifications.

Shift every RA of the second designation by +/-10 arcsec (true sky offset, scaled by 1/cos dec) and refit the merged set
as one object (Find_Orb, gravity only).  A real identification should fit clearly worse when shifted; if the shifted
fits are as good as the unshifted one, the merged fit has too little leverage to tell.
Output: results/census/stage1d_shift_test.csv
"""
import math, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from census_stage1b_identity import WD, obs80
from census_stage1c_recheck import jd, per_obj, run

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = [("2026 SW11", "2026 SA12"), ("2026 VO", "2026 VR1"), ("2017 RB15", "2026 RG39"), ("2007 VE138", "2026 VV15")]


def shift_ra(l, arcsec):
    h, m, s = int(l[32:34]), int(l[35:37]), float(l[38:44])
    dec = abs(float(l[44:47])) + float(l[48:50]) / 60 + float(l[51:56]) / 3600
    ra = ((h + m / 60 + s / 3600) * 15 + arcsec / 3600 / math.cos(math.radians(dec))) % 360
    t = ra / 15; h = int(t); m = int((t - h) * 60); s = ((t - h) * 60 - m) * 60
    if round(s, 2) >= 60:
        s -= 60; m += 1
    if m >= 60:
        m -= 60; h = (h + 1) % 24
    ndp = len(l[38:44].strip().split(".")[1]) if "." in l[38:44] else 0
    ss = f"{s:0{3 + ndp if ndp else 2}.{ndp}f}".ljust(6)
    return l[:32] + f"{h:02d} {m:02d} {ss}" + l[44:]


if __name__ == "__main__":
    rows, key = [], "     TESTPAI"
    for a, b in PAIRS:
        A = [key + l[12:] for l in obs80(a) if len(l) >= 80]
        B0 = [key + l[12:] for l in obs80(b) if len(l) >= 80]
        for sh in (0, -10, 10):
            B = [shift_ra(l, sh) if l[14] not in "sv" else l for l in B0]
            res = run(A + B, os.path.join(WD, "shift"))
            r = dict(obj1=a, obj2=b, shift_arcsec=sh)
            if res:
                r.update(per_obj(res, [jd(l) for l in B]))
                inc = [x for x in res if x["incl"]]
                r["rms_merged"] = round(math.sqrt(sum(x["dRA"] ** 2 + x["dDec"] ** 2 for x in inc) / len(inc)), 2)
            rows.append(r); print(r, flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(ROOT, "results/census/stage1d_shift_test.csv"), index=False)

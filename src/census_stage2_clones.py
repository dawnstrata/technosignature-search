"""Census stage 2: clone close-approach test (C5b machinery: 200 SBDB-covariance clones per body, random Yarkovsky
drift, 20 kyr back) for the census pairs with D_SH < 0.01 that are neither published pairs nor possible one-object
identifications (stage 1b/1c), plus the positive control 2012 QG8 - 2024 GE1 and two chance comparisons.
Output: results/census/stage2_pair_convergence_yarko.json
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import exp_c5b_pair_convergence_yarko as C

# 2003 EW59 - 2023 RP, 2024 AA6 - 2024 BE4 and 2024 SO3 - 2026 FO1 are left out: SBDB gives no covariance for at least one
# member (condition code 8-9 orbits), so they cannot be cloned; they need more astrometry first.
C.PAIRS = [("2003 XE", "2023 YD2", "census candidate"), ("2013 QD11", "2022 QD3", "census candidate"),
           ("1999 AR7", "2026 XE9", "census candidate"),
           ("2012 QG8", "2024 GE1", "positive control (Liu+2026)"),
           ("2010 RB130", "2014 SS1", "chance comparison"), ("2007 RS12", "2019 LG5", "chance comparison")]
C.OUTTAG = "results/census/stage2"
if __name__ == "__main__":
    C.main(int(sys.argv[1]) if len(sys.argv) > 1 else 20000, int(sys.argv[2]) if len(sys.argv) > 2 else 200)

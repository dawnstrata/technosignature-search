"""Census stage 2b: chance controls for the clone close-approach test when one member has a short (8-22 d) arc.

A wide clone cloud may pass within 1e5 km of a partner more often purely by chance.  These six pairs (randomly drawn
from stage-1 pairs at D_SH 0.011-0.025 whose members have a 8-25 d arc and a > 2000 d arc, both with SBDB covariance)
calibrate the statistic for the census candidates 2003 XE - 2023 YD2 and 1999 AR7 - 2026 XE9.
Output: results/census/stage2b_pair_convergence_yarko.json
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import exp_c5b_pair_convergence_yarko as C

C.PAIRS = [("2012 NP", "2019 PC2", "short-arc chance"), ("2013 XA22", "2023 WE2", "short-arc chance"),
           ("1999 UR", "2020 TR5", "short-arc chance"), ("2012 DQ8", "2019 DV", "short-arc chance"),
           ("2002 AV31", "2025 YU7", "short-arc chance"), ("2021 PR16", "2023 TP16", "short-arc chance")]
C.OUTTAG = "results/census/stage2b"
if __name__ == "__main__":
    C.main(int(sys.argv[1]) if len(sys.argv) > 1 else 20000, int(sys.argv[2]) if len(sys.argv) > 2 else 200)

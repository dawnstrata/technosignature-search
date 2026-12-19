"""B3 follow-up: how often does the most regular (min CV of log-ratios) >=4-planet system reach Kepler-1987's CV by chance?
Null N2 (ratios resampled from the empirical adjacent-ratio distribution, 3% jitter) and N2' with jitter 0 (pure resample)."""
import numpy as np, runpy, json
ns = runpy.run_path("src/exp_b_orbits.py", run_name="lib") if False else None
import pandas as pd
rng=np.random.default_rng(7)
df=pd.read_csv("data/pscomppars.csv"); df=df[df.pl_orbper>0]
sys_=[np.sort(g.pl_orbper.values) for h,g in df.groupby("hostname") if len(g)>=2]
lr=np.concatenate([np.diff(np.log(P)) for P in sys_]); lr=lr[lr<np.log(10.5)]
mult=[len(P) for P in sys_ if len(P)>=4]
def cv(x): return np.std(x)/np.mean(x)
real=sorted(cv(np.diff(np.log(P))) for P in sys_ if len(P)>=4)
out={}
for jit in (0.0,0.03):
    mins=[]
    for _ in range(5000):
        mins.append(min(cv(rng.choice(lr,m-1)+rng.normal(0,jit,m-1)) for m in mult))
    mins=np.array(mins); out[f"jit{jit}"]={"p_min_le_real_min":float((mins<=real[0]).mean()),"median_min":float(np.median(mins))}
out["real_min"]=real[0]; out["real_second"]=real[1]
print(json.dumps(out)); json.dump(out,open("results/exp_b_mincv.json","w"),indent=1)

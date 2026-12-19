"""Experiment D analysis: classify events from results/exp_d/ledger.jsonl and compare ETZ vs control.
Classes (in order): edge -> systematic (>=3 other stars with an event within 0.5 d in the same sector) ->
periodic (>=2 events in the same star with depth within 30% and duration within 50%) -> shallow (snr < 7) -> aperiodic.
Outputs results/exp_d_summary.json and results/exp_d_events.csv.
"""
import json
import numpy as np, pandas as pd

recs = [json.loads(l) for l in open("results/exp_d/ledger.jsonl")]
stars = pd.DataFrame([{k: r[k] for k in ("source_id", "tic", "group", "n_lc")} for r in recs])
ev = pd.DataFrame([dict(e, source_id=r["source_id"], tic=r["tic"], group=r["group"]) for r in recs for e in r["events"]])
inj = pd.DataFrame([dict(i, group=r["group"]) for r in recs for i in r["inj"]])
out = {"n_stars": stars.groupby("group").size().to_dict(),
       "n_stars_with_lc": stars[stars.n_lc > 0].groupby("group").size().to_dict(),
       "n_lc": stars.groupby("group").n_lc.sum().to_dict()}
if len(ev):
    ev["cls"] = "candidate"
    ev.loc[ev.edge, "cls"] = "edge"
    # systematic: shared times across stars in same sector
    for i, r in ev.iterrows():
        if ev.at[i, "cls"] != "candidate":
            continue
        same = ev[(ev.sector == r.sector) & (ev.source_id != r.source_id) & (np.abs(ev.t0 - r.t0) < 0.5)]
        if same.source_id.nunique() >= 3:
            ev.at[i, "cls"] = "systematic"
    for sid, g in ev[ev.cls == "candidate"].groupby("source_id"):
        if len(g) < 2:
            continue
        for i, r in g.iterrows():
            sim = g[(g.index != i) & (np.abs(g.depth / r.depth - 1) < 0.3) & (np.abs(g.dur / r.dur - 1) < 0.5)]
            if len(sim):
                ev.loc[i, "cls"] = "periodic"
    ev.loc[(ev.cls == "candidate") & (ev.snr < 7), "cls"] = "shallow"
    ev.loc[ev.cls == "candidate", "cls"] = "aperiodic"
    tab = ev.groupby(["group", "cls"]).size().unstack(fill_value=0)
    out["event_classes"] = tab.to_dict(orient="index")
    nlc = out["n_lc"]
    out["aperiodic_per_lc"] = {g: float(tab.loc[g, "aperiodic"] / nlc[g]) if "aperiodic" in tab.columns and g in tab.index
                               else 0.0 for g in nlc}
    out["stars_with_aperiodic"] = ev[ev.cls == "aperiodic"].groupby("group").source_id.nunique().to_dict()
    ev.sort_values(["cls", "snr"], ascending=[True, False]).to_csv("results/exp_d_events.csv", index=False)
if len(inj):
    inj["snr_bin"] = pd.cut(inj.snr_true, [0, 3, 5, 7, 10, 20, 50, 1e9])
    out["injection_recovery_by_snr"] = {str(k): [int(v.recovered.sum()), int(len(v))]
                                        for k, v in inj.groupby("snr_bin", observed=True)}
    inj["dep_bin"] = pd.cut(inj.depth, [0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.3])
    out["injection_recovery_by_depth"] = {str(k): [int(v.recovered.sum()), int(len(v))]
                                          for k, v in inj.groupby("dep_bin", observed=True)}
json.dump(out, open("results/exp_d_summary.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
if len(ev):
    pd.set_option("display.width", 250)
    print(ev[ev.cls == "aperiodic"].sort_values("snr", ascending=False).head(30).to_string())

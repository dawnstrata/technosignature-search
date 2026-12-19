"""Build Skydex finding drafts (https://skydex.org/submit.txt) from this repository's results.

Writes skydex/findings/<id>.md and skydex/findings/code/<id>/* for two entries:
  neo-pair-candidate-2011gc-2021gc6         a young near-Earth asteroid pair candidate (C3 + C5)
  technosignature-search-controlled-nulls   the project's controlled null results and follow-up list (A-F)
Numbers come from results/*.json|csv; orbital elements and covariances from the JPL SBDB API (cached in
results/skydex_sbdb_cache.json).  Text and literature credits are typed by hand.
Run: .venv/bin/python src/skydex_entries.py   (then copy skydex/findings/* into a clone of macrogrants/skydex)
"""
import json, os, shutil
import numpy as np, pandas as pd, requests, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "skydex", "findings")
DISC = "Craig R. Walton (@dawnstrata) with Claude Code (Anthropic)"
DATE = "2026-12-19"
REPO = "https://github.com/dawnstrata/technosignature-search"
R = lambda p: os.path.join(ROOT, p)


def sbdb(des, cache={}):
    fn = R("results/skydex_sbdb_cache.json")
    if not cache and os.path.exists(fn):
        cache.update(json.load(open(fn)))
    if des not in cache:
        d = requests.get("https://ssd-api.jpl.nasa.gov/sbdb.api", params={"sstr": des, "cov": "mat", "phys-par": "1",
                                                                         "full-prec": "1"}, timeout=120).json()
        cache[des] = d
        json.dump(cache, open(fn, "w"))
    return cache[des]


def elements(des):
    o = sbdb(des)["orbit"]
    e = {x["name"]: float(x["value"]) for x in o["elements"]}
    c = o["covariance"]; lab = c["labels"]; C = np.array(c["data"], float)
    ce = {x["name"]: float(x["value"]) for x in c["elements"]}
    J = np.zeros(len(lab)); J[lab.index("q")] = 1 / (1 - ce["e"]); J[lab.index("e")] = ce["q"] / (1 - ce["e"]) ** 2
    H = [float(p["value"]) for p in sbdb(des).get("phys_par", []) if p["name"] == "H"]
    return dict(des=des, epoch_jd=float(o["epoch"]), a=e["a"], e=e["e"], i=e["i"], node=e["om"], peri=e["w"], M=e["ma"],
                n=e["n"], sig_a=float(np.sqrt(J @ C @ J)), arc_d=int(o["data_arc"]), n_obs=int(o["n_obs_used"]),
                first_obs=o["first_obs"], last_obs=o["last_obs"], cc=o["condition_code"], H=H[0] if H else None,
                moid_au=float(o["moid"]))


def write(fid, front, body, files):
    os.makedirs(os.path.join(OUT, "code", fid), exist_ok=True)
    for src, dst in files:
        shutil.copy(R(src), os.path.join(OUT, "code", fid, dst))
    with open(os.path.join(OUT, f"{fid}.md"), "w") as f:
        f.write("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=120) + "---\n\n" + body.strip() + "\n")
    print("wrote", fid)


def pair_entry():
    fid = "neo-pair-candidate-2011gc-2021gc6"
    c5 = {p["pair"]: p for p in json.load(open(R("results/exp_c5_pair_convergence.json")))["pairs"]}
    c3 = pd.read_csv(R("results/exp_c3_neo_pairs.csv"))
    c23 = json.load(open(R("results/exp_c23_summary.json")))
    A, B = elements("2011 GC"), elements("2021 GC6")
    P = c5["2011 GC - 2021 GC6"]; Q = c5["2020 VU4 - 2025 TR11"]; POS = c5["2012 QG8 - 2024 GE1"]
    SH = c5["2005 TF - 2024 WS19"]; CH = [c5["2010 RB130 - 2014 SS1"], c5["2007 RS12 - 2019 LG5"]]
    dsh = float(c3[(c3.obj1 == "(2011 GC)") & (c3.obj2 == "(2021 GC6)")].D_SH.iloc[0])
    dM = (B["M"] - A["M"] + 180) % 360 - 180
    sigM = max(np.degrees(1.5 * x["sig_a"] / x["a"] * 2 * np.pi * 15 * x["n"] / 360 * 365.25) for x in (A, B))
    ep = [float(f"{x:.2g}") for x in P["encounter_epochs_yr_5_50_95"]]
    size = lambda H, p: 1329 / np.sqrt(p) * 10 ** (-H / 5) * 1000
    sz = lambda H: f"{size(H, 0.25):.0f}-{size(H, 0.05):.0f} m"
    # a mean-anomaly offset this large is many sigma for either single-opposition orbit -> two bodies, not one
    rows = pd.DataFrame([dict(pair=k, role=v["role"], frac_clone_pairs_closer_1e5km=v["frac_encounter_lt_1e5km"],
                              median_min_sep_km=v["median_min_sep_km"], encounter_epoch_median_yr=(v["encounter_epochs_yr_5_50_95"] or [None] * 3)[1],
                              frac_secular_angles_converge=v["frac_converge"], arcs_d="/".join(map(str, v["arcs_d"])))
                         for k, v in c5.items()])
    rows.to_csv(R("results/exp_c5_table.csv"), index=False)
    front = dict(
        id=fid, name="2011 GC", batch_count=None,
        short_description="Two small near-Earth asteroids on twin orbits that may have split from one body about 1,000 years ago",
        claim=(f"Near-Earth asteroids 2011 GC and 2021 GC6 have Southworth-Hawkins D_SH = {dsh:.4f}; in a 20-kyr clone "
               f"integration {P['frac_encounter_lt_1e5km']:.0%} of clone pairs pass within 1e5 km of each other "
               f"(median epoch {-ep[1]:.0f} yr ago), like the published young pair 2012 QG8-2024 GE1 "
               f"({POS['frac_encounter_lt_1e5km']:.0%}) and unlike chance pairs ({CH[0]['frac_encounter_lt_1e5km']:.0%}, "
               f"{CH[1]['frac_encounter_lt_1e5km']:.0%}). A young-pair candidate; both orbits are single-opposition."),
        claim_type="new discovery", kind="asteroid pair",
        uat=["Near-Earth objects", "Asteroids", "Orbital evolution", "Asteroid dynamics"],
        moving=True, discoverer=DISC, discovered_date=DATE, viewer="solar-orbit",
        images=dict(cutout=None, cutout_label=None, fov_arcsec=None, survey="auto", blink_surveys=[], scale_label=None),
        identifiers=["2011 GC", "2021 GC6"],
        summary_rows=[
            dict(label="pair", value=f"2011 GC (H {A['H']}) + 2021 GC6 (H {B['H']})",
                 dim=f"a {A['a']:.3f}/{B['a']:.3f} au, e {A['e']:.3f}/{B['e']:.3f}, i {A['i']:.2f}/{B['i']:.2f} deg"),
            dict(label="orbit similarity", value=f"D_SH = {dsh:.4f}",
                 dim=f"{c23['real_pairs'][1]} pairs at D < 0.01 among {c23['n_neo']:,} NEAs vs {c23['control_node_only_mean'][1]} expected (node-randomised control)"),
            dict(label="close approach", value=f"{P['frac_encounter_lt_1e5km']:.0%} of 51 clone pairs within 1e5 km",
                 dim=f"median {-ep[1]:.0f} yr ago (5-95%: {-ep[2]:.0f}-{-ep[0]:.0f} yr); positive control {POS['frac_encounter_lt_1e5km']:.0%}, chance pairs {CH[0]['frac_encounter_lt_1e5km']:.0%}/{CH[1]['frac_encounter_lt_1e5km']:.0%}"),
            dict(label="orbits", value=f"single-opposition: arcs {A['arc_d']} d (2011) and {B['arc_d']} d (2021)",
                 dim=f"JPL condition code {A['cc']}/{B['cc']}; {abs(dM):.0f} deg apart in mean anomaly, >{abs(dM) / sigM:.0f} sigma, so two bodies"),
        ],
        viewer_data=dict(orbits=[dict(a=round(x["a"], 6), e=round(x["e"], 6), i=round(x["i"], 4), node=round(x["node"], 4),
                                      peri=round(x["peri"], 4), label=x["des"]) for x in (A, B)]),
        reproduce=dict(
            command="python3 findings/code/neo-pair-candidate-2011gc-2021gc6/exp_c5_pair_convergence.py 20000 50",
            files=[dict(path=f"findings/code/{fid}/exp_c5_pair_convergence.py", label="Clone integration: Horizons states, SBDB covariances, close-approach and secular-angle tests"),
                   dict(path=f"findings/code/{fid}/exp_c5_pair_convergence.json", label="Results for the candidate pairs, the positive control and the chance pairs"),
                   dict(path=f"findings/code/{fid}/exp_c5_table.csv", label="Summary table (one row per pair)"),
                   dict(path=f"findings/code/{fid}/exp_c3_neo_pairs.csv", label="All NEA pairs with D_SH < 0.05 from the C3 search")],
            repo=REPO,
            data_inputs="JPL SBDB query API (all NEOs, elements + covariances); JPL Horizons barycentric vectors at JD 2461000.5"),
        credit=dict(observed_by="Minor Planet Center observers (2011 GC: 2011 Apr-Jun; 2021 GC6: 2021 Apr-Jun)",
                    measured_by="JPL Solar System Dynamics (orbits); Craig R. Walton with Claude Code (pair search and integration)",
                    found_by="Craig R. Walton with Claude Code"),
        data=dict(survey="JPL Small-Body Database", release=f"SBDB orbits as of {DATE}", usage_rules="Public archive data"),
        known_check=dict(date=DATE, sources=[
            "Liu et al. 2026, ApJ 1007, 50 (NEA pair candidates; pairs and abstract checked)",
            "Shober 2026, ApJ 1000, 254 (Table 1, NEA pairs D_H < 0.005)",
            "Fatka et al. 2025 / arXiv 2601.03990 (2021 PH27-2025 GN1, table of known NEA pairs)",
            "Moskovitz et al. 2019 (NEA pairs)",
            "web search by both designations",
            "skydex.org/llms.txt (every finding)"],
            result=("Neither designation found as a pair. Our search recovered the published pairs 2012 QG8-2024 GE1, "
                    "2019 PR2-2019 QR6, 2017 SN16-2018 RY7 and 2005 TF-2024 WS19 blind.")),
        reported_to="not yet")
    body = f"""
## Plain-language summary
Some asteroids come in pairs: two bodies on almost the same orbit around the Sun that were once one object, split apart by
sunlight spinning it up. We found that two small near-Earth asteroids, 2011 GC and 2021 GC6, follow near-identical orbits
and, run backwards in a computer, drift close to each other roughly a thousand years ago.

## Introduction
Only about ten near-Earth asteroid pairs are known, and young ones (under ~10 kyr) are rare probes of how small asteroids
break up. This pair came out of a search of all near-Earth asteroids for orbit clustering, run with a randomised control.

## Methods
We computed D_SH for all {c23['n_neo']:,} near-Earth asteroids with arcs of at least 30 days; at D < 0.005 there are
{c23['real_pairs'][0]} real pairs against {c23['control_node_only_mean'][0]} expected from a node-randomised control, and the three tightest are published pairs, recovered blind. We then took
Horizons states at a common epoch for each body, drew 50 clones from its SBDB covariance, and integrated all of them back
20 kyr with the Sun and five planets. The test counts clone pairs that come within 1e5 km of each other. Controls are the
published young pair 2012 QG8-2024 GE1 and two similar-D_SH pairs from our own list.

## Results
| Pair | D_SH | clone pairs within 1e5 km | median epoch |
|---|---|---|---|
| 2011 GC - 2021 GC6 | {dsh:.4f} | {P['frac_encounter_lt_1e5km']:.0%} | {-ep[1]:.0f} yr ago |
| 2012 QG8 - 2024 GE1 (published, control) | 0.0003 | {POS['frac_encounter_lt_1e5km']:.0%} | {float(f"{-POS['encounter_epochs_yr_5_50_95'][1]:.2g}"):,.0f} yr ago |
| 2005 TF - 2024 WS19 (published) | 0.0042 | {SH['frac_encounter_lt_1e5km']:.0%} | {float(f"{-SH['encounter_epochs_yr_5_50_95'][1]:.2g}"):,.0f} yr ago |
| 2020 VU4 - 2025 TR11 | 0.0074 | {Q['frac_encounter_lt_1e5km']:.0%} | (not distinguished from chance) |
| two chance pairs (D_SH 0.011-0.012) | | {CH[0]['frac_encounter_lt_1e5km']:.0%}, {CH[1]['frac_encounter_lt_1e5km']:.0%} | |

2011 GC and 2021 GC6 behave like the known young pair. Their closest approaches cluster
{-ep[2]:.0f}-{-ep[0]:.0f} yr ago (5-95% of encountering clones). With H = {A['H']} and {B['H']}, they are roughly {sz(A['H'])}
and {sz(B['H'])} across for albedos 0.05-0.25 (inferred, not measured).

## Discussion
Both orbits come from a single short apparition, with condition code {A['cc']}. The ages are therefore indicative, and no clone
reaches the slow (<1 m/s, <1e4 km) separation expected at break-up; the positive control does so in only
{POS['frac_encounter_lt_1e4km_v_lt_1ms']:.0%} of clones at this resolution. The integration uses a 1-day step and no
Yarkovsky drift. Secular-angle convergence alone did not separate real from chance pairs (one chance pair converged in
{CH[0]['frac_converge']:.0%} of clones), so that test is not used for the claim. The two are separate bodies, not an
unlinked single object: they sit {abs(dM):.0f} deg apart in mean anomaly, many times either orbit's uncertainty.
Recovery or precovery astrometry, especially for 2021 GC6, plus a rotation period or colour for both, is the decisive next
step; their next favourable apparition should be checked first. The weaker candidate 2020 VU4-2025 TR11 is left out.
"""
    write(fid, front, body, [("src/exp_c5_pair_convergence.py", "exp_c5_pair_convergence.py"),
                             ("results/exp_c5_pair_convergence.json", "exp_c5_pair_convergence.json"),
                             ("results/exp_c5_table.csv", "exp_c5_table.csv"), ("results/exp_c3_neo_pairs.csv", "exp_c3_neo_pairs.csv")])


def null_entry():
    fid = "technosignature-search-controlled-nulls"
    A = json.load(open(R("results/exp_a_summary.json"))); D = json.load(open(R("results/exp_d_summary.json")))
    E = json.load(open(R("results/exp_e_ext_summary.json"))); B = json.load(open(R("results/exp_b_summary.json")))
    chi = pd.read_csv(R("results/exp_a_chi_W3.csv.gz"))["chi"].dropna()
    th = [3, 4, 5, 6, 8, 10]
    pos = [[t, int((chi > t).sum())] for t in th]; neg = [[t, int((chi < -t).sum())] for t in th]
    sim = pd.read_csv(R("results/exp_a_candidates_simbad.csv"))
    w4 = sim[sim.source_id == 5963381431304985344].iloc[0]
    W3, W4 = A["W3"], A["W4"]
    zmax = max(abs(v["z_par"]) for v in E["tests"].values() if isinstance(v, dict) and v.get("z_par") == v.get("z_par"))
    cand = pd.DataFrame([
        dict(object="2011 GC - 2021 GC6", experiment="C3/C5", status="new young-pair candidate (own Skydex entry)", natural_explanation="rotational fission or binary break-up"),
        dict(object="2020 VU4 - 2025 TR11", experiment="C3/C5", status="orbit-similar; integration does not distinguish from chance", natural_explanation="chance alignment"),
        dict(object="2005 TF - 2024 WS19", experiment="C3", status="recovered; published (Shober 2026)", natural_explanation="pair"),
        dict(object="2016 TA56", experiment="C1", status="recovered; on Skydex (asteroid-area-to-mass-census-2026)", natural_explanation="weak outgassing / early astrometry"),
        dict(object="2010 LU108", experiment="C1", status="recovered; on Skydex (2010-lu108-dark-comet-candidate)", natural_explanation="dark comet"),
        dict(object=f"Gaia DR3 5963381431304985344 = {w4.simbad_id}", experiment="A", status=f"W4 excess chi = {w4.chi:.1f}, b = {w4.b:.1f} deg; no disc paper found", natural_explanation="debris disc or Galactic cirrus"),
        dict(object="8 high-latitude W3-excess stars", experiment="A", status="20-36% excess, no radio counterpart", natural_explanation="warm debris, youth, background source"),
        dict(object="Kepler-1987", experiment="B", status="most regular 4-planet spacing (CV 0.005, p ~ 0.014)", natural_explanation="peas-in-a-pod architecture"),
    ])
    cand.to_csv(R("results/skydex_followup_list.csv"), index=False)
    front = dict(
        id=fid, name="Seven controlled technosignature-style searches", batch_count=None,
        short_description="Seven searches for unnatural orbits, dust, dimming and stars; all came back natural",
        claim=("Seven searches with controls and injection tests (exoplanet period ratios, asteroid non-gravitational "
               "accelerations, NEO pairs, Earth co-orbitals, WISE mid-IR excess within 100 pc, under-luminous stars, the "
               "Earth Transit Zone and TESS dips) find nothing beyond natural explanations. Each comes with a bounded "
               "sensitivity, and the follow-up list is natural-science targets only."),
        claim_type="null-result", kind="technosignature search",
        uat=["Technosignatures", "Search for extraterrestrial intelligence", "Infrared excess", "Near-Earth objects"],
        moving=False, discoverer=DISC, discovered_date=DATE, viewer="data-plot",
        identifiers=["2011 GC", "2021 GC6", "2016 TA56", "2010 LU108", "Gaia DR3 5963381431304985344", str(w4.simbad_id), "Kepler-1987"],
        summary_rows=[
            dict(label="A: WISE W3 excess, 100 pc", value=f"{W3['n_chi_gt5']} at chi > 5 vs {W3['n_chi_lt_m5']} at chi < -5",
                 dim=f"{W3['expected_chance_alignment']} expected from chance alignment; +50% excess recovered at {W3['injection_recovery_chi5']['0.5']:.0%}"),
            dict(label="A: W4", value=f"{W4['n_chi_gt5']} at chi > 5", dim="4 are known debris discs (Patel+14); 1 unexplained: HD 154810"),
            dict(label="D: TESS dips, ETZ vs control", value=f"{D['aperiodic_per_lc']['ETZ']:.3f} vs {D['aperiodic_per_lc']['CTL']:.3f} aperiodic events per light curve",
                 dim=f"{D['n_lc']['ETZ']} + {D['n_lc']['CTL']} light curves; injection recovery 85-91% at S/N > 7"),
            dict(label="E: Earth Transit Zone, 200 pc", value=f"{E['n_etz']} ETZ stars vs parallel strips", dim=f"largest |z| = {zmax:.2f} across {len(E['tests'])} properties"),
            dict(label="B: period ratios", value="no pair exact to 1e-5; no harmonic systems", dim="all near-exact pairs are known resonant chains"),
            dict(label="C: small bodies", value="no hardware-like area-to-mass", dim="11/13 dark comets and 2/2 later-active asteroids recovered; 0/5 false alarms"),
        ],
        viewer_data=dict(plot=dict(mode="scatter", x_label="|chi| threshold (W3 excess significance)", y_label="Stars beyond threshold",
                                   series=[dict(label="positive tail (excess)", style="points", color="#b91c1c", points=pos),
                                           dict(label="negative tail (deficit: noise control)", style="points", color="#64748b", points=neg)])),
        reproduce=dict(command="see README in the repository; each experiment is one script in src/",
                       files=[dict(path=f"findings/code/{fid}/skydex_followup_list.csv", label="Ranked follow-up list with natural explanations"),
                              dict(path=f"findings/code/{fid}/EXPERIMENTS.md", label="Full log: method, controls, numbers and verdict for each experiment"),
                              dict(path=f"findings/code/{fid}/exp_a_candidates_simbad.csv", label="Mid-IR excess candidates with SIMBAD identifications")],
                       repo=REPO,
                       data_inputs="ESA Gaia DR3 TAP (by HEALPix range) x AllWISE best neighbour; IRSA; NASA Exoplanet Archive; JPL SBDB; MAST TESS-SPOC HLSP; VizieR"),
        credit=dict(observed_by="Gaia (ESA), WISE (NASA/JPL), TESS (NASA), Kepler/K2 and TESS planet hosts, Minor Planet Center observers",
                    measured_by="Craig R. Walton with Claude Code", found_by="Craig R. Walton with Claude Code"),
        data=dict(survey="Gaia DR3; AllWISE; TESS-SPOC FFI; JPL SBDB; NASA Exoplanet Archive", release=f"as of {DATE}", usage_rules="Public archive data"),
        known_check=dict(date=DATE, sources=["SIMBAD (CfA mirror) for all 39 mid-IR and 9 under-luminous candidates", "VizieR: VSX, NVSS, FIRST, Patel+14, SDSS",
                                             "skydex.org/llms.txt (every finding)", "arXiv / ApJ for the NEO pairs and dark comets"],
                         result=("The dark-comet flags 2016 TA56 and 2010 LU108 are already on Skydex (credited); 2005 TF-2024 WS19 is published. "
                                 "8 of 39 mid-IR candidates returned no SIMBAD match, which may include mirror timeouts.")),
        reported_to="not yet")
    body = f"""
## Plain-language summary
If someone else were building things around other stars, or in our own Solar System, the traces might be unnatural orbits,
waste heat, or strange dimming. We ran seven searches of public data for those traces, each paired with a control that
cannot contain the signal. Everything we found has an ordinary natural explanation.

## Introduction
Technosignature claims are easy to make and hard to falsify. This entry records clean, bounded null results, so later
searches can reuse the controls and skip sky that has already been checked. It overlaps with other Skydex searches of WISE
excess but adds orbit-based and Earth-Transit-Zone tests.

## Methods
Each experiment has a control and is validated by recovering known or injected cases:
- **B (period ratios):** a cross-system shuffle.
- **C (small bodies):** natural radiation-pressure NEOs and a node-randomised orbit control.
- **A (mid-IR excess):** the negative tail of χ and a chance-alignment estimate.
- **D/E (Earth Transit Zone):** parallel ecliptic-latitude strips.
- **F (under-luminous stars):** velocity and GALEX controls.

## Results
The W3 excess counts ({W3['n_chi_gt5']} at chi > 5 against {W3['n_chi_lt_m5']} at chi < -5 and {W3['expected_chance_alignment']} expected
from chance alignment) are explained by young stars, debris discs and plane confusion. The plot shows both tails.

Other results:
- **Small bodies:** no hardware-like area-to-mass ratio, including all 8 Earth-like-orbit NEOs with radial fits.
- **TESS dips:** no excess of aperiodic dips in the Earth Transit Zone.
- **ETZ star properties:** no property deviates (largest |z| = {zmax:.2f} at 200 pc).

The natural by-products are one new young NEO-pair candidate (2011 GC-2021 GC6, own entry), independent recoveries of two
dark-comet candidates already on Skydex, and an unexplained 22 µm excess on {w4.simbad_id} ({w4.sp_type}).

## Discussion
Sensitivity is bounded:
- **W3:** blind to excesses below about 20-50% of the photosphere.
- **TESS dips:** recovery is 85-91% only above S/N 7.
- **Earth Transit Zone:** 1229 stars within 100 pc and 9091 within 200 pc.

Raw downloads are left out (refetch scripts are in the repository). The next test for {w4.simbad_id} is archival
Spitzer/Herschel photometry to tell a debris disc from cirrus.
"""
    shutil.copy(R("docs/EXPERIMENTS.md"), R("results/EXPERIMENTS_copy.md"))
    write(fid, front, body, [("results/skydex_followup_list.csv", "skydex_followup_list.csv"),
                             ("results/EXPERIMENTS_copy.md", "EXPERIMENTS.md"),
                             ("results/exp_a_candidates_simbad.csv", "exp_a_candidates_simbad.csv")])
    os.remove(R("results/EXPERIMENTS_copy.md"))


if __name__ == "__main__":
    pair_entry()
    null_entry()

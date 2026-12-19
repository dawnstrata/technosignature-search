# Open, controlled searches for anomalies that could indicate artificial influence on planetary and stellar systems, with null results reported

A set of cheap, streamed experiments on public catalogues. Each one asks whether some class of object looks *less natural
than it should*:
- orbits too exact or too patterned;
- small bodies with accelerations a rock can't explain;
- objects parked in Earth's co-orbital niches;
- mid-infrared "waste heat";
- stars dimmed at fixed colour;
- unusual properties or dimming events for stars that can see Earth transit the Sun.

Every experiment has an explicit control or null model. Each is validated by blind recovery of known natural objects or by
injected signals, with completeness and false-alarm rates reported. **Nothing here is claimed to be artificial.**
Candidates are anomalies whose natural explanations the test at hand couldn't rule out, listed with those explanations.
Null results are reported as results.

Author: **Craig Walton** (ORCID [0000-0003-2659-644X](https://orcid.org/0000-0003-2659-644X)). The analysis code was
written with Claude (Anthropic).

**Status as of 2026-12-19 (one overnight run).**
- Seven experiment groups, all with controls.
- **Overall result: null.** No population-level excess beyond natural explanations in any test. No individual object
  needs a non-natural explanation.
- A short, ranked list of natural-science follow-up targets is [below](#ranked-follow-up-list).
- Data volume: about 0.4 GB streamed and discarded; about 60 MB kept.

| | Experiment | Control / null | Validation | Result |
|---|---|---|---|---|
| **B** | Exoplanet period ratios: too exact? integer-coded? equally spaced? (1371 adjacent pairs) | Cross-system shuffle; ratio resampling | Known resonant chains recovered; injected exact ratios recovered at 97–100% for σ_rel < 10⁻⁴ | **Null.** The mild excess at Δ < 3×10⁻⁴ is entirely published resonant systems. No pair is exact below 10⁻⁵. No coded chains. |
| **C1** | Asteroids with non-gravitational accelerations a rock can't explain (642 SBDB solutions) | Natural radiation-pressure NEOs (false-alarm control) | 11/13 known "dark comets" recovered; 0/5 false alarms; 2/2 later-active asteroids flagged | **Null** for non-natural. Two new dark-comet candidates (2016 TA56, 2010 LU108). |
| **C3** | NEO orbit clustering (D_SH), 18 667 NEOs | Node-randomised and node+perihelion-randomised catalogues | Three tightest pairs are the three published young pairs, recovered blind | **Null** for non-natural. Excess = known genetic pairs; three new pair candidates. |
| **C4** | Earth co-orbitals / Trojans (the "lurker" niche), 280 NEOs integrated ±500 yr | n/a (classification) | Both known Earth Trojans (2010 TK7, 2020 XL5) recovered as L4 tadpoles; known QS/horseshoes recovered | **Null.** The only other tadpole (2005 QQ87, L5) is already published. |
| **A** | Mid-IR (W3/W4) excess, 100 pc main sequence (33 779 / 6 710 stars) | Negative tail; chance alignment from AllWISE counts; Gaia-blend set | TW Hya and known debris discs top the list; injected +50% W3 excess recovered at 97% | **Null.** 34 W3 excesses vs ≈ 27 expected from noise plus chance; most are young stars or in the plane; no radio counterparts. |
| **F** | Under-luminous ("dimmed") main-sequence stars, 157 964 stars | Kinematics; RV; GALEX UV; mid-IR | Subdwarf fraction rises to 26% at v_tan > 150 km/s | **Null.** Shortlist is kinematically and UV-consistent with metal-poor subdwarfs; none has IR excess. |
| **E** | Earth Transit Zone stars vs 16 parallel strips and 500 random great circles, 12 properties | Parallel strips (same Gaia scanning regime); random great circles | Power: an ETZ excess of ×1.2 (RUWE), ×1.5 (variability) or ×2 (NSS) would be detected | *see below* |
| **D** | Aperiodic dimming events in TESS light curves of ETZ stars vs matched control strip | Matched control strip; cross-star systematics veto | Injected Boyajian-like dips | *see below* |

Details of every experiment (method, control, numbers, verdict): [`docs/EXPERIMENTS.md`](docs/EXPERIMENTS.md).
Literature check (what was confirmed vs recalled): [`docs/LITERATURE.md`](docs/LITERATURE.md).

## Ranked follow-up list

All are natural-science targets; none is a technosignature candidate.

<!--FOLLOWUP-->

## Using this if you are searching too

- **Controls that mattered.**
  - In WISE W3, the noise tail and chance alignment alone predict ≈ 27 of the 34 "excess" stars. Any Dyson-sphere-style
    IR-excess claim needs both controls.
  - An Eddington guard is essential: test only stars whose *photosphere* is above the detection limit. Without it we got
    100+ spurious faint excesses and zero negative outliers.
- **For non-gravitational screens**, published dark comets and later-active asteroids make a ready-made positive control.
  Small NEOs with radiation-pressure detections make a false-alarm control.
- **For co-orbital searches**, a single-epoch longitude cut is useless, because discovery geometry crowds objects near
  Earth. Integrate the resonant angle. A simple N-body leapfrog reproduces the published classes in a minute.
- **For orbital-architecture "engineering" tests**, the null must keep natural resonance capture. The catalogue's period
  precision (median 1.4 × 10⁻⁵) sets the floor for any "exact ratio" claim.
- **Services:**
  - ESA Gaia TAP sync queries time out in dense plane chunks; asynchronous jobs work (about 30 s each, 6 in flight).
  - SIMBAD was down all night (CDS "page unavailable"), so VizieR on the CfA mirror was used for cross-checks.
  - MAST catalogue queries hung. TESS-SPOC FFI light curves can be fetched by deterministic URL, with sectors from
    `tess-point`.

## Reproducing

```bash
python3 -m venv .venv && .venv/bin/pip install numpy scipy pandas astropy astroquery requests matplotlib tess-point pypdf
.venv/bin/python src/exp_b_orbits.py          # Experiment B (needs data/pscomppars.csv from the NASA Exoplanet Archive TAP)
.venv/bin/python src/exp_c_nongrav.py         # C1 (data/sbdb_ast_nongrav.json from the SBDB query API)
.venv/bin/python src/exp_c_pairs.py           # C2/C3 (data/sbdb_neo.json)
.venv/bin/python src/exp_c_coorbital_integrate.py 500
.venv/bin/python src/fetch_gaia_wise.py 384 10 # Gaia x AllWISE stream (async fallback: src/fetch_gaia_wise_async.py)
.venv/bin/python src/wise_counts.py && .venv/bin/python src/exp_a_irexcess.py
.venv/bin/python src/exp_f_underluminous.py && .venv/bin/python src/exp_f_followup.py
.venv/bin/python src/exp_e_etz.py
.venv/bin/python src/exp_d_dips.py 600 && .venv/bin/python src/exp_d_analyze.py
```

Data products are from the NASA Exoplanet Archive, JPL SBDB, ESA Gaia DR3, AllWISE (IRSA), GALEX, NVSS/FIRST, VSX
(via VizieR) and TESS-SPOC (MAST). Please cite the original catalogues if you use the derived tables.

## Caveats

- Every test is limited by its catalogue:
  - only known planets (B);
  - only objects with JPL non-grav solutions (C1);
  - 100 pc and bright-in-W3 stars only (A);
  - TESS-SPOC FFI light curves only, ≤ 3 sectors per star (D).
- A null here constrains only what each test could see. Each experiment's section states its sensitivity.
- SIMBAD checks of the candidate lists are pending because the service was down. VizieR checks were done instead.

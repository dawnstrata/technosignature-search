# Experiment log

Every experiment is listed with its method, control/null, validation, numbers and verdict, positive or not.
Wording rule: nothing here is called artificial. "Anomaly" means a statistical outlier we could not explain away with
the test at hand. Natural explanations are listed for each.

---

## Experiment B: exoplanet period ratios, "too exact" or "coded" orbits (2026-12-19, done: **null**)

**Question.** Clement et al. (2022) proposed that exact integer-ratio resonant chains could act as beacons. Do any known
planetary systems have period ratios closer to exact small-integer fractions, or more "patterned", than natural
dynamics and chance allow?

**Data.** NASA Exoplanet Archive `pscomppars` (6488 planets, fetched 2026-12-19). 1371 adjacent pairs with ratio ≤ 10.5 in
the multi-planet systems (`src/exp_b_orbits.py`).

**Statistic.** For each adjacent pair, Δ = (P₂/P₁)/(p/q) − 1, where p/q is the nearest low-order fraction (q ≤ 7, p−q ≤ 3, or
an integer 2–10). We count pairs with |Δ| < ε for ε = 10⁻² … 10⁻⁵.

**Nulls (300 realisations each).**
- N1 shuffle: periods drawn from other systems of the same multiplicity.
- N2 ratio-resample: adjacent ratios drawn from the empirical ratio distribution with 3% log-jitter. This keeps the broad
  natural pile-ups and destroys any finer exactness.

**Validation.**
- Known resonant chains are recovered at |Δ| ~ 10⁻³–10⁻⁴: Kepler-223 (4e-5, 1.4e-3, 3.8e-4), HD 110067 (all ≤ 4.6e-4),
  TOI-1136, Kepler-60.
- TRAPPIST-1 (2–13 × 10⁻³) and TOI-178 and K2-138 (~10⁻²) show the larger offsets typical of natural, librating or
  near-resonant chains.
- Injected exact-fraction pairs, perturbed by each real pair's catalogued period error:
  - recovery at ε = 10⁻⁴ is 100% for σ_rel < 10⁻⁵ and 97% for 10⁻⁵–10⁻⁴, falling to 35% for 10⁻⁴–10⁻³;
  - recovery at ε = 10⁻⁵ is 91% for σ_rel of 10⁻⁶–10⁻⁵.
- The median pair has σ_rel = 1.4 × 10⁻⁵, so this catalogue can test exactness to ~10⁻⁴ for about half the pairs and to
  ~10⁻⁵ for about a third.

**Results (B1, exactness).**

| ε | 1e-2 | 3e-3 | 1e-3 | 3e-4 | 1e-4 | 3e-5 | 1e-5 |
|---|---|---|---|---|---|---|---|
| real pairs | 256 | 72 | 33 | 13 | 5 | 3 | 0 |
| N1 mean | 311.7 | 93.7 | 30.9 | 9.5 | 3.2 | 0.98 | 0.36 |
| N2 mean | 271.6 | 81.5 | 27.5 | 8.5 | 2.8 | 0.84 | 0.28 |
| p(N2 ≥ real) | 0.85 | 0.88 | 0.14 | 0.04 | 0.13 | 0.013 | 1 |

- **Pairs closer than 3 × 10⁻⁴ show a mild excess** (local p ≈ 0.01–0.04; about 14 correlated trials, so the
  trials-corrected p is ≈ 0.2).
- **Every pair in that excess belongs to a published resonant system.** In order of |Δ|: TOI-1136 e/f (7:5), Kepler-87 b/c,
  HD 110067, Kepler-223, TOI-561, Kepler-50, Kepler-60, Kepler-110, HR 858, Kepler-202.
- Captured mean-motion resonance is the expected natural cause.
- **No pair is consistent with an exact fraction at a precision better than 10⁻⁵.**
  - Most of the tight pairs differ from exact at 8–112σ, as librating resonances should.
  - Only three are consistent with exact within 3σ, and all are known resonant systems:
    - TOI-1136 e/f, σ = 6.5e-5;
    - Kepler-223 b/c, σ = 6e-5;
    - Kepler-87 b/c, 3.0σ with σ = 8e-6.

**Results (B2, coded chains).**
- No system has all periods at integer multiples (n ≤ 30) of the innermost to within 2 × 10⁻³. Chance expectation is 0.1.
- 5 systems have every adjacent ratio within 5 × 10⁻³ of a low-order fraction, against 2.2 expected (p = 0.08–0.09). They
  are HD 110067, Kepler-223, TOI-1136, Kepler-60 (all known resonant chains) and Kepler-398 (5/3, 5/3).
- 1 system, Kepler-398, has the same fraction twice (p = 0.09–0.16).
- No prime-number, Fibonacci or consecutive-integer coding was found.

**Results (B3, equal spacing).**
- Real ≥ 4-planet systems are more regularly spaced than N2: median CV of log ratios 0.28 vs 0.37, p < 1/300. This is the
  known natural "peas in a pod" regularity.
- The most regular system is **Kepler-1987**: periods 2.346, 3.648, 5.645 and 8.743 d; ratios 1.555, 1.547, 1.549; CV 0.005.
  - It is not near a low-order resonance.
  - Probability that the most regular of 126 systems reaches this CV under N2 is p ≈ 0.014. That figure already includes the
    look-elsewhere factor over systems, but not the known natural regularity.
  - Its planets were validated statistically by machine learning (Valizadegan et al. 2023), with no TTV or dynamical study
    found.
  - Natural explanations: the peas-in-a-pod tail, chance, or the convergent-migration spacing of compact chains.
  - It goes on the follow-up list as low priority. A TTV/dynamical-stability look would settle whether the spacing is
    dynamically special.

**Verdict.** Null. Exoplanet period ratios show the natural resonant structure and nothing tighter than captured resonance
produces. Limitations:
- It covers only known planets, which are biased towards transiting compact systems.
- Exactness is untestable below the period precision (~10⁻⁵ at best).
- Archive periods for some RV systems are fitted with resonance assumptions.

Files: `results/exp_b_summary.json`, `results/exp_b_pairs.csv`, `results/exp_b_tightest.csv`, `results/exp_b_mincv.json`.

---

## Experiment C: solar-system small bodies (2026-12-19, done: **null; two new dark-comet candidates, natural**)

Data:
- JPL SBDB query API: all 43 664 NEOs with osculating elements (`data/sbdb_neo.json`, 12 MB).
- All 642 asteroid-class objects with fitted non-gravitational parameters (`data/sbdb_ast_nongrav.json`).

### C1. Non-gravitational accelerations that a rock cannot explain (`src/exp_c_nongrav.py`)

**Method.**
- **Radial A1** is turned into the area-to-mass ratio solar radiation pressure would need, and then into an implied bulk density
  for the object's size (D from H with albedo 0.05–0.5, or the measured diameter). Reflectivity factor 1+p = 2 is the most
  generous choice. A flag means implied density < 0.1 g cm⁻³ at > 3σ, or a negative (sunward) A1. This is how the
  Surveyor-2 Centaur stage (2020 SO) was recognised as human-made.
- **Transverse A2** is compared with a generous Yarkovsky envelope, |A2| ≲ 2.5 × 10⁻¹⁴ au d⁻² (1 km / D), using the smallest D
  allowed. A flag means more than 10× the envelope at > 3σ.
- **Out-of-plane A3** is flagged at > 3σ.

**Controls and validation.**
- *False-alarm control:* 5 small NEOs with published, natural radiation-pressure detections (2009 BD, 2012 LA, 2011 MD,
  2012 TC4, 2015 TC25). **0/5 flagged.** Their implied densities are 1.8–3.3 g cm⁻³.
- *Completeness:* published "dark comets" (Seligman et al. 2023; 2024, arXiv:2412.07603) that are in SBDB with
  non-grav solutions. **11/13 recovered.** The misses are 1998 KY26 and 2001 ME1; 2001 ME1 sits at 8.9× the envelope, just
  under the cut.
  - Caveat: JPL fits A1/A3 mainly when an object needs them, so the A1/A3 recovery is partly circular. The A2 test is the
    cleaner one, recovering 2003 RM, 2005 UY6, 1998 FR11 and 2012 UR158.
- *Objects later seen active:* 457175 (2008 GO98), the quasi-Hilda comet 362P, and 1998 SH2, where a faint tail was seen in
  2025 after non-gravitational perturbations had been noticed (NASA/JPL). **Both flagged.** So the screen finds comets.

**Results.**
- 11 asteroids have A1 at > 3σ and 593 have A2 at > 3σ.
- **No object has a radiation-pressure area-to-mass ratio that needs a non-rocky body.**
- **That includes all 8 Earth-like-orbit NEOs with A1 solutions** (2020 CD3, 2006 RH120, 2020 GE, 2021 GM1, 2026 QQ8,
  2020 WY, 2021 VH2, 2012 LA). Their implied densities are 0.9–7.6 g cm⁻³, the range expected for small rubble or monoliths,
  and none is a rocket-stage-like outlier.
- Two flagged objects are not in the published dark-comet lists. *Update 2026-12-19:* both had already been posted to Skydex by others (2010 LU108 by V. Mathur on 2026-12-10; 2016 TA56 in R. Pinho's census on 2026-12-13), so ours are independent recoveries:
  - **883607 (2016 TA56):** A2 = −3.19 ± 0.36 × 10⁻¹² au d⁻² (8.9σ), 57× the envelope. H = 18.1, a = 2.69 au, e = 0.78,
    i = 32°, Tisserand T_J = 2.69 (a comet-like orbit). The arc starts with 2007 precovery data.
  - **2010 LU108:** A2 = +5.56 ± 0.57 × 10⁻¹³ (9.7σ), 18× the envelope. D = 0.83 km with NEOWISE albedo **0.026** (very
    dark), a = 2.23, e = 0.82, T_J = 3.07. This is the orbit class of the "outer dark comets" 2012 UR158 and 2005 UY6.
  - Natural explanations: weak cometary outgassing ("dark comet", the most likely), bad precovery astrometry, or a
    Yarkovsky envelope too tight for low-density bodies.
  - Follow-up: deep imaging for activity near perihelion; astrometric re-reduction of early data.

### C2. Earth-like orbits (`src/exp_c_pairs.py`)

- Inventory: 135 NEOs with |a − 1| < 0.05 au, e < 0.1 and i < 5° (`results/exp_c2_earthlike.csv`).
- Where an area-to-mass ratio can be tested, the result is in C1: all natural-looking.
- No further statistic: there is no clean null for "how many Earth-like NEOs should exist" without a full debiased population
  model. This is an inventory, not a test.

### C3. NEO orbit clustering vs orientation-randomised control (`src/exp_c_pairs.py`)

**Method.**
- Sample: asteroid-class NEOs with arcs ≥ 30 d (18 667).
- Statistic: Southworth–Hawkins D_SH for all pairs close in (q, e, i).
- Controls (20 realisations each):
  - node Ω randomised (primary);
  - Ω and ω both randomised. This over-states any excess, because discovery near 1 au couples ω to (q, e).
- Injected synthetic pairs: recovered at D < 0.02 for 99.5% of true D = 0.002, 96% at 0.005, 75% at 0.01.

**Results.**

| D_SH < | 0.005 | 0.01 | 0.02 | 0.03 | 0.05 |
|---|---|---|---|---|---|
| real pairs | 4 | 6 | 53 | 260 | 2467 |
| control (Ω random), mean / max | 0.1 / 1 | 0.85 / 4 | 22.7 / 28 | 157.6 / 180 | 1872 / 1954 |

- **There is a clear excess at small D.**
  - **The three tightest asteroid pairs are all published young natural pairs, recovered blind:**
    - 2012 QG8 – 2024 GE1 (D = 3.2 × 10⁻⁴; a candidate YORP-fission pair, ApJ 2026, per a CAS news report);
    - 2019 PR2 – 2019 QR6 (D = 3.5 × 10⁻⁴; Fatka et al. 2022);
    - 2017 SN16 – 2018 RY7 (D = 2.2 × 10⁻³; Moskovitz et al. 2019).
  - The 2026 study's 2022 MY3 – 2022 OP8 pair is present at D = 2 × 10⁻⁴ but falls just below our 30-day arc cut.
  - Before the cut, the list is led by 73P/Schwassmann–Wachmann 3 fragments and 1-day-arc duplicates.
- **Next tightest, not found in a brief search:**
  - 2005 TF – 2024 WS19 (D = 0.0042);
  - 2011 GC – 2021 GC6 (0.0073);
  - 2020 VU4 – 2025 TR11 (0.0074).
  - These are natural pair candidates (rotational fission or binary dissociation). They may already be in the 2026 ApJ
    catalogue.
- The broad excess at D = 0.02–0.05 is consistent with known structure: genetic pairs, resonances, and residual ω/Ω
  selection.

### C5. Backward integration of the NEO-pair candidates (`src/exp_c5_pair_convergence.py`)

**Method.**
- Each body's barycentric state at JD 2461000.5 comes from JPL Horizons.
- 50 clones per body are drawn from the SBDB covariance, with their deviations mapped to that epoch by two-body motion.
- All clones are integrated back 20 kyr with the Sun, Venus, the Earth–Moon barycentre, Mars, Jupiter and Saturn
  (leapfrog, dt = 1 d).
- Test: the fraction of clone pairs that pass within 1e5 km of each other more than 50 yr ago.
- Secular-angle convergence (ΔΩ and Δϖ < 0.2°) is recorded too.
- Controls:
  - positive: the published young pair 2012 QG8 – 2024 GE1;
  - published: 2005 TF – 2024 WS19;
  - chance: two pairs from our own list at D = 0.011–0.012.

**Results** (`results/exp_c5_pair_convergence.json`, `results/exp_c5_table.csv`).

| Pair | role | clone pairs < 1e5 km | median epoch | angles converge |
|---|---|---|---|---|
| 2011 GC – 2021 GC6 | candidate | 37% | ~1.1 kyr ago (5–95%: 0.11–6.4 kyr) | 43% |
| 2020 VU4 – 2025 TR11 | candidate | 6% | ~7 kyr | 14% |
| 2012 QG8 – 2024 GE1 | positive control | 55% | ~0.3 kyr | 98% |
| 2005 TF – 2024 WS19 | published | 10% | ~13 kyr | 16% |
| 2010 RB130 – 2014 SS1 | chance | 4% | – | 55% |
| 2007 RS12 – 2019 LG5 | chance | 2% | – | 0% |

- **Secular-angle convergence does not discriminate:** one chance pair converges in 55% of clones. The claim rests only
  on the close-approach test.
- **2011 GC – 2021 GC6 behaves like the positive control. It is a young-pair candidate.**
  - Both orbits are single-opposition (arcs 81 d and 54 d; condition code 6).
  - The two are separate bodies: they sit 13° apart in mean anomaly, more than 30σ for either orbit.
- 2020 VU4 – 2025 TR11 is not distinguished from chance.
- The test has low completeness for older pairs: the published 2005 TF – 2024 WS19 passes only 10%.
- Limitations:
  - no clone reaches a break-up-like encounter (< 1e4 km at < 1 m/s), and the positive control does so in only 2%;
  - dt = 1 d, no Yarkovsky drift, softened close Earth approaches.
- Skydex draft: `skydex/findings/neo-pair-candidate-2011gc-2021gc6.md`.
- Literature check:
  - not in Liu et al. 2026 (ApJ 1007, 50), Shober 2026 (ApJ 1000, 254), arXiv:2601.03990 or Skydex;
  - Liu et al.'s Table 4 was read only in summary.

### C6. 2016 TA56: does the non-gravitational detection survive without the 2007 night? (2026-12-24, `src/exp_c6_ta56_refit.py`)

**Method.**
- Find_Orb (Bill Gray; built locally, DE440) fitted to all 102 MPC observations of 883607 (2016 TA56).
- Gravity only, then with radial and transverse terms A1, A2 (r⁻² law).
- Repeated without the single 2007 night (12 observations, stations 568 and T14), and without both 2007 and 2026.
- Residuals inspected by year.

**Results** (`results/exp_c6_ta56_refit.json`).

| Data | Fit | Obs used | rms | A2 (au d⁻²) |
|---|---|---|---|---|
| all (2007–2026) | gravity | 95/102 | 0.42″ | – |
| all | A1 + A2 | 95/102 | 0.33″ | (−3.66 ± 0.59) × 10⁻¹² (6.3σ) |
| no 2007 (2016–2026) | gravity | 87/90 | 0.39″ | – |
| no 2007 | A1 + A2 | 86/90 | 0.37″ | (−4.0 ± 4.5) × 10⁻¹² (0.9σ) |
| no 2007, no 2026 | A1 + A2 | | | (+1.6 ± 8.9) × 10⁻¹² |

- JPL's solution: A2 = (−3.19 ± 0.36) × 10⁻¹². Our all-data value agrees.
- In the gravity-only all-data fit, the 2007 night itself fits well (0.10″ rms). The misfit shows up in 2026
  (G37, 1.34″) and as a −0.42″ RA offset in 2017. Without 2007, everything fits with gravity alone.
- **So the A2 detection rests entirely on the 2007 precovery night.** Without it, the value is the same but its error
  grows eightfold. There is no tension, and also no independent confirmation.
- **Decisive test** (`results/exp_c6_ta56_ephem_diff.json`): the gravity-only (no-2007) and A1 + A2 (all-data)
  predictions differ by 0.8–1.3″ in Oct–Dec 2029 (V ≈ 22.8), and by **4–11″ in Aug–Oct 2030 (V 20.5–22.2)**.
  Their 1σ uncertainties are about 0.02″ (gravity) and up to 0.6″ (A1 + A2). Astrometry in 2030 decides it, unless the
  2007 measurements are re-reduced first.

### C7. 2011 GC – 2021 GC6: precovery, ITF search, refit and a Yarkovsky re-run (2026-12-24)

**Refit** (Find_Orb, gravity only, DE440; `results/fo/2011_GC/`, `results/fo/2021_GC6/`).
- 2011 GC: 77 of 79 observations used, 2011 Apr 1 – Jun 21, rms 0.44″.
- 2021 GC6: 58 of 58 used, 2021 Apr 9 – Jun 2, rms 0.34″.
- The elements match JPL's: a = 2.2461 / 2.2501 au, e = 0.4916 / 0.4918, i = 2.533° / 2.526°, Ω = 242.42° / 242.33°,
  ω = 342.12° / 341.88°.

**Where could precoveries be?** (Find_Orb daily ephemerides with 1σ sky uncertainty, 2004–2035.)
- 2011 GC is brighter than V = 23.5, with a usable 3σ uncertainty (< 2°), on only 200 days in 2011 and 35 days in Feb–Mar 2021.
  - In 2021 it peaks at V ≈ 23.1, with 1σ ≈ 1500″ along track.
  - Every other apparition from 2004 to 2026 is fainter than V ≈ 24.4.
- 2021 GC6 is brighter than V = 23.5 only in 2021, its discovery apparition. It is fainter than V ≈ 25 in 2011, 2014, 2017 and 2024.
- **Future:** neither gets brighter than V ≈ 23.8 (2011 GC, Aug 2028) or V ≈ 24.6 (2021 GC6, Jan 2031) before 2035.
  - Both sky uncertainties are then 0.5–0.7°.
  - Recovery needs a targeted deep search: a wide-field 4-m-class or Rubin-depth survey.
  - 2028 is the best chance.
- Archival precovery (SSOIS, DECam, PS1, ZTF) is therefore only plausible in 2021 for 2011 GC (V ≈ 23.1–23.5, which
  needs DECam or HSC depth). No other window reaches V < 22.

**ITF search** (`src/exp_c7_itf_precovery.py`, MPC Isolated Tracklet File of 2026-12-19, 8.9 M detections).
- Match criteria:
  - within 3σ + 120″ of the prediction, on a usable day;
  - reported magnitude within 2 mag of the prediction;
  - tracklet rate within 30% and direction within 30° of the predicted motion.
- Positive control: each object's own MPC observations pass the same position filter (79/79 and 58/58).
- Sky-shifted controls: the predictions offset by ±3° and ±6° in RA.
- Results:
  - 2021 GC6: 0 ITF detections anywhere near the prediction, nominal or shifted.
  - 2011 GC: 3 motion-consistent G96 tracklets on 2021 Feb 5 (C4R5PU2, C4R5Q52, C4R5VH2; V 21.4–22.4).
    - They sit 1.0–1.5° from the prediction, 2.3–2.5σ along track. Two are 2–3° across track. They are 1–2 mag
      brighter than predicted.
    - Each one, added to the 2011 arc, is rejected by Find_Orb. Even with the outlier rejection switched off, the best
      link leaves ~3500″ residuals on the 2021 points.
    - The +6° shifted control finds a comparable motion-consistent tracklet. **Not a recovery.**
- **ITF result: null.** No unlinked detection extends either orbit.

**Yarkovsky re-run** (`src/exp_c5b_pair_convergence_yarko.py`).
- C5 repeated with 200 clones per body.
- Each clone also gets a random transverse drift A2 ∈ [−A2max, +A2max], with A2max = 4.6 × 10⁻¹⁴ × (0.49 km / D)
  au d⁻² (Bennu's measured value scaled as 1/D; D from H at albedo 0.15).

**C5b results** (`results/exp_c5b_pair_convergence_yarko.json`; 200 clones per body, 201 clone pairs, 20 kyr).

| Pair | role | < 1e5 km, C5b (C5) | encounter epoch 5/50/95% (yr ago) | < 1e4 km & < 1 m/s |
|---|---|---|---|---|
| 2011 GC – 2021 GC6 | candidate | **35%** (37%) | 98 / 476 / 5636 | 0% |
| 2020 VU4 – 2025 TR11 | candidate | 7% (6%) | 4375 / 9493 / 18432 | 0% |
| 2012 QG8 – 2024 GE1 | positive control | 59% (55%) | 101 / 296 / 2213 | 2.5% |
| 2005 TF – 2024 WS19 | published | 10% (10%) | 949 / 7539 / 16624 | 0% |
| 2010 RB130 – 2014 SS1 | chance | 4.5% (4%) | – | 0% |
| 2007 RS12 – 2019 LG5 | chance | 5% (2%) | – | 0% |

- Adding Yarkovsky drift and four times as many clones changes nothing. 2011 GC – 2021 GC6 stays at about 60% of the
  positive control's rate and about 7× the chance rate.
- The median encounter is now ~0.5 kyr ago, but the spread is wide: 0.1–5.6 kyr.
- **C7 verdict:** the candidate survives every test we can run from the ground archive. Only new astrometry can
  sharpen it: a targeted deep recovery of 2011 GC in 2028, or of 2021 GC6 around 2031.

**Verdict for C.**
- The validation behaved as designed: comet fragments, known young pairs, known dark comets and later-active asteroids all
  came out on top.
- No small body showed a non-gravitational signature or orbital association that natural processes don't already
  explain.
- **Null for anything beyond natural.** Two dark-comet candidates and three NEO-pair candidates are listed for
  natural-science follow-up.

Files:
- `results/exp_c1_summary.json`, `results/exp_c1_radial.csv`, `results/exp_c1_transverse.csv`
- `results/exp_c23_summary.json`, `results/exp_c3_neo_pairs.csv`, `results/exp_c2_earthlike.csv`

### C4. Earth co-orbitals and Trojans (the classic SETA "lurker" niche) (`src/exp_c_coorbital_integrate.py`, `src/exp_c_qq87.py`)

**Method.**
- Sample: all NEOs with |a − 1| < 0.02 au and arcs ≥ 30 d (280 objects).
- Integration: Sun, Venus, the Earth–Moon barycentre and Jupiter, as an N-body leapfrog with dt = 0.25 d over ±500 yr. The
  mean-longitude offset from Earth, Δλ(t), is recorded once a year.
- Classes:
  - L4/L5 tadpole: Δλ never crosses 0° or ±180°;
  - quasi-satellite: |Δλ| < 90° throughout;
  - horseshoe: avoids 0° and crosses 180°;
  - circulating/transient, and compound.
- A first snapshot-only attempt, Δλ at a single epoch, was discarded as non-discriminating: discovery geometry crowds
  Δλ towards small values. That attempt is recorded here for honesty.

**Validation (blind).**
- Both known Earth Trojans come out as **L4 tadpoles**: 2020 XL5 (Δλ 63°–95°) and 2010 TK7 (25°–154°).
- Known quasi-satellites are recovered: (277810) 2006 FV35 (|Δλ| < 27°).
- Prithvi (2010 SO16) comes out as a horseshoe, as published.
- 2002 AA29 and Kamo'oalewa come out "compound" or "transient", consistent with their published horseshoe↔QS switching.

**Results.**
- **One object, 2005 QQ87, comes out as an L5 tadpole** (Δλ −174° to −36° over ±500 yr; i = 34°, e = 0.30, H = 22.8).
  - **This is already published**: arXiv:2604.13296 lists it as an L5 tadpole and arXiv:2410.20015 as an Earth "jumping"
    co-orbital. It is a blind recovery, not a discovery.
  - **A longer ±3000 yr check** (6 planets, dt = 0.2 d; `results/exp_c4_robust_3000yr.json`) shows it is a tadpole only
    from about −500 to +500 yr and a horseshoe/transient outside that, i.e. a "jumping" co-orbital, as published.
  - In the same run:
    - 2010 TK7 stays an L4 tadpole for about 4500 yr, then jumps to L5. Connors et al. (2011) describe this behaviour.
    - 2020 XL5 is an L4 tadpole over about 4000 yr of the window.
- 2024 JR16 comes out as a horseshoe here, but tadpole in arXiv:2604.13296. That disagreement is within the limits of this
  simple model.
- **No unreported long-lived co-orbital was found.** Every co-orbital class membership we derive matches the published
  natural population. Natural origins (temporary capture from the NEO flux, lunar ejecta) are the accepted explanation.

---

## Experiment A: mid-IR (waste-heat-like) excess on main-sequence stars within 100 pc (2026-12-19, done: **null**)

**Question.** Do nearby main-sequence stars show WISE 12 µm (W3) or 22 µm (W4) excess beyond what natural dust, chance
alignment and noise explain? This is the Project Hephaistos approach (Suazo et al. 2024), but with explicit controls for the
contamination its critics found (Ren et al. 2024: background dust-obscured galaxies in the WISE beam).

**Data.**
- Gaia DR3 × AllWISE (Gaia best-neighbour table) for every Gaia source with parallax > 10 mas. 272 849 rows were streamed
  from ESA in 384 source_id chunks (`src/fetch_gaia_wise.py`, async fallback for the dense plane), keeping 15 MB.
- AllWISE background number counts in 15 random fields (12 at |b| > 20°, 3 in the plane), 0.5° radius, from IRSA
  (`src/wise_counts.py`).

**Selection.**
- parallax_over_error > 10;
- Gaia–AllWISE separation < 1″;
- ext_flag = 0;
- W1 quality A, cc_flags clean in W1 and the tested band, W1 > 5;
- main-sequence band −1.2 < ΔM_G < +1.0, 0.3 < BP−RP < 4.5;
- "clean" means RUWE < 1.4, ipd_frac_multi_peak ≤ 2 and one AllWISE neighbour (146 702 stars). A separate "blend" set
  fails these cuts (33 890 stars).
- **Eddington guard:** only stars whose predicted photospheric W3 < 9.5 (W4 < 7.0) are tested, so detection cannot select
  upward noise. A first run without this guard produced 0 negative outliers and 100+ spurious faint "excesses". That is
  recorded here as a lesson.

**Statistic.**
- χ = (observed W1−W3 − running-median photospheric locus vs BP−RP) / (photometric ⊕ intrinsic scatter). Candidates
  have χ > 5.
- All W3 candidates were re-checked in W2−W3 to rule out W1 saturation: all confirmed (robust z = 5–76).

**Controls.**
1. *Symmetric tail:* the count of χ < −5 gives the non-astrophysical outlier rate.
2. *Chance alignment:* for every tested star, we take the W3/W4 magnitude a background source would need to push χ to 5,
   multiply its AllWISE surface density by the beam area (r = 3.25″ in W3, 6″ in W4), and sum over stars. This gives the
   expected number of contamination "excesses".
3. *Gaia-blend set:* the excess rate for stars failing the astrometric-cleanliness cuts.

**Validation.**
- Injected excesses in W3 are recovered (χ > 5) at 0% for +10% flux, 32% for +20%, 97% for +50% and 99% for +100%.
- W4 is much less sensitive: 12% at +50%, 61% at +100%.
- The two most significant excesses are **TW Hya** (the classical T Tauri star with a protoplanetary disc; W3 ×8, W4 ×107)
  and **HD 191089 = HIP 99273** (a known debris disc).
- 4 of the 6 W4 candidates are in the Patel et al. (2014) WISE debris-disc list: HIP 99273, 36948, 95938 and 103048.
- Patel et al. W4-excess stars inside our tested set: 1 of 13 recovered at χ > 5 and 5 of 13 at χ > 3. That is expected:
  their excesses are 0.17–0.41 mag, at or below our W4 sensitivity.

**Results.**

| | tested (clean) | χ > 5 | χ < −5 (noise control) | expected chance alignment | blend-set rate |
|---|---|---|---|---|---|
| W3 | 33 779 | **34** | 8 | 18.8 | 0.05% (vs 0.10% clean) |
| W4 | 6 710 | **6** | 12 | 1.0 | 0.03% (vs 0.09% clean) |

- **W3.** The noise tail plus chance alignment predicts ≈ 27; 34 are observed. Of the 34:
  - 20 lie at |b| < 5°, where mid-IR cirrus/PAH emission and crowding contaminate W3;
  - 9 are catalogued young or rotational variables in VSX: TW Hya, ROT/BY Dra stars, a T Tauri star. Youth naturally comes
    with warm dust;
  - 9 are at |b| ≥ 5° with no variable-star identification (listed below). Their W3 excesses are 20–36%, with no W4 detection.
- **No W3 candidate has an NVSS or FIRST radio counterpart** (15″/5″). The Ren et al. Hot-DOG signature is absent. One star
  (Gaia DR3 1799991798431932800) has two SDSS galaxies within 6″, so a background galaxy is its likely explanation.
- **W4.** 5 of 6 candidates are known debris-disc or T Tauri stars. One, Gaia DR3 5963381431304985344 (G = 8.0, F-type,
  b = −3.4°, +82% at 22 µm), is not in Patel et al. Its natural explanations are a debris disc (most likely) or Galactic-plane
  cirrus.

**Mid-IR follow-up list (natural explanations first).**
- At |b| ≥ 5° with no VSX identification: Gaia DR3 1757504263952843776, 4658434366622448384, 5221726409897058176,
  4890500627972812928, 5249643662975896320, 3338435820999690880, 6697978996781266304, 6447718467987494784.
  - 4658434366622448384 lies in front of the LMC: background contamination is likely.
  - All have modest W3 excesses that a warm debris disc, an unresolved background source or an unrecognised young-star
    status would explain.
- W4: 5963381431304985344 = **HD 154810** (F5/6V, SIMBAD). No debris-disc paper found in a web search, and it is not on Skydex.
- **HD 154810 follow-up** (2026-12-24, `src/exp_a2_hd154810.py`, `results/exp_a2_hd154810.json`).
  - Is the 22 µm excess the star's, or the Galactic background's (l = 342.2°, b = −3.4°)?
  - Compared with 30 control stars: W4-tested, |b| < 6°, |χ_W4| < 2, W1 5.5–8.5.
  - Field structure:
    - Within 60″ of HD 154810 there are **7** "W4 detections" (S/N > 5, W4 < 8.5) on faint W1 > 11 sources: W4
      knots with no stellar counterpart.
    - Control median: 0. Only 1 of 30 controls has 7 or more (3%).
  - The star's own W4 aperture growth curve (w4mag_1 − w4mag_8 = 1.61 mag) is in the top 10% of controls (median 1.16, 95th percentile 1.73).
  - **Verdict: the excess most likely comes from structured background emission (cirrus or nebulosity).** A
    debris disc isn't ruled out.
  - An archival AKARI/IRAS/MSX check through VizieR was tried. The CDS TAP service hung, so it gave no answer.
  - Next test: a higher-resolution 24 µm image (Spitzer MIPS archive, if covered), or Herschel.
- SIMBAD (CfA mirror, slow; finished 2026-12-19, `results/exp_a_candidates_simbad.csv`, `results/exp_f_lowvel_simbad.csv`):
  - 31 of 39 mid-IR candidates are identified. TW Hya (TT*) and HD 191089 are recovered; one is an emission-line star
    (TYC 700-548-1, Em*); the rest are catalogued high-proper-motion or field stars with no type that explains the excess.
  - 8 returned no match. Some may be mirror timeouts rather than true absences.
  - 8 of the 9 low-velocity under-luminous stars (F) are identified, all as plain high-proper-motion stars (one is SCR J2043-6501, Pe*).
  - VizieR checks (VSX, NVSS, FIRST, Patel+14, SDSS galaxies) cover the full lists.

**Verdict.** **Null for any waste-heat-like population.**
- The W3 excess count is consistent with known natural dust (young stars, debris discs) plus measured noise, chance
  alignment and plane contamination.
- No star shows a large mid-IR excess without a natural identification.
- Sensitivity limits:
  - W3 excesses smaller than about 20–50% of the photosphere are invisible;
  - W4 is weak below about 100%;
  - only within 100 pc, and only stars bright enough in W3 (about 23% of the clean main sequence).
- A Hephaistos-like faint M-dwarf search needs deeper (unWISE) photometry and is out of scope here.

Files: `results/exp_a_summary.json`, `results/exp_a_candidates.csv`, `results/exp_a_candidates_vizier.csv`,
`results/exp_a_chi_W3.csv.gz`, `results/exp_a_chi_W4.csv.gz`, `results/wise_counts.json`.

---

## Experiment F: "too faint for their colour" main-sequence stars (partial-swarm dimming test) (2026-12-19, done: **null**)

**Idea.** An opaque, grey structure partly enclosing a star would dim it at fixed colour. The star would then sit below the
main sequence in a Gaia colour–magnitude diagram, and should also show mid-IR waste heat (Zackrisson et al. 2018 discuss
Gaia-luminosity tests). This is a DR3, 100 pc version with kinematic, UV and IR controls (`src/exp_f_underluminous.py`,
`src/exp_f_followup.py`).

**Selection.** 157 964 stars:
- parallax_over_error > 20, RUWE < 1.2, ipd_frac_multi_peak ≤ 1;
- BP/RP excess factor within 3σ of its colour locus;
- 0.5 < BP−RP < 4.
"Under-luminous" means ΔM_G > +1.5 mag below the low-velocity main-sequence locus, but not on the white-dwarf side
(ΔM_G < 4).

**Positive control (kinematics).** Metal-poor subdwarfs are under-luminous and fast. The under-luminous fraction rises
from 0.06% (v_tan < 50 km/s) through 0.14% (50–85) and 1.1% (85–150) to **26%** (v_tan > 150 km/s). The test sees the known
natural population clearly.

**Candidates.**
- 116 under-luminous stars with v_tan < 85 km/s; 58 of them are bright (G < 17) with parallax_over_error > 50, the
  "shortlist".
- Faint ones (G > 19, 42 stars) are dominated by unreliable BP photometry for red stars.

**Follow-up of the 58.**
- *Radial velocity:* 30 have Gaia RVs, and 19 of those have total space velocity > 85 km/s, up to 383 km/s. They are thick-disc
  or halo subdwarfs that only looked slow on the sky.
- *GALEX NUV:* **0/58 detected, against 20/174 (11.5%) of colour-matched normal stars.** That is the opposite of what an
  unresolved white-dwarf companion would give (UV-bright). It matches old, inactive, metal-poor stars.
- *Mid-IR:* **none of the 116 has a W3 excess.**
  - The test is limited: most are too faint in W3 for the Experiment A test.
  - Still, no star shows the combination a grey re-radiating swarm predicts (under-luminous plus warm excess).

**Verdict.** Null.
- Under-luminous stars in 100 pc are explained as a population by metal-poor (sub)dwarfs: the kinematic trend, high
  RVs, and UV faintness.
- 9 shortlisted stars have low total velocity (< 72 km/s) and remain unexplained individually. They are Gaia DR3
  2599345341757507712, 4797086944709982336, 3191401773149568256, 3388855610318377856, 5137752892950413184,
  3653661440994811136, 2970924952769347712, 6426294621360844160 and 1599181220981575168.
- Their natural explanations are metal-poor thin-disc stars (low-velocity tail), wrong or blended photometry, or
  unrecognised binaries.
- A spectrum ([Fe/H]) settles each one. Low priority.

Files: `results/exp_f_summary.json`, `results/exp_f_underluminous.csv`, `results/exp_f_shortlist*.csv`,
`results/exp_f_followup.csv/json`.

---

## Experiment D: aperiodic dimming events in TESS light curves, Earth Transit Zone vs control (2026-12-19, done: **null**)

**Question.** Do stars that can see Earth transit show more aperiodic, non-transit-like dimming events in TESS than matched
stars just outside the zone? (The test is motivated by Boyajian-like dips and the ETZ "observer" argument.)

**Sample.**
- From the 100 pc Gaia × AllWISE stream with G < 15.
- ETZ: |β| < 0.264°.
- Control: one star per ETZ star, matched in G and BP−RP, from 0.8° < |β| < 3.0°.
- 664 stars were processed (329 ETZ, 335 control).

**Data.**
- TESS-SPOC FFI light curves (MAST HLSP), fetched by deterministic URL, streamed into memory and discarded. Sectors come
  from `tess-point` (MAST's catalogue API was hanging), with at most 3 released sectors per star.
- **1246 light curves:** 785 ETZ (307 stars), 461 control (199 stars).
- Availability differs: 93% of ETZ stars vs 59% of controls have TESS-SPOC light curves. ETZ stars appear over-represented
  in targeted lists, so rates are compared **per light curve**.

**Search** (`src/exp_d_dips.py`).
- PDCSAP flux, quality = 0, 1.5 d running-median detrend, 30 min bins.
- An event is ≥ 3 consecutive bins below −4σ (robust).
- Classes, in order:
  - *edge*: within 0.5 d of a gap or sector edge;
  - *systematic*: the same time, ±0.5 d, in ≥ 3 other stars in the sector;
  - *periodic*: repeats in the same star with similar depth and duration (eclipsing binaries, planets);
  - *shallow*: S/N < 7;
  - *aperiodic*: everything else.

**Validation.**
- One Boyajian-like skewed dip was injected per light curve (1246 in total; depth 0.2–20%, 0.5–4 d) and searched with
  identical code.
- **Recovery:** 85% at S/N 7–10, 86% at S/N 10–20, 89% at S/N 20–50, 91% above 50; 26% at S/N 3–5.
- **By depth:** 36% for < 0.5%, 65% for 0.5–1%, 78% for 1–2%, 86% for 2–5%, 94% for 5–10%, 89% for 10–30%.
- Losses at high S/N come from injections that land near gaps.

**Results.**

| | light curves | edge | systematic | periodic | shallow | **aperiodic** | aperiodic per LC |
|---|---|---|---|---|---|---|---|
| ETZ | 785 | 135 | 57 | 30 | 16 | **15** (14 stars) | 0.019 |
| control | 461 | 69 | 14 | 7 | 6 | **12** (10 stars) | 0.026 |

- **No ETZ excess.** 15 aperiodic events are observed where the control rate predicts 20.4.
- **No Boyajian-like events in the ETZ** (deep, long, asymmetric dips):
  - Every ETZ aperiodic event is short, 1.5–10 h. The longest lasts 0.44 d at 0.45% depth.
  - Most are on M dwarfs, where natural explanations are single eclipses of long-period binaries, single planet transits,
    or residual systematics on faint targets.
  - One star with two events, TIC 429604969 (EPIC 202081129), is a catalogued eclipsing binary (VSX type E).
  - Others are catalogued rotational variables (VSX ROT, NSV 3377).
- The two longest aperiodic events in the whole run are both in control stars and both on known variables: EPIC
  206133054 (VAR) and V0808 Tau (RS CVn).

**Verdict.**
- Null: ETZ stars do not show more aperiodic dimming than matched control stars, and no Boyajian-like event is seen.
- Limits:
  - at most 3 sectors per star (about 80 d);
  - FFI cadence, 30 min bins;
  - sensitive to ≳ 1–2% dips lasting ≳ 1.5 h;
  - 307 ETZ stars within 100 pc.
- Short, unexplained single dips are listed in `results/exp_d_aperiodic_stars.csv` for anyone wanting to check them
  against eclipsing-binary and TOI lists. None is a Boyajian-like event, and none is a strong anomaly.

Files: `results/exp_d_summary.json`, `results/exp_d_events.csv`, `results/exp_d_aperiodic_stars.csv`,
`results/exp_d/ledger.jsonl` (per-star records including injections).

---

## Experiment E: are Earth-Transit-Zone stars different? (2026-12-19, done: **null**)

**Question.** Stars in the ETZ could see Earth transit the Sun (Heller & Pudritz 2016; Kaltenegger & Faherty 2021). The ETZ is
a strip 0.528° wide around the ecliptic. Do its stars differ from other stars in any measured property? A brief literature
search found no formal ETZ-vs-control comparison.

**Samples** (`src/exp_e_etz.py`).
- **100 pc:** all 272 849 Gaia DR3 × AllWISE sources with parallax > 10 mas; 1229 in the ETZ.
- **200 pc extension:** adds every source with 5 < parallax ≤ 10 mas within |β| < 5°, streamed separately in 384 async jobs;
  9091 ETZ stars in total.
- No astrometric quality cuts are applied, so noise statistics are not censored.

**Properties (12).**
- Fraction with RUWE > 1.4.
- Fraction with ipd_frac_multi_peak > 2.
- Fraction with a Gaia non-single-star solution.
- Fraction Gaia-variable.
- Fraction with W3 χ > 3, and the median W3 χ (from Experiment A; 100 pc only).
- Fraction WISE-variable.
- Fraction known planet hosts (NASA archive, 5″).
- Medians of BP−RP, height above the main sequence, distance and tangential velocity.

**Nulls.**
- *Parallel strips (primary):* 16 strips of the same width at 0.53° < |β| < 4.8°. They share Gaia's ecliptic-latitude-dependent
  scanning law and the same Galactic-plane crossings, which makes them the fair control for instrument-driven metrics.
- *500 random great-circle strips* (100 pc only): fair for sky-isotropic properties, but not for Gaia-quality metrics.
- Look-elsewhere: 12 properties × 2 nulls = 24 tests, so the Bonferroni threshold is |z| ≈ 3.1.

**Power** (simulated ETZ samples of the real size, 80% detection at z > 3 against the parallel strips).

| ETZ enhancement detectable | 100 pc | 200 pc |
|---|---|---|
| RUWE > 1.4 fraction (~19%) | ×1.2 | ×1.2 |
| multi-peak fraction (~10%) | ×1.3 | ×1.2 |
| Gaia-variable fraction (~7%) | ×1.5 | ×1.5 |
| non-single-star fraction (~2–3%) | ×2.0 | ×1.3 |
| WISE-variable (~0.4%) | ×5 | ×2 |
| planet hosts (~0.1–0.4%) | ×5 | ×3 |

**Results.**
- **100 pc:**
  - The largest deviations against the parallel strips are:
    - multi-peak fraction lower in the ETZ (z = −2.64; 0.082 vs 0.100 ± 0.007);
    - median BP−RP redder (z = +2.15);
    - NSS fraction higher (z = +1.73);
    - RUWE > 1.4 fraction higher (z = +1.68).
  - Against random great circles, the smallest p is 0.02 (median W3 χ). All of these are below the trials threshold.
- **200 pc** (7× more ETZ stars):
  - Every property is within |z| < 1.5 of the parallel strips: RUWE +0.57, multi-peak −0.73, NSS +1.27, variable −0.49,
    WISE-var −1.48, planet host −0.86, BP−RP −0.99, ΔM_G +1.11, distance +0.38, v_tan +0.21.
  - **The 100 pc multi-peak deviation disappears**, as a chance fluctuation should.

**Verdict.**
- **Null.** ETZ stars are statistically indistinguishable from neighbouring ecliptic strips in astrometric noise,
  multiplicity flags, variability, mid-IR colour, planet-host rate, colour, luminosity, distance and kinematics.
- The test is sensitive to enhancements of ×1.2–1.5 in common properties and ×2–3 in rare ones.
- Limitation: a property shared by only a handful of ETZ stars cannot be tested this way. That is what Experiment D (light
  curves) and the candidate lists of A and F are for.

Files: `results/exp_e_summary.json`, `results/exp_e_ext_summary.json`, `results/exp_e_etz_stars.csv` (the 1229 ETZ stars
within 100 pc).

## Census: all near-Earth-asteroid pairs, short arcs included (2026-12-24, begun: stage 1–2)

C3 used only the 18 667 NEOs with arcs of at least 30 days. This census takes all 43 495 NEAs in the JPL SBDB
(2026-12-24), including single-night and few-day orbits, and asks of each close pair:
- Is the excess over chance real?
- Is the pair two bodies, or one body designated twice?
- Is it already published?
- Does it pass the clone close-approach test?

**Stage 1: orbit similarity vs node-randomised control** (`src/census_stage1.py`, `results/census/stage1_*`).
- Method:
  - Exact Southworth–Hawkins D_SH for every pair, after a KD-tree pre-filter.
  - σ_D propagated from each object's element uncertainties.
  - Difference in mean longitude Δλ at a common epoch, with its propagated uncertainty.
  - Control: 20 catalogues with every node Ω randomised.

| D_SH < | 0.002 | 0.005 | 0.01 | 0.02 | 0.03 |
|---|---|---|---|---|---|
| all pairs | 10 | 16 | 33 | 301 | 1791 |
| control mean (max) | 0.0 (0) | 0.35 (2) | 7.1 (11) | 197 (227) | 1386 (1437) |
| both arcs ≥ 30 d | 2 | 4 | 6 | 53 | 260 |
| control | 0.0 | 0.0 | 0.75 | 22 | 159 |
| at least one arc < 30 d | 8 | 12 | 27 | 248 | 1531 |
| control | 0.0 | 0.35 | 6.3 | 175 | 1226 |

- Below D = 0.01 the real catalogue has 33 pairs; the controls average 7 and never exceed 11. That is an excess of about 26.
- The excess persists to D = 0.03 (+400), where it is mostly short-arc pairs. Those are partly genuine families and
  partly survey-geometry selection, which node randomisation does not remove. The census therefore relies on the
  closest pairs plus individual dynamical tests, not on bulk counts.

**Stage 1b/1c: one body or two?** (`src/census_stage1b_identity.py`, `src/census_stage1c_recheck.py`, `results/census/stage1b_identity.csv`, `stage1c_recheck.csv`).
- Method: both objects' MPC astrometry merged under one designation and fitted as one object with Find_Orb, from
  two different starting orbits.
- Verdicts for the 33 pairs with D < 0.01:

| Pair | D_SH | arcs (d) | merged fit | verdict |
|---|---|---|---|---|
| 2026 SW11 = 2026 SA12 | 0.0001 | 1 / 1 | 48/48 used, 0.98″ / 0.86″ | **probably one object** (not identified at the MPC on 2026-12-24) |
| 2026 VO = 2026 VR1 | 0.0005 | 3 / 3 | 40/40 used, 0.59″ / 0.49″ | **probably one object** (not identified at the MPC) |
| 2017 RB15 = 2026 RG39? | 0.0005 | 10 / 9 | 58/62 used, 0.67″ / 0.74″ (alone: 0.39″ / 0.44″) | **possible identification** across 9 years |
| 2007 VE138 = 2026 VV15? | 0.0006 | 2 / 4 | 114/115 used, 1.17″ / 1.39″ (alone: 0.44″ / 0.74″) | **marginal**; 19-year gap; may need a non-gravitational term |
| all other 29 | | | one object's data rejected or > 1″ | two bodies |

- The possible identifications are unrelated to pairs. They are listed here because a pair search must remove them,
  and because they would be useful identifications for the MPC.
  - Not yet submitted: reporting to the MPC is an outward action, held for the author's approval.
  - Not on Skydex.

**Two bodies: cross-check against the literature.**

| Pair | D_SH | Δλ (°) | status |
|---|---|---|---|
| 2018 NC15 – 2026 LD1 | 0.0001 | 0.09 | **Two bodies.** 2026 LD1 lies ~1.2° (≈ 4300″) off 2018 NC15's multi-opposition orbit. Already claimed as a pair in 2026, per a Hacker News thread citing an online write-up; we did not read that write-up, and no journal paper was found. Not ours. |
| 2022 MY3 – 2022 OP8 | 0.0002 | 0.47 | Published: Liu et al. 2026 (ApJ 1007, 50), close approach ~100 yr ago |
| 2012 QG8 – 2024 GE1 | 0.0003 | 0.18 | Published young pair (our positive control) |
| 2019 PR2 – 2019 QR6 | 0.0003 | 0.05 | Published (Fatka et al. 2022; recalled, not re-checked) |
| 2017 SN16 – 2018 RY7 | 0.0022 | 2.5 | Published (Moskovitz et al. 2019, arXiv:1905.12058) |
| 2015 EE7 – 2015 FP124 | 0.0027 | 8.4 | Published (Moskovitz et al. 2019, arXiv:1905.12058) |
| 2005 TF – 2024 WS19 | 0.0042 | 30 | Published (Shober 2026) |
| 2011 GC – 2021 GC6 | 0.0073 | 12 | Our candidate (C3, C5, C7; on Skydex) |
| 2003 XE – 2023 YD2 | 0.0014 | 10.0 | Not found in a web or Skydex search: census candidate |
| 1999 AR7 – 2026 XE9 | 0.0016 | 80 | Not found: census candidate |
| 2013 QD11 – 2022 QD3 | 0.0072 | 24 | Not found: census candidate |
| 2003 EW59 – 2023 RP, 2024 AA6 – 2024 BE4, 2024 SO3 – 2026 FO1 | 0.0026–0.0089 | 0.1–153 | One member has no SBDB covariance (condition code 8–9), so these cannot be tested yet |

- The blind recovery of all six published pairs below D = 0.005 is the census's positive control. So is the
  recovery of the recent 2018 NC15 – 2026 LD1 report.

**Stage 2: clone close-approach test of the census candidates** (`src/census_stage2_clones.py`, the C5b method).

| Pair | role | arcs (d) | < 1e5 km | encounter epoch 5/50/95% (yr ago) |
|---|---|---|---|---|
| 2003 XE – 2023 YD2 | census candidate | 17 786 / 14 | 37% | 319 / 6193 / 17 811 |
| 1999 AR7 – 2026 XE9 | census candidate | 9759 / 12 | 41% | 1030 / 7112 / 18 386 |
| 2013 QD11 – 2022 QD3 | census candidate | 17 / 3358 | 5% | – |
| 2012 QG8 – 2024 GE1 | positive control | 4347 / 59 | 63% | 101 / 304 / 2627 |
| 2010 RB130 – 2014 SS1 | chance | 32 / 1018 | 4.5% | – |
| 2007 RS12 – 2019 LG5 | chance | 36 / 1070 | 6.5% | – |

- 2013 QD11 – 2022 QD3 is indistinguishable from chance.
- **Caveat: 2003 XE – 2023 YD2 and 1999 AR7 – 2026 XE9 each pair a long-arc body with a 12–14-day companion.** The
  companion's clone cloud spreads widely along the orbit, which may raise the encounter fraction by chance alone. Their
  encounter epochs are also broad and old (median 6–7 kyr), unlike the positive control's (0.3 kyr).
- Stage 2b therefore repeats the test on six random chance pairs with the same arc mix (8–22 d against > 2000 d).

**Stage 2b: short-arc chance controls** (`src/census_stage2b_shortarc_controls.py`, `results/census/stage2b_pair_convergence_yarko.json`).

| chance pair (D_SH 0.016–0.023) | arcs (d) | < 1e5 km |
|---|---|---|
| 2012 NP – 2019 PC2 | 7533 / 15 | 6% |
| 2013 XA22 – 2023 WE2 | 2369 / 11 | 2% |
| 1999 UR – 2020 TR5 | 4869 / 20 | 1% |
| 2012 DQ8 – 2019 DV | 5125 / 20 | **26%** (median epoch 8.7 kyr) |
| 2002 AV31 – 2025 YU7 | 8804 / 22 | 10% |
| 2021 PR16 – 2023 TP16 | 2601 / 8 | 5% |

- **The short-arc caveat is real.** With a short-arc member, chance pairs reach 1–26% (median 5.5%). The worst,
  2012 DQ8 – 2019 DV, shows the same broad, old encounter profile as the two census candidates.
- The two candidates (37% and 41%) beat all six short-arc controls, but not by a margin that six controls can make
  significant.
- What does favour them is their orbital similarity alone: D_SH = 0.0014 and 0.0016, with σ_D ≤ 0.0006. No
  node-randomised catalogue produced any pair below D = 0.002; the average was 0.0.
- **Census verdict so far:**
  - **2003 XE – 2023 YD2** and **1999 AR7 – 2026 XE9** are new, weak pair candidates. They are probably old (several
    kyr; Δλ = 10° and 80°).
  - 2023 YD2 and 2026 XE9 each have only a 12–14-day arc. Recovery or precovery astrometry of those two is the next test.
  - 2013 QD11 – 2022 QD3 is chance.
  - Within this census, no pair besides 2011 GC – 2021 GC6 behaves like the young positive control.

**Still to do (stages 3+).**
- Extend to D < 0.02 with a σ_D cut.
- Add the MPC's orbits for objects that lack an SBDB covariance.
- Run the clone test on every pair with D < 0.01 and σ_D < D/3.
- Add main-belt-crossing Mars-crosser pairs.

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
- Two flagged objects are not in the dark-comet lists or other sources we checked:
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

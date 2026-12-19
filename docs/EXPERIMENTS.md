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

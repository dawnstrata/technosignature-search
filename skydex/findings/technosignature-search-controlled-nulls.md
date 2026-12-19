---
id: technosignature-search-controlled-nulls
name: Seven controlled technosignature-style searches
batch_count: null
short_description: Seven searches for unnatural orbits, dust, dimming and stars; all came back natural
claim: Seven searches with controls and injection tests (exoplanet period ratios, asteroid non-gravitational accelerations,
  NEO pairs, Earth co-orbitals, WISE mid-IR excess within 100 pc, under-luminous stars, the Earth Transit Zone and TESS dips)
  find nothing beyond natural explanations. Each comes with a bounded sensitivity, and the follow-up list is natural-science
  targets only.
claim_type: null-result
kind: technosignature search
uat:
- Technosignatures
- Search for extraterrestrial intelligence
- Infrared excess
- Near-Earth objects
moving: false
discoverer: Craig R. Walton (@dawnstrata) with Claude Code (Anthropic)
discovered_date: '2026-12-19'
viewer: data-plot
identifiers:
- 2011 GC
- 2021 GC6
- 2016 TA56
- 2010 LU108
- Gaia DR3 5963381431304985344
- HD 154810
- Kepler-1987
summary_rows:
- label: 'A: WISE W3 excess, 100 pc'
  value: 34 at chi > 5 vs 8 at chi < -5
  dim: 18.82 expected from chance alignment; +50% excess recovered at 97%
- label: 'A: W4'
  value: 6 at chi > 5
  dim: '4 are known debris discs (Patel+14); 1 unexplained: HD 154810'
- label: 'D: TESS dips, ETZ vs control'
  value: 0.019 vs 0.026 aperiodic events per light curve
  dim: 785 + 461 light curves; injection recovery 85-91% at S/N > 7
- label: 'E: Earth Transit Zone, 200 pc'
  value: 9091 ETZ stars vs parallel strips
  dim: largest |z| = 1.48 across 12 properties
- label: 'B: period ratios'
  value: no pair exact to 1e-5; no harmonic systems
  dim: all near-exact pairs are known resonant chains
- label: 'C: small bodies'
  value: no hardware-like area-to-mass
  dim: 11/13 dark comets and 2/2 later-active asteroids recovered; 0/5 false alarms
viewer_data:
  plot:
    mode: scatter
    x_label: '|chi| threshold (W3 excess significance)'
    y_label: Stars beyond threshold
    series:
    - label: positive tail (excess)
      style: points
      color: '#b91c1c'
      points:
      - - 3
        - 90
      - - 4
        - 56
      - - 5
        - 34
      - - 6
        - 25
      - - 8
        - 10
      - - 10
        - 5
    - label: 'negative tail (deficit: noise control)'
      style: points
      color: '#64748b'
      points:
      - - 3
        - 153
      - - 4
        - 28
      - - 5
        - 8
      - - 6
        - 6
      - - 8
        - 3
      - - 10
        - 1
reproduce:
  command: see README in the repository; each experiment is one script in src/
  files:
  - path: findings/code/technosignature-search-controlled-nulls/skydex_followup_list.csv
    label: Ranked follow-up list with natural explanations
  - path: findings/code/technosignature-search-controlled-nulls/EXPERIMENTS.md
    label: 'Full log: method, controls, numbers and verdict for each experiment'
  - path: findings/code/technosignature-search-controlled-nulls/exp_a_candidates_simbad.csv
    label: Mid-IR excess candidates with SIMBAD identifications
  repo: https://github.com/dawnstrata/technosignature-search
  data_inputs: ESA Gaia DR3 TAP (by HEALPix range) x AllWISE best neighbour; IRSA; NASA Exoplanet Archive; JPL SBDB; MAST
    TESS-SPOC HLSP; VizieR
credit:
  observed_by: Gaia (ESA), WISE (NASA/JPL), TESS (NASA), Kepler/K2 and TESS planet hosts, Minor Planet Center observers
  measured_by: Craig R. Walton with Claude Code
  found_by: Craig R. Walton with Claude Code
data:
  survey: Gaia DR3; AllWISE; TESS-SPOC FFI; JPL SBDB; NASA Exoplanet Archive
  release: as of 2026-12-19
  usage_rules: Public archive data
known_check:
  date: '2026-12-19'
  sources:
  - SIMBAD (CfA mirror) for all 39 mid-IR and 9 under-luminous candidates
  - 'VizieR: VSX, NVSS, FIRST, Patel+14, SDSS'
  - skydex.org/llms.txt (every finding)
  - arXiv / ApJ for the NEO pairs and dark comets
  result: The dark-comet flags 2016 TA56 and 2010 LU108 are already on Skydex (credited); 2005 TF-2024 WS19 is published.
    8 of 39 mid-IR candidates returned no SIMBAD match, which may include mirror timeouts.
reported_to: not yet
---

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
The W3 excess counts (34 at chi > 5 against 8 at chi < -5 and 18.82 expected
from chance alignment) are explained by young stars, debris discs and plane confusion. The plot shows both tails.

Other results:
- **Small bodies:** no hardware-like area-to-mass ratio, including all 8 Earth-like-orbit NEOs with radial fits.
- **TESS dips:** no excess of aperiodic dips in the Earth Transit Zone.
- **ETZ star properties:** no property deviates (largest |z| = 1.48 at 200 pc).

The natural by-products are one new young NEO-pair candidate (2011 GC-2021 GC6, own entry), independent recoveries of two
dark-comet candidates already on Skydex, and an unexplained 22 µm excess on HD 154810 (F5/6V).

## Discussion
Sensitivity is bounded:
- **W3:** blind to excesses below about 20-50% of the photosphere.
- **TESS dips:** recovery is 85-91% only above S/N 7.
- **Earth Transit Zone:** 1229 stars within 100 pc and 9091 within 200 pc.

Raw downloads are left out (refetch scripts are in the repository). The next test for HD 154810 is archival
Spitzer/Herschel photometry to tell a debris disc from cirrus.

---
id: neo-pair-candidate-2011gc-2021gc6
name: 2011 GC
batch_count: null
short_description: Two small near-Earth asteroids on twin orbits that may have split from one body about 1,000 years ago
claim: Near-Earth asteroids 2011 GC and 2021 GC6 have Southworth-Hawkins D_SH = 0.0073; in a 20-kyr clone integration 37%
  of clone pairs pass within 1e5 km of each other (median epoch 1100 yr ago), like the published young pair 2012 QG8-2024
  GE1 (55%) and unlike chance pairs (4%, 2%). A young-pair candidate; both orbits are single-opposition.
claim_type: new discovery
kind: asteroid pair
uat:
- Near-Earth objects
- Asteroids
- Orbital evolution
- Asteroid dynamics
moving: true
discoverer: Craig R. Walton (@dawnstrata) with Claude Code (Anthropic)
discovered_date: '2026-12-19'
viewer: solar-orbit
images:
  cutout: null
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
identifiers:
- 2011 GC
- 2021 GC6
summary_rows:
- label: pair
  value: 2011 GC (H 22.0) + 2021 GC6 (H 23.61)
  dim: a 2.245/2.246 au, e 0.492/0.495, i 2.55/2.54 deg
- label: orbit similarity
  value: D_SH = 0.0073
  dim: 6 pairs at D < 0.01 among 18,667 NEAs vs 0.85 expected (node-randomised control)
- label: close approach
  value: 37% of 51 clone pairs within 1e5 km
  dim: 'median 1100 yr ago (5-95%: 110-6400 yr); positive control 55%, chance pairs 4%/2%'
- label: orbits
  value: 'single-opposition: arcs 81 d (2011) and 54 d (2021)'
  dim: JPL condition code 6/6; 13 deg apart in mean anomaly, >30 sigma, so two bodies
viewer_data:
  orbits:
  - a: 2.245341
    e: 0.492225
    i: 2.55
    node: 242.0429
    peri: 342.6198
    label: 2011 GC
  - a: 2.246427
    e: 0.494896
    i: 2.5412
    node: 242.0899
    peri: 342.1028
    label: 2021 GC6
reproduce:
  command: python3 findings/code/neo-pair-candidate-2011gc-2021gc6/exp_c5_pair_convergence.py 20000 50
  files:
  - path: findings/code/neo-pair-candidate-2011gc-2021gc6/exp_c5_pair_convergence.py
    label: 'Clone integration: Horizons states, SBDB covariances, close-approach and secular-angle tests'
  - path: findings/code/neo-pair-candidate-2011gc-2021gc6/exp_c5_pair_convergence.json
    label: Results for the candidate pairs, the positive control and the chance pairs
  - path: findings/code/neo-pair-candidate-2011gc-2021gc6/exp_c5_table.csv
    label: Summary table (one row per pair)
  - path: findings/code/neo-pair-candidate-2011gc-2021gc6/exp_c3_neo_pairs.csv
    label: All NEA pairs with D_SH < 0.05 from the C3 search
  repo: https://github.com/dawnstrata/technosignature-search
  data_inputs: JPL SBDB query API (all NEOs, elements + covariances); JPL Horizons barycentric vectors at JD 2461000.5
credit:
  observed_by: 'Minor Planet Center observers (2011 GC: 2011 Apr-Jun; 2021 GC6: 2021 Apr-Jun)'
  measured_by: JPL Solar System Dynamics (orbits); Craig R. Walton with Claude Code (pair search and integration)
  found_by: Craig R. Walton with Claude Code
data:
  survey: JPL Small-Body Database
  release: SBDB orbits as of 2026-12-19
  usage_rules: Public archive data
known_check:
  date: '2026-12-19'
  sources:
  - Liu et al. 2026, ApJ 1007, 50 (NEA pair candidates; pairs and abstract checked)
  - Shober 2026, ApJ 1000, 254 (Table 1, NEA pairs D_H < 0.005)
  - Fatka et al. 2025 / arXiv 2601.03990 (2021 PH27-2025 GN1, table of known NEA pairs)
  - Moskovitz et al. 2019 (NEA pairs)
  - web search by both designations
  - skydex.org/llms.txt (every finding)
  result: Neither designation found as a pair. Our search recovered the published pairs 2012 QG8-2024 GE1, 2019 PR2-2019 QR6,
    2017 SN16-2018 RY7 and 2005 TF-2024 WS19 blind.
reported_to: not yet
---

## Plain-language summary
Some asteroids come in pairs: two bodies on almost the same orbit around the Sun that were once one object, split apart by
sunlight spinning it up. We found that two small near-Earth asteroids, 2011 GC and 2021 GC6, follow near-identical orbits
and, run backwards in a computer, drift close to each other roughly a thousand years ago.

## Introduction
Only about ten near-Earth asteroid pairs are known, and young ones (under ~10 kyr) are rare probes of how small asteroids
break up. This pair came out of a search of all near-Earth asteroids for orbit clustering, run with a randomised control.

## Methods
We computed D_SH for all 18,667 near-Earth asteroids with arcs of at least 30 days; at D < 0.005 there are
4 real pairs against 0.1 expected from a node-randomised control, and the three tightest are published pairs, recovered blind. We then took
Horizons states at a common epoch for each body, drew 50 clones from its SBDB covariance, and integrated all of them back
20 kyr with the Sun and five planets. The test counts clone pairs that come within 1e5 km of each other. Controls are the
published young pair 2012 QG8-2024 GE1 and two similar-D_SH pairs from our own list.

## Results
| Pair | D_SH | clone pairs within 1e5 km | median epoch |
|---|---|---|---|
| 2011 GC - 2021 GC6 | 0.0073 | 37% | 1100 yr ago |
| 2012 QG8 - 2024 GE1 (published, control) | 0.0003 | 55% | 310 yr ago |
| 2005 TF - 2024 WS19 (published) | 0.0042 | 10% | 13,000 yr ago |
| 2020 VU4 - 2025 TR11 | 0.0074 | 6% | (not distinguished from chance) |
| two chance pairs (D_SH 0.011-0.012) | | 4%, 2% | |

2011 GC and 2021 GC6 behave like the known young pair. Their closest approaches cluster
110-6400 yr ago (5-95% of encountering clones). With H = 22.0 and 23.61, they are roughly 106-237 m
and 50-113 m across for albedos 0.05-0.25 (inferred, not measured).

## Discussion
Both orbits come from a single short apparition, with condition code 6. The ages are therefore indicative, and no clone
reaches the slow (<1 m/s, <1e4 km) separation expected at break-up; the positive control does so in only
2% of clones at this resolution. The integration uses a 1-day step and no
Yarkovsky drift. Secular-angle convergence alone did not separate real from chance pairs (one chance pair converged in
55% of clones), so that test is not used for the claim. The two are separate bodies, not an
unlinked single object: they sit 13 deg apart in mean anomaly, many times either orbit's uncertainty.
Recovery or precovery astrometry, especially for 2021 GC6, plus a rotation period or colour for both, is the decisive next
step; their next favourable apparition should be checked first. The weaker candidate 2020 VU4-2025 TR11 is left out.

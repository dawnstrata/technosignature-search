---
id: nea-designation-identifications-2026
name: Four proposed near-Earth asteroid identifications
batch_count: 4
short_description: Eight designations for tiny near-Earth asteroids seem to be only four objects, each designated twice
claim: Single-object orbit fits link 2026 SW11 = 2026 SA12 and 2026 VO = 2026 VR1 (all positions kept, 0.91" and 0.55"
  rms), probably 2017 RB15 = 2026 RG39 (58/62 kept, 0.72"), and weakly 2007 VE138 = 2026 VV15. These are candidate
  identifications, not yet reviewed by the MPC.
claim_type: link
kind: near-Earth asteroid identifications
uat:
- Near-Earth objects
- Astrometry
- Orbit determination
moving: true
discoverer: Craig R. Walton (@dawnstrata) with Claude Code (Anthropic)
discovered_date: '2026-12-24'
viewer: solar-orbit
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
coords:
  ra_deg: 18.882554
  dec_deg: 18.837331
  epoch_mjd: 61305.305428
identifiers:
- 2026 SW11
- 2026 SA12
- 2026 VO
- 2026 VR1
- 2017 RB15
- 2026 RG39
- 2007 VE138
- 2026 VV15
summary_rows:
- label: positions
  value: 265 MPC positions in 4 merged fits
  dim: all public MPC astrometry for the 8 designations
- label: strong
  value: 2026 SW11 = 2026 SA12; 2026 VO = 2026 VR1
  dim: all positions kept; merged rms 0.91" and 0.55", same as each designation alone; a 10" shift doubles it or more
- label: probable / weak
  value: 2017 RB15 = 2026 RG39 (9 yr); 2007 VE138 = 2026 VV15 (19 yr)
  dim: 0.72" rms, shift-sensitive / 1.31" rms, barely shift-sensitive
- label: MPC identifier service
  value: 8 separate primary designations on 2026-12-25
  dim: same query returns the known identification 2006 FR41 = (164489)
viewer_data:
  orbits:
  - a: 1.576473
    e: 0.360641
    i: 9.73085
    node: 358.7544
    peri: 4.8542
    label: 2026 SW11 = 2026 SA12
  - a: 0.878752
    e: 0.267295
    i: 7.85173
    node: 40.58543
    peri: 224.55239
    label: 2026 VO = 2026 VR1
  - a: 1.480094
    e: 0.324582
    i: 1.96767
    node: 173.32453
    peri: 207.86285
    label: 2017 RB15 = 2026 RG39
  - a: 1.360267
    e: 0.419656
    i: 19.35894
    node: 50.20956
    peri: 73.61078
    label: 2007 VE138 = 2026 VV15
reproduce:
  command: FIND_ORB=/path/to/find_orb/fo python3 findings/code/nea-designation-identifications-2026/census_stage1c_recheck.py
  files:
  - path: findings/code/nea-designation-identifications-2026/census_stage1.py
    label: 'Pair search: Southworth-Hawkins D for all 43,495 SBDB NEAs, node-randomised control'
  - path: findings/code/nea-designation-identifications-2026/stage1_pairs_D_lt_0.01.csv
    label: The 33 pairs with D_SH < 0.01 that were tested
  - path: findings/code/nea-designation-identifications-2026/census_stage1b_identity.py
    label: One-object Find_Orb fit of each pair's merged MPC astrometry (fetches from the MPC get-obs API)
  - path: findings/code/nea-designation-identifications-2026/stage1b_identity.csv
    label: Verdicts for all 33 pairs
  - path: findings/code/nea-designation-identifications-2026/census_stage1c_recheck.py
    label: Per-designation residuals of the merged fit, from two starting orbits
  - path: findings/code/nea-designation-identifications-2026/stage1c_recheck.csv
    label: Recheck results (closest 8 pairs)
  - path: findings/code/nea-designation-identifications-2026/census_stage1d_shift_test.py
    label: 'Sensitivity test: shift the second designation 10" in RA and refit'
  - path: findings/code/nea-designation-identifications-2026/stage1d_shift_test.csv
    label: Shift-test results
  - path: findings/code/nea-designation-identifications-2026/mpc_obs_2026SW11_2026SA12.obs80
    label: MPC 80-column astrometry used (2026 SW11 + 2026 SA12)
  - path: findings/code/nea-designation-identifications-2026/mpc_obs_2026VO_2026VR1.obs80
    label: MPC 80-column astrometry used (2026 VO + 2026 VR1)
  - path: findings/code/nea-designation-identifications-2026/mpc_obs_2017RB15_2026RG39.obs80
    label: MPC 80-column astrometry used (2017 RB15 + 2026 RG39)
  - path: findings/code/nea-designation-identifications-2026/mpc_obs_2007VE138_2026VV15.obs80
    label: MPC 80-column astrometry used (2007 VE138 + 2026 VV15)
  - path: findings/code/nea-designation-identifications-2026/linked_orbit_2026SW11_2026SA12.txt
    label: Find_Orb linked orbit, 2026 SW11 = 2026 SA12
  - path: findings/code/nea-designation-identifications-2026/linked_orbit_2026VO_2026VR1.txt
    label: Find_Orb linked orbit, 2026 VO = 2026 VR1
  - path: findings/code/nea-designation-identifications-2026/linked_orbit_2017RB15_2026RG39.txt
    label: Find_Orb linked orbit, 2017 RB15 = 2026 RG39
  - path: findings/code/nea-designation-identifications-2026/linked_orbit_2007VE138_2026VV15.txt
    label: Find_Orb linked orbit, 2007 VE138 = 2026 VV15
  repo: https://github.com/dawnstrata/technosignature-search
  data_inputs: JPL SBDB query API (all NEAs, elements and uncertainties, 2026-12-24); MPC get-obs API (OBS80) for each
    designation; Find_Orb (B. Gray, github.com/Bill-Gray/find_orb) with a DE440 ephemeris
credit:
  observed_by: Minor Planet Center observers (stations listed in the attached astrometry)
  measured_by: Minor Planet Center (astrometry archive); Craig R. Walton with Claude Code (linkage fits)
  found_by: Craig R. Walton with Claude Code
data:
  survey: Minor Planet Center observation archive; JPL Small-Body Database
  release: MPC astrometry and SBDB orbits as of 2026-12-24
  usage_rules: Public archive data
known_check:
  date: '2026-12-25'
  sources:
  - MPC query-identifier service for all 8 designations (control query 2006 FR41 correctly returns (164489))
  - JPL SBDB (all 8 listed as separate objects, 2026-12-24)
  - skydex.org/llms.txt (every finding)
  - web search by designation
  result: Eight separate primary designations with no secondary designations; no link found in these public records.
    Pending or unpublished identifications at the MPC cannot be excluded.
reported_to: not yet
---

## Plain-language summary
Asteroids sometimes get two names when separate observers report the same object without the link being noticed. Fitting
one orbit through both sets of observations shows that eight designations of tiny near-Earth asteroids (roughly 6-40 m
across) probably belong to only four objects.

## Introduction
These came out of a census of near-Earth asteroid pairs on near-identical orbits. Before calling two objects a genetic
pair, a search has to rule out one object that was designated twice. Four of the 33 closest pairs failed that test.

## Methods
For all 43,495 near-Earth asteroids in the JPL SBDB we computed the Southworth-Hawkins orbit-similarity D. For each pair
with D < 0.01 we merged both designations' MPC astrometry under one label. We then fitted it as one object with Find_Orb
(gravity only, DE440, default weighting and rejection), starting from two different initial orbits. As a sensitivity
test we shifted the second designation's positions by ±10" in RA and refitted; a real link should fit clearly worse.
Negative controls are the other 29 pairs, including the known distinct pairs 2012 QG8-2024 GE1 and 2019 PR2-2019 QR6
and the very close 2018 NC15-2026 LD1 (D = 8e-5). All 29 fail the one-object fit.

## Results
| Link | arcs | kept | merged rms (each alone) | merged rms, ±10" shift |
|---|---|---|---|---|
| 2026 SW11 = 2026 SA12 | 2026 Sep 22-23, same nights | 48/48 | 0.91" (0.91", 0.82") | 2.30", 2.23" |
| 2026 VO = 2026 VR1 | 2026 Nov 3-7 | 40/40 | 0.55" (0.56", 0.46") | 1.98", 1.80" |
| 2017 RB15 = 2026 RG39 | 2017 Sep + 2026 Sep | 58/62 | 0.72" (0.55", 0.62") | 2.06", 1.56" |
| 2007 VE138 = 2026 VV15 | 2007 Nov + 2026 Nov | 114/115 | 1.31" (0.62", 1.04") | 1.42", 1.06" |

For the first two links, the merged fit is as good as either designation fitted alone, so they are strong. The third spans nine years, almost exactly five revolutions of its 1.80-year orbit.
The fourth is weak: the shifted fits are not clearly worse, and its larger residuals cluster in a few stations.

## Discussion
The MPC decides identifications, and none of these has been submitted. Its DES-to-DES identification channel is the
formal route. For 2007 VE138 = 2026 VV15, a 19-year gap at H = 26 may need a Yarkovsky term, which two short arcs can't
constrain. A close physical pair, or systematic errors in single-night astrometry, could also mimic a link. An
independent MPC orbit fit is the decisive check.

# Literature check (2026-12-19, deliberately brief)

Purpose: avoid redoing or re-claiming published work. Each item is marked
**[confirmed]** (checked tonight against an abstract, arXiv page, or a search result quoting the paper)
or **[recalled]** (from memory, not re-checked tonight; treat with care).
This is not a review. No third-party text or figures are reproduced.

## Dyson-sphere / waste-heat searches (Gaia × 2MASS × WISE)
- **Project Hephaistos II** (Suazo et al. 2024, MNRAS 531, 695; arXiv:2405.02927) [confirmed]: about 5×10⁶ Gaia/2MASS/WISE
  sources screened, seven M-dwarf mid-IR-excess candidates reported.
- **Rebuttal: background contamination** (Ren, Garrett & Siemion 2024; arXiv:2405.14921) [confirmed]: three candidates have
  radio counterparts consistent with dust-obscured galaxies (hot DOGs) that fall in the WISE W3/W4 beams. A 2025 MNRAS
  follow-up imaged candidate G at high resolution [confirmed via news summary], and a 2026 archival-diagnostics preprint
  (arXiv:2607.03619) [confirmed via search snippet] reports contamination for several candidates, while D and I remain
  without obvious contamination.
- Earlier work: Ĝ (Wright et al. 2014–16, WISE galaxy-scale waste heat), Carrigan 2009 (IRAS Dyson spheres),
  Zackrisson et al. 2018 (Gaia parallax-luminosity anomalies) [recalled].
- **Lesson for this project:** in WISE W3/W4 the main false positive for a stellar mid-IR excess is chance alignment with a
  red background galaxy. So any IR-excess experiment here needs a positional (off-target) control that measures that rate
  directly. That is what Experiment A does.

## VASCO (vanishing and appearing sources)
- Villarroel et al. 2020 onward: POSS-I plate sources missing in modern surveys [recalled for the early papers].
- 2025 papers [confirmed via Stockholm University press release and news]: about 10⁵ transients on 1950s POSS-I plates.
  The reported findings are a deficit inside Earth's shadow, a correlation with nuclear-test dates and with UAP-report days, and
  arXiv:2603.20407 / 2604.00056 follow-ups [identifiers seen, contents not read].
  The interpretation (plate defects vs. glints vs. other causes) is contested. No independent replication was found in the brief search.
- Not attempted here: it needs digitised plate scans (large data volume).

## Boyajian's star and dip searches
- KIC 8462852 (Boyajian et al. 2016) [recalled]; chromatic dimming points to dust (Boyajian et al. 2018) [recalled].
- Unsupervised anomaly searches: Giles & Walkowicz 2019 (arXiv:1812.07156, Kepler); Crake & Martínez-Galarza 2023
  (arXiv:2301.10264, TESS SPOC 2018–2020, recovers Boyajian's star) [confirmed].
- TIC 400799224 (Powell et al. 2021): a variable, roughly 19.77 d periodic dipper found by ML in TESS [confirmed].
- Lesson: generic weirdness rankers exist. Experiment D therefore targets a defined subsample (the Earth Transit Zone vs a control strip) rather
  than re-running a generic anomaly ranker.

## Earth Transit Zone (ETZ)
- Heller & Pudritz 2016: ETZ is a 0.528°-wide strip around the ecliptic (restricted ≥10 h zone ≈ 0.262°) [confirmed].
- Kaltenegger & Pepper 2020 (arXiv:2010.09766): 1004 MS stars within 100 pc [confirmed].
- Kaltenegger & Faherty 2021 (Nature; arXiv:2107.07936): 2034 GCNS stars in the ETZ within ±5000 yr [confirmed].
  The paper notes that ETZ stars lie within the general GCNS CMD scatter: a qualitative comparison only.
- Breakthrough Listen MeerKAT target selection (Czech et al. 2021, arXiv:2103.16250) includes ETZ stars [confirmed].
- **Gap found:** the brief search turned up no formal ETZ-vs-control-strip comparison of stellar properties (astrometric
  noise, IR excess, variability). Experiment E fills that gap.

## Engineered orbital architectures
- Clement, Raymond, Veras & Kipping 2022 (MNRAS; arXiv:2204.14259) [confirmed]: integer-sequence resonant chains as SETI
  beacons. The paper is theoretical. It notes that natural resonant chains (TRAPPIST-1, Galilean moons) set the false-positive
  rate.
- "SETI in the spatio-temporal survey domain" (arXiv:1907.04443) [confirmed]: a Kepler/TESS search for unusually similar
  orbital periods. The most notable triplet was 2.4σ, i.e. not significant.
- Natural structure that any null model must keep [recalled]: the Kepler period-ratio pile-up just wide of 3:2 and 2:1
  (Lissauer et al. 2011; Fabrycky et al. 2014) and "peas in a pod" regular spacing (Weiss et al. 2018).
- **Gap:** no observational, look-elsewhere-corrected search for exact small-integer or sequence-coded period ratios across the
  whole archive was found. That is Experiment B.

## Solar-system artefact searches (SETA)
- Earth co-orbitals: at least about 21 known, all temporary [confirmed, arXiv:2604.13296 / 2601.08923 snippets]. Kamo'oalewa
  is probably lunar ejecta (arXiv:2405.20411) [confirmed]. Tianwen-2 is the sample-return target [confirmed].
- Benford 2019 "lurkers"; Freitas & Valdes 1980s searches of Earth–Moon Lagrange points [recalled, not re-checked].
- "Dark comets": NEOs with non-gravitational acceleration and no detected coma (Seligman et al. 2023 PNAS; 2024 follow-up)
  [recalled]. They are a natural validation set for Experiment C.

## 'Oumuamua and 3I/ATLAS
- 'Oumuamua: non-gravitational acceleration without detected coma (Micheli et al. 2018). The natural explanations are H₂
  outgassing (Bergner & Seligman 2023) and others; the light-sail proposal is Bialy & Loeb 2018 [recalled].
- 3I/ATLAS (2025): arXiv:2507.12213 (Hibberd, Crowl & Loeb, "is it alien technology?") [confirmed]; an upper limit on
  non-gravitational acceleration (arXiv:2509.21408) [confirmed]. The mainstream reading is a natural, outgassing comet
  [confirmed via news].
- Not attempted here: a single object, already heavily studied.

## Gaia astrometric anomalies
- RUWE as a companion flag; GaiaPMEX catalogue of 9698 planet-candidate hosts (arXiv:2409.16993) [confirmed].
- Gaia DR3 time-domain SETI ellipsoid work (arXiv:2308.00066) [confirmed].
- No dedicated "anomalous astrometry as technosignature" search was found in the brief check. Gaia DR4 (epoch astrometry) is
  **not public** as of 2026-12-19 [recalled: planned for Dec 2026; not checked tonight; this project uses DR3 only].

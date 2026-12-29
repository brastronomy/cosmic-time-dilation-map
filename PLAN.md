# Rules of the second study, written before the result

*December 29, 2026*

The second study asks the same question with almost twice as many supernovae: does time run slower on one side of the sky? These rules were written before looking at the answer. Nothing in them changes afterwards.

So far, every calculation used exchanged positions, simulated data, or numbers that do not depend on direction. The real positions are only used with `python ztf_map.py --unblind`, which has not been run.

## Data

| Set | Supernovae used | What it brings |
| --- | --- | --- |
| First study | 2,717 | many telescopes, large distances |
| [ZTF SN Ia DR2](https://www.aanda.org/articles/aa/abs/2025/02/aa50388-24/aa50388-24.html) | 2,595 | one telescope, whole northern sky |
| Together, repeated ones counted once | 5,310 | the main measurement |

- **Who enters:** ZTF supernovae with `lccoverage_flag = 1`, `fitquality_flag = 1` and `sn_type` other than `snia-pec`. Then the cuts of the first study: error of the duration below 12%, first point before day +3, last point after day +8, and removal of outliers beyond 3.5 sigma.
- **Origin of the files:** a [public copy](https://github.com/snai-analysis/ech0ez) kept by another group. It has not been compared with the [official server](https://ztfcosmo.in2p3.fr) yet.

## Method

1. Durations come from the same program as in the first study, with no change in the method.
2. In ZTF, two drifts are removed: with distance, ln(1+z), and with the dust of the Milky Way, E(B−V). Faint and fast explosions are lost far away and behind dust. The dust term was chosen before looking at any direction.
3. **Main measurement:** the dipole of both studies together. Each survey keeps its own average, as in the first study.
4. **Map:** ZTF only, 18 pieces of equal area north of declination −30°. Pieces with at least 20 supernovae count: there are 17. The unevenness is compared with 10,000 shuffles.

## Checks, all to be published whether they agree or not

- official ZTF stretch (x1) in place of our durations
- ZTF alone, and the first study alone
- no dust correction
- only sky with E(B−V) below 0.1
- mass of the host galaxy added to the corrections
- only supernovae of the normal type

## How the result will be judged

| Chance produces this difference or more | What will be written |
| --- | --- |
| 5% of the time or more | no difference found, with the new upper limit |
| between 0.3% and 5% | weak hint, not a discovery |
| less than 0.3% | signal to investigate, only if the three conditions below hold |

The three conditions: ZTF alone and the first study alone are compatible; the official stretch gives the same result; the dust correction does not change the conclusion.

The map counts as suspicious only if chance does the same or worse in less than 1% of the shuffles.

**Expected precision.** If time is equal everywhere, the typical limit is 1.15% (95% confidence), against 2.2% in the first study. The error along our own motion will be 0.26%, too large to see the expected 0.12%.

## Tests done before the result

| Test | Result | Expected |
| --- | --- | --- |
| Our ZTF durations against the official stretch | correlation 0.93 | close to 1 |
| False alarms in 1,000 scrambled skies | 4.7% below 5%, 1.1% below 1% | 5% and 1% |
| Six fake universes with equal time everywhere | no side stands out (lowest p = 0.15) | none |
| False delay of 1%, in two directions | 0.97% and 1.01% | 1% |
| False delay of 2%, in two directions | 1.96% and 2.02% | 2% |

## What was already known

The result of the first study had been seen: 1.1%, which chance produces 33% of the time. It is part of the main measurement, so only the new half is really blind. ZTF will not be used to measure the exponent *b*: its supernovae are too close, and the selection of bright explosions dominates.

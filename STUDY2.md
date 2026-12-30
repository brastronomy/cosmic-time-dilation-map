# Does time stretch equally across the whole sky? Second study, with ZTF

*By Renato Moura Cavalcanti da Silva · An amateur study · December 29, 2026 · [Rules published before the result](PLAN.md) · [First study](STUDY.md)*

> **Please read this first.** This is a learning project, not peer-reviewed research. It was developed with an AI assistant (Claude, by Anthropic), which proposed the question, wrote the code, ran the calculations and drafted the text.

With almost twice as many supernovae, no side of the sky showed slower time. If any side differs from the average, it is by less than 1.7%, with 95% confidence. In the first study, the limit was 2.2%.

## Contents

- [Understanding the study](#understanding-the-study) (no equations)
- [Result](#result)
- [1. What changed from the first study](#1-what-changed-from-the-first-study)
- [2. Calculations by hand](#2-calculations-by-hand)
- [3. Why distance and dust are taken away](#3-why-distance-and-dust-are-taken-away)
- [4. Is there a slower side? The main measurement](#4-is-there-a-slower-side-the-main-measurement)
- [5. The ZTF map](#5-the-ztf-map)
- [6. The promised checks](#6-the-promised-checks)
- [7. What is new and what may be wrong](#7-what-is-new-and-what-may-be-wrong)
- [8. The program](#8-the-program)
- [9. Conclusion](#9-conclusion)
- [References](#references)

## Understanding the study

This section explains the whole work without equations.

### What it is about

The Universe is growing, so we see everything that happens very far away in slow motion. The [first study](STUDY.md) asked whether this slowness is the same on every side of the sky. The answer was yes, within the precision that was possible.

This second study repeats the question with almost twice the data and with one more precaution: the rules were published **before** looking at the result.

### The idea

The clocks are still **type Ia supernovae**, stars that explode at almost the same pace. If one side of the sky had slower time, the explosions on that side would seem to last longer.

### The method

1. **Gather more explosions.** The ZTF telescope brought 2,595 new supernovae, spread over the whole northern sky.
2. **Write the rules.** Data, cuts, calculations and the decision criterion went online before the result.
3. **Test blind.** With the supernovae moved to random places, the program was tested without revealing the answer.
4. **Open the result.** Only then did the real positions enter the calculation.
5. **Check.** The measurement was repeated in several ways, all chosen beforehand.

### The results

**No side of the sky stood out.** The largest difference found was 0.95%. Chance produces something as strong or stronger 12% of the time, above the 5% threshold set in the rules.

**The limit became tighter.** The largest difference still possible fell from 2.2% to 1.7%.

**One telescope alone confirms it.** ZTF, without help from the others, also found no difference.

**The map deserves attention, but it is not suspicious.** Two neighboring pieces of sky look slower. By the rules, this still fits chance.

### Words used below

| Term | In plain words |
| --- | --- |
| Type Ia supernova | explosion of a dead star, used as a clock |
| ZTF | telescope in California that photographs the whole northern sky |
| Blind analysis | testing everything before seeing the answer |
| Redshift (*z*) | how much the light was stretched on its journey |
| Margin of error (±) | range that should hold the true value 2 times out of 3 |
| 95% limit | value that the real difference would exceed in only 5% of cases |

## Result

By the published rules, the conclusion is: **no difference found**.

| Measurement | First study | ZTF alone | Both together |
| --- | --- | --- | --- |
| Supernovae | 2,717 | 2,595 | 5,310 |
| Difference found | 1.1% | 0.9% | 0.95% |
| Chance does the same or more | 33% | 29% | 12% |
| Largest difference still possible | 2.2% | 1.8% | 1.7% |
| Difference in the direction we move | +0.04% ± 0.43% | +0.22% ± 0.33% | +0.17% ± 0.26% |

**How to read the "difference".** It is always relative to the average of the sky. A value of 0.95% means that one side is 0.95% slower than the average, and the opposite side is 0.95% faster. Between the two, the distance is twice that: 1.9%.

![Largest difference still possible: 2.2% in the first study, 1.8% in ZTF and 1.7% in both together](figures/limits.png)

Two supernovae were in both sets and were counted only once.

The last row looks for the effect of our own motion through space, which should be −0.12%. The measurement is +0.17% ± 0.26%. The margin of error is still twice the effect, so nothing can be said about it.

## 1. What changed from the first study

The first study had a weakness: it joined many telescopes, each looking at few places. ZTF solves part of this, because it is a single telescope that covers the whole northern sky.

On the map, the yellow dots are the supernovae of the first study, and the blue ones are from ZTF. The light band is the Milky Way, which hides what is behind it.

![Map of the sky with the 2,717 supernovae of the first study and the 2,595 of ZTF](figures/twice.png)

| | First study | Second study |
| --- | --- | --- |
| Supernovae | 2,717 | 5,310 |
| Observing projects | more than ten | the same ones and ZTF |
| Rules published beforehand | no | yes |
| Limit found | 2.2% | 1.7% |

**The new data.** The ZTF catalog, published in 2025, has 3,628 supernovae [1]. After following the quality marks of the ZTF team and removing the strange types, 2,628 remained. The cuts of the first study reduced this number to 2,595.

**The rules.** They are in [PLAN.md](PLAN.md), which went online on December 29, 2026, at 23:09 UTC. The result was opened right after, with the same program that was already published. The [version from before the result](https://github.com/brastronomy/cosmic-time-dilation-map/blob/37deca8/PLAN.md) is kept in the history of the repository.

## 2. Calculations by hand

**Calculation 1: how precise is ZTF?** The duration varies by 9.4% from one supernova to another, and the measurement error is 2.5%:

1. Both together: √(9.4² + 2.5²) = 9.7%.
2. The average of many is more precise. The error falls with the square root of the number.
3. With 2,595 supernovae: 9.7 ÷ √2,595 = **0.19%**.

This is the precision of the average of the whole sky. Comparing one side with the other is harder, so the error in the table is 0.33%.

**Calculation 2: how much did the limit improve?** It went from 2.23% to 1.66%:

1. 1.66 ÷ 2.23 = 0.74.
2. The limit became **26% tighter**.

**Calculation 3: what is 1.66% in practice?** In an explosion of 40 days, 40 × 0.0166 = 0.66 days. On the slowest side, it would last at most **16 hours longer** than the average.

**Calculation 4: how many supernovae are missing to see our own motion?** The effect is 0.123%, and the error has to be three times smaller:

1. Error needed: 0.123 ÷ 3 = 0.041%.
2. Error today: 0.26%.
3. We need to improve by 0.26 ÷ 0.041 = 6.3 times.
4. The number grows with the square: 6.3² × 5,310 ≈ **210,000 supernovae**.

## 3. Why distance and dust are taken away

A telescope does not see every explosion. Far away, it only sees the brightest ones. And the brightest supernovae are also the ones that last longer.

The chart shows the effect in ZTF. The most distant explosions last about 7% longer, on average, than the nearest ones, even after taking away the stretching of time:

![Average duration of the ZTF supernovae by distance, in our measurement and in the official one](figures/brightness.png)

This is not time passing differently. It is the choice of the explosions. The official ZTF measurement, made by another team with another program, shows the same pattern.

**Dust does something similar.** Behind the dust of the Milky Way, faint explosions disappear, and the average becomes longer. Because the dust is not spread evenly, it could fake a slower side. The program takes both effects away.

**An explanation that gained strength.** In the first study, time seemed to stretch 5% beyond the prediction. The suspect was exactly this effect of the bright explosions. ZTF shows that it exists and is large.

## 4. Is there a slower side? The main measurement

No. The side that stood out most is 0.95% slower than the average of the sky, and this does not pass the criterion set beforehand.

**The decision.** The published program calculated that chance produces a difference as strong or stronger 12% of the time. The rule required less than 5% to speak of a hint.

The chart shows 1,000 skies scrambled at random. The dark bars are those with a stronger difference than ours:

![The difference found among 1,000 skies scrambled at random](figures/chance.png)

In these skies the count gave 13%, very close to the 12% of the formula.

**A flaw in the rule that has to be told.** The text of the rules said "chance produces this difference or more", but it did not explain how to compare two differences. There are two ways:

| How to compare | Chance does the same or more |
| --- | --- |
| By strength: the size divided by the precision | 12% |
| By size alone | 4.7% |

The first is the one in the program that was published and tested beforehand, so it decides. It is also the fairer one. The difference points to a side of the sky with almost no supernovae, where large errors are common.

By the second, the result would be a "weak hint". Both numbers are here so that each reader can judge.

**Where it points.** The slower side would be that of the constellation Carina, in the southern sky. ZTF cannot see that region. Only 6 of the 5,310 supernovae are within 30 degrees of it.

## 5. The ZTF map

The northern sky was divided into pieces of equal area, and 17 of them have at least 20 supernovae. The number shows how much slower (+) or faster (−) than the average its explosions look, in percent.

![ZTF map with 17 pieces of sky of equal area](figures/ztf_map.png)

**What draws attention.** Two neighboring pieces, at the bottom of the map, show +3.2% and +2.6%. They are also among those with the fewest supernovae: 65 and 74. The fewer the explosions, the larger the error, which there exceeds 1%.

**Is it chance?** The program drew 10,000 maps at random. Chance made a map as uneven or worse in 4.5% of them:

![The unevenness of the ZTF map among 10,000 random maps](figures/map_luck.png)

By the rule, the map would be suspicious only below 1%. It passes, but not by much.

**What was checked afterwards.** With the official ZTF durations, the two pieces fall to +2.4% and +2.1%, and chance does the same or worse in 7.5% of the draws. This was calculated after opening the result and does not change the decision.

Both pieces are at the edge of what ZTF can see, low above the horizon. There the telescope sees less well and may lose more faint explosions. This is a hypothesis, and it was not tested.

## 6. The promised checks

None of the repetitions found a slower side. All of them were in the list published before the result:

| Check | Supernovae | Difference | Chance does the same or more | Limit |
| --- | --- | --- | --- | --- |
| ZTF alone | 2,595 | 0.86% | 29% | 1.8% |
| First study alone | 2,717 | 1.13% | 33% | 2.2% |
| Official ZTF durations | 2,598 | 0.49% | 56% | 1.4% |
| No dust correction | 2,595 | 0.73% | 29% | 1.6% |
| Only sky with little dust | 2,241 | 0.84% | 26% | 1.8% |
| Size of the galaxy taken away | 2,595 | 0.70% | 59% | 1.7% |
| Only the most common type | 1,943 | 0.65% | 54% | 1.7% |

**The tests made beforehand.** With scrambled positions, the program gave false alarms at the right rate. Six simulated universes, with equal time everywhere, showed no special side. False delays of 1% and 2% were found with an error smaller than 0.05 points.

## 7. What is new and what may be wrong

What is new is the limit of 1.7%, obtained with rules published beforehand. As far as I searched, it is the tightest one taken from real supernovae. An expert still has to confirm that the measurement is new.

**Weak points:**

- **The southern sky is almost empty.** The side that looks slower is exactly where data are missing.
- **The limit was looser than expected.** Before the result, the forecast was 1.15% if there were no difference. It came out as 1.66%, because the measured difference was larger than the typical one.
- **The rule had an ambiguity,** explained in section 4.
- **Half of it was not blind.** The result of the first study was already known and is part of the main measurement.
- **The ZTF file is a copy.** It came from the repository of another group [2] and has not been compared with the original yet.
- **Nobody reviewed it.** This is an amateur study.

**The test that can help.** The TITAN project promises thousands of supernovae in the southern sky as well [4]. The data are not out yet. With both sides of the sky measured, the difference should shrink if it was chance, or become clearer if it is real.

## 8. The program

| File | What it does |
| --- | --- |
| [`measure_ztf.py`](measure_ztf.py) | downloads the ZTF light curves and measures the duration of each explosion |
| [`check_ztf.py`](check_ztf.py) | the blind tests made before the result |
| [`ztf_map.py`](ztf_map.py) | the main measurement; add `--unblind` to use the real positions |
| [`ztf_after.py`](ztf_after.py) | the calculations made after the result |
| [`make_figures_ztf.py`](make_figures_ztf.py) | draws the charts |

## 9. Conclusion

**Distant time still looks the same on every side.** Now we know this more precisely: if any side departs from the average, it is by less than 1.7%.

### The sealed envelope

Imagine a contest in which the judge writes the criteria, locks them in an envelope, and only then reads the essays. Nobody can say that the rules were changed to favor someone.

That is what this study did. The rules went online first, and the result was opened later. When a detail of the rules turned out to be unclear, this was told, with both numbers.

### Questions anyone would ask

| Question | Answer |
| --- | --- |
| Did we discover a slower side of the sky? | No. What appeared fits chance. |
| Then why are there colored pieces on the map? | Because every measurement has an error. Even a random map has patches. |
| Was the study in vain? | No. It made the limit a quarter tighter and confirmed the first one with another telescope. |
| Why not use more telescopes? | The largest new sets have not been released to everyone yet. |
| What is missing? | Supernovae in the southern sky, where there are almost no data. |

### What the study teaches

- **Agreeing on the rules beforehand protects us from ourselves.** It is easy to see what we want to see.
- **More data do not always bring a prettier answer.** The limit improved less than forecast, and that is information too.
- **A mistake that is told is worth more than a hidden one.** The reader can judge.

**To tell someone in one minute:** we used 5,310 exploding stars as clocks to find out whether time passes equally in every direction of the Universe. We published the rules before seeing the answer. No side stood out, and any difference has to be smaller than 1.7%.

## References

1. Rigault, M. et al. (2025). *ZTF SN Ia DR2: Overview*. Astronomy & Astrophysics 694, A1. [Article](https://www.aanda.org/articles/aa/abs/2025/02/aa50388-24/aa50388-24.html)
2. Public copy of the ZTF files, kept by another group. [snai-analysis/ech0ez](https://github.com/snai-analysis/ech0ez)
3. Oayda, O. T. and Lewis, G. F. (2023). *Testing the cosmological principle: on the time dilation of distant sources*. MNRAS 523, 667. [arXiv:2305.06771](https://arxiv.org/abs/2305.06771). The proposal to look for this difference, with simulated data.
4. TITAN project. [Data release 1](https://titan-snia.github.io/dr1.html), not available yet on December 29, 2026.
5. The other 2,717 supernovae: see the references of the [first study](STUDY.md#references).

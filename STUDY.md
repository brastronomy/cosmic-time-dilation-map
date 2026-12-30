# Does time stretch equally in every direction of the sky?

*By Renato Moura Cavalcanti da Silva · An amateur study · December 29, 2026 · [Code and data](README.md)*

> **Please read this first.** This is a learning project, not peer-reviewed research. The study was developed with an AI assistant (Claude, by Anthropic), which proposed the question, wrote the code, ran the calculations and drafted the text. The claim that this measurement is new rests on a short search, explained in section 6.

Yes, as far as today's data can tell. This study measured how long 2,717 exploding stars lasted and compared the pace of time in 15 directions of the sky. If one side has slower time, the difference is smaller than 2.2%, with 95% confidence.

A [second study](STUDY2.md), with 5,310 supernovae, repeated the question and lowered this limit to 1.7%.

The question was proposed in 2023 by two astronomers, with simulated data [1]. I found no publication that answered it with real supernovae.

## Contents

- [Understanding the study](#understanding-the-study) (no equations)
- [Result](#result)
- [1. Why time stretches](#1-why-time-stretches)
- [2. Calculations by hand](#2-calculations-by-hand)
- [3. The real data](#3-the-real-data)
- [4. How each duration was measured](#4-how-each-duration-was-measured)
- [5. The map: time in each direction](#5-the-map-time-in-each-direction)
- [6. What is new, what is not, and what may be wrong](#6-what-is-new-what-is-not-and-what-may-be-wrong)
- [7. The program](#7-the-program)
- [8. Conclusion](#8-conclusion)
- [References](#references)

## Understanding the study

This section explains the whole work without equations. The calculations and the data come later.

### What it is about

Time does not pass equally for everyone. The theory of relativity says that the pace of clocks depends on speed and on gravity. This is called **time dilation**.

There is a giant version of this effect. The Universe is expanding, and everything that happens very far away reaches us in slow motion. An explosion that took one month there may seem to take two months here.

![The same explosion at three distances, frame by frame: the farther it is, the more slowly it brightens and fades](figures/film.png)

The frames above use real data. Each row is the average of hundreds of explosions of the same type, and the percentage is the brightness relative to the maximum. On day +20, the nearby ones have already fallen to 22%. The most distant ones are still at 56%.

This effect has been measured many times. This study asks something else: is the slow motion **the same on every side** of the sky?

### The idea

To measure time far away, we need a clock that exists there. Nature offers one: the **type Ia supernova**, the explosion of a dead star. They all brighten and fade at almost the same pace.

If one of them takes longer to fade, there are two possible reasons. Either it is slightly different from the others, or time was stretched on the way. With thousands of explosions, the individual differences cancel out in the average, and the stretching remains.

### The method

1. **Gather the explosions.** These are public light curves, collected by more than ten observing projects.
2. **Measure the duration of each one.** The program stretches a typical curve until it fits the data. It does not know that distant explosions should look slower.
3. **Take away the distance.** The color of the light tells how much the Universe has stretched. The program compares this with the stretching of time.
4. **Divide the sky.** Each telescope looks at several places. The program compares these places with each other.
5. **Set traps.** A false delay is put on one side of the sky on purpose, to see whether the program notices.

### The results

**Distant time is in slow motion.** In explosions whose light left 7 billion years ago, everything takes 1.8 times longer.

**The pace is the same in the 15 directions.** The differences that appear are as large as chance produces.

**The method works.** When a false delay of 2% was put on one side of the sky, the program found 2.1%.

**The next step needs more precision.** Our motion through space should create a difference of 0.12%. Seeing it would take about 300,000 supernovae.

### Words used below

| Term | In plain words |
| --- | --- |
| Type Ia supernova | explosion of a dead star, used as a clock |
| Light curve | the chart of the brightness over the days |
| Redshift (*z*) | how much the light was stretched; *z* = 1 means that it doubled |
| Exponent *b* | 1 if time stretches with the light, 0 if it does not stretch |
| Dipole | one side of the sky different from the opposite side |
| Margin of error (±) | range that should hold the true value 2 times out of 3 |

## Result

No direction stands out beyond what chance explains:

| Question | This study | What the theory predicts |
| --- | --- | --- |
| Does time stretch with the light? | *b* = 1.05 ± 0.02 | 1 |
| Are the 15 directions equal? | differences from −2.2% to +2.2%; chance does the same or worse in 16% of the shuffles | equal |
| Is one side of the sky slower? | 1.1%; chance produces this or more 33% of the time | no |
| What is the largest possible difference? | 2.2% (95% confidence) | 0.12%, from our own motion |
| And in the direction in which we move? | +0.04% ± 0.43% | −0.12% |

The value of *b* came out 5% above the prediction. The likely cause is in the sample and not in time itself: section 4 explains.

## 1. Why time stretches

In the expanding Universe, the light that travels to us is stretched, and the time between one signal and the next is stretched with it.

**The stretching of light.** Astronomers measure how much the color of the light changed on the way and call this measurement *z*. If *z* = 0.5, the wave arrived 50% longer:

```math
1 + z = \frac{\lambda_{\mathrm{received}}}{\lambda_{\mathrm{emitted}}}
```

**The stretching of time.** Think of each crest of the wave as the tick of a clock. If the crests arrive further apart, any other event also arrives more spread out. The prediction has no number to adjust:

```math
T_{\mathrm{seen}} = T_{\mathrm{own}} \times (1 + z)
```

An explosion that lasts 40 days where it happened seems to last 60 days if *z* = 0.5.

The drawing is to scale for the light that left 7 billion years ago. The crests of the wave and the ticks of the clock move apart in the same proportion:

![The light wave and the ticks of a clock, stretched 1.78 times on the way to us](figures/waves.png)

**How to test it.** The program replaces the prediction with a more open version, with an exponent *b*:

```math
T_{\mathrm{seen}} = T_{\mathrm{own}} \times (1 + z)^b
```

If *b* = 1, time stretches with the light. If *b* = 0, time does not stretch, and the change of color would have another cause.

**And the direction?** If one side of the sky had slower time, the duration would gain one more term. *D* measures the size of the effect, and α is the angle between the direction observed and the slowest side:

```math
\ln\frac{T_{\mathrm{seen}}}{1+z} = \ln T_{\mathrm{own}} + D\cos\alpha
```

The theory predicts *D* = 0, with one small exception. The Solar System moves at 369.82 km/s relative to the oldest light in the Universe [3]. In the direction we are heading, distant clocks seem slightly faster. The effect is our speed divided by the speed of light:

```math
D_{\mathrm{our\ motion}} = \frac{v}{c} = \frac{369.82}{299792} = 0.00123 = 0.123\%
```

## 2. Calculations by hand

Four calculations redo the core of the study without the program.

**Calculation 1: does time stretch with the light?** The numbers come from the average curves of section 4. The width is the time that the explosion stays above half of its maximum brightness:

1. Nearby: 21.3 days, with 1 + *z* = 1.022.
2. Far: 38.0 days, with 1 + *z* = 1.775.
3. Time stretched 38.0 ÷ 21.3 = **1.78 times**.
4. Light stretched 1.775 ÷ 1.022 = **1.74 times**.

The two differ by 3%.

**Calculation 2: how precise is one direction?** Supernovae are not identical. The duration varies by 7.1% from one to another, and the measurement error is 5.2%:

1. Both together: √(7.1² + 5.2²) = 8.8%.
2. The average of many is more precise. The error falls with the square root of the number.
3. The most observed direction has 650 supernovae: 8.8 ÷ √650 = **0.35%**. The program gives 0.34%.

**Calculation 3: what is a difference of 2.2%?** It is the largest unevenness that this study still allows. In an explosion of 40 days, 40 × 0.022 = **0.9 days**, less than one day.

**Calculation 4: how many supernovae are missing?** Our own motion creates an unevenness of 0.123%. To see it safely, the error must be three times smaller:

1. Error needed: 0.123 ÷ 3 = 0.041%.
2. Error today, with 2,717 supernovae: 0.43%.
3. We need to improve by 0.43 ÷ 0.041 = 10.5 times.
4. Because the error falls with the square root, the number grows by 10.5² = 110 times: 110 × 2,717 ≈ **300,000 supernovae**.

## 3. The real data

All the measurements are public and come from two official collections: Pantheon+ [4] and the Dark Energy Survey [5]. Only explosions that the teams themselves accepted in their studies were used.

| Project | Telescope | Supernovae used | *z* |
| --- | --- | --- | --- |
| Dark Energy Survey (DES) | Blanco, 4 m, Chile | 1,481 | 0.07 to 1.15 |
| Sloan (SDSS) | Sloan, 2.5 m, United States | 302 | 0.04 to 0.38 |
| Pan-STARRS (PS1) | Pan-STARRS1, 1.8 m, Hawaii | 255 | 0.02 to 0.62 |
| SNLS | CFHT, 3.6 m, Hawaii | 159 | 0.25 to 0.80 |
| Hubble | NASA and ESA space telescope | 20 | up to 1.91 |
| Nearby explosions | several, including NASA's Swift satellite | 500 | up to 0.1 |

The light of the most distant one left 10 billion years ago.

**The selection.** There were 3,098 accepted light curves, and the program measured 3,081. After removing imprecise and repeated measurements, 2,722 remained. Five cases far from the pattern were also removed.

**What each group does.** The first four are deep surveys: each one observed several points of the sky with the same telescope. They allow a fair comparison between directions. The nearby explosions cover almost the whole sky and help to look for a slower side.

## 4. How each duration was measured

The program takes the light curve of a typical supernova and stretches it in time until it covers the measurements. The amount of stretching is the duration *T*.

**The program does not know the answer.** It knows how far each explosion is only to correct the color. The stretching of time is left free, from half to four times the normal pace.

The chart shows the average of the real measurements, without any correction in time. The three curves show the same kind of explosion at three distances:

![Average brightness of nearby and distant explosions: the distant ones last longer](figures/same_explosion.png)

**From near to far.** Each blue dot below is a supernova, and each black dot is an average. If time did not stretch, all of them would be around the dashed line:

![Duration of the 2,717 supernovae against the stretching of light: the averages follow the theory](figures/stretch.png)

**The exponent.** Comparing each deep survey only with itself, *b* = 1.053 ± 0.016. The Dark Energy Survey team, using another method on its 1,504 supernovae, found 1.003 ± 0.005, with another 0.010 of systematic uncertainty [2].

**Why was mine higher?** I investigated three possible causes:

- **A flaw in the program: ruled out.** In eight fake universes, created with *b* = 1, it found 1.004 on average.
- **A flaw in my measurement: unlikely.** The official stretch values published by the two teams give the same excess in the same calculation: 1.051 ± 0.016.
- **The choice of the explosions: the most likely cause.** At great distances, only the brightest ones are seen, and the brightest ones last longer. Stars far away were also younger. Both effects imitate a little extra stretching.

This excess does not affect the map. The program takes away the drift with distance from each telescope before comparing the directions.

**A Universe without stretching?** The program also received two fake universes in which time does not stretch. It found *b* = 0.04 ± 0.03, as it should. The real data give 1.05. The hypothesis that time does not stretch is ruled out.

## 5. The map: time in each direction

On the map, each circle is a place in the sky. The number shows how much slower (+) or faster (−) than the average its explosions look, in percent.

![Map of the sky with the 15 directions and the 2,717 supernovae](figures/sky_map.png)

The yellow dots are the 2,717 supernovae. The light band is the Milky Way, which blocks the view and leaves a gap in the map. Two of the circles were moved slightly so that they do not overlap.

**The fair comparison.** Each telescope reaches a different distance and chooses explosions in its own way. So the program only compares places observed by the **same telescope**. Then it joins the results of telescopes that looked at the same place.

**Are the differences real?** The chart shows the 15 directions with their margins of error. On the left are the position in the sky (right ascension and declination) and the number of supernovae.

![Time stretch in the 15 directions, with margins of error](figures/by_direction.png)

Nine of the 15 bars touch zero, and ten would be expected if chance were the only cause. For a stricter calculation, the program shuffled the supernovae between the places 2,000 times. The shuffled map was as uneven as the true one, or more, in **16%** of the shuffles. Only below 5% would it be worth being suspicious.

![The unevenness of our map among 2,000 maps made by chance](figures/luck.png)

The dark bars are the shuffles in which chance created an unevenness equal to ours or larger.

**Is there a slower side?** The program looked for the side that stands out most from the average of the sky. It found 1.1%, and chance produces this or more 33% of the time. The largest value that still fits the data is **2.2%**, with 95% confidence. These numbers are relative to the average: if one side is 1.1% slower, the opposite side is 1.1% faster.

**Would the program notice?** To find out, a false delay was put into the real curves, larger on one side of the sky and smaller on the other. The program received the altered data and redid everything from the start.

![Delay put in on purpose against the delay found by the program](figures/trap.png)

It found the right value in all four attempts. So an unevenness of 2% would not have gone unnoticed.

**What if the choices were different?** The conclusion holds:

| Change | Supernovae | Largest possible difference | Chance does the same or worse |
| --- | --- | --- | --- |
| Main analysis | 2,717 | 2.2% | 33% |
| Deep surveys only | 2,197 | 1.9% | 74% |
| Most precise measurements only | 1,846 | 2.1% | 72% |
| Blue light only | 2,280 | 2.4% | 25% |
| Green and red light only | 2,160 | 2.3% | 45% |
| Large galaxies only | 1,687 | 2.5% | 75% |
| Small galaxies only | 1,030 | 2.6% | 38% |
| First 25 days only | 2,595 | 1.9% | 50% |

## 6. What is new, what is not, and what may be wrong

The novelty is small and specific: a limit, taken from real data, on the difference in the pace of time between the sides of the sky.

| Part of the study | Is it new? | Who did it before |
| --- | --- | --- |
| Distant explosions look slower | no | White et al. (2024) [2], with 1,504 supernovae |
| The idea of comparing directions | no | Oayda and Lewis (2023) [1], with simulated data |
| The answer with real supernovae | I found no other | none found |
| The map of the 15 directions | I found no other | none found |

**How I searched.** I searched the web in December 2026 and read the titles of the [eight papers that cite the 2023 proposal](https://inspirehep.net/api/literature?q=refersto:recid:2658976&fields=titles,arxiv_eprints,earliest_date&size=25), according to the INSPIRE database. No title is about this measurement. This does not prove that it does not exist. An expert has to check before anything is sent to a journal.

**What the next step needs.** The test that matters most to astronomers is to see the effect of our own motion, of 0.12%. The authors of the proposal judged it probably not feasible with current data [1]. The calculation in this study agrees: it would take about 300,000 supernovae.

The Vera Rubin telescope, in Chile, is expected to multiply the number of known supernovae by 100 [6]. This is almost exactly what is missing.

![Precision of the method as the number of supernovae grows](figures/future.png)

**Weak points of the study:**

- **The sky was not covered evenly.** Six out of ten supernovae used are in four directions. There are large areas without a deep survey.
- **The average of each telescope was taken away.** An unevenness that matched the difference between telescopes would stay hidden.
- **The own duration of each explosion varies.** If one place has, by luck, more slow explosions, the map shows this as slower time.
- **The samples were chosen by other teams.** They only accept explosions with a normal shape, which removes the most extreme cases.
- **Nobody reviewed it.** This is an amateur study, and a mistake may have passed the checks.

## 7. The program

Five files do all the work. The [README](README.md) explains how to run them.

| File | What it does |
| --- | --- |
| [`measure_durations.py`](measure_durations.py) | downloads the light curves and measures the duration of each explosion |
| [`time_map.py`](time_map.py) | compares the directions and looks for a slower side |
| [`check_method.py`](check_method.py) | creates fake universes and sets the traps |
| [`variations.py`](variations.py) | repeats everything with other choices |
| [`make_figures.py`](make_figures.py) | draws the charts |

## 8. Conclusion

**Distant time runs in slow motion, and the slowness is the same on every side that we can measure.** If any side departs from the average of the sky, it is by less than 2.2%.

### The same song in 15 rooms

Imagine the same song playing in 15 rooms of a building. All the rooms are far away, and in all of them the song arrives slower. You walk from door to door with a stopwatch, to find out whether one is more delayed than the others.

This study did that with the sky. The song is the explosion, which always lasts almost the same. The stopwatch is the light curve. At every door the delay was the same, within the precision of the stopwatch.

### Questions anyone would ask

| Question | Answer |
| --- | --- |
| Do people there live in slow motion? | No. For anyone there, everything is normal. The slowness is in what reaches us. |
| And how do they see us? | In slow motion too. The effect works both ways. |
| Is this the same as what happens near a black hole? | It belongs to the same family. There the cause is gravity. Here it is the expansion of the Universe. |
| What would change if one side were different? | A basic idea of cosmology would fall: that the Universe is the same in all directions. |
| Did we discover something? | We measured a limit that we did not find published. It confirms what was expected and does not change the theory. |
| Why 2.2% and not zero? | Because no measurement proves zero. It only says how far we can see. |

### What the study teaches

- **The Universe offers clocks.** A star that explodes in the same way everywhere lets us compare time in places that we will never visit.
- **Finding no difference is also a result.** Now there is a number: less than 2.2%.
- **Old data can answer a new question.** All the measurements were already public. What was missing was to look at them by direction.
- **Being suspicious is worth more than calculating.** A good part of the work was setting traps for the program itself.

**To tell someone in one minute:** the Universe is growing, so we see everything that happens very far away in slow motion. We used 2,717 exploding stars as clocks and asked whether this slowness changes with the side we look at. It does not, at least as far as we can see: the difference is smaller than 2.2%.

## References

1. Oayda, O. T. and Lewis, G. F. (2023). *Testing the cosmological principle: on the time dilation of distant sources*. MNRAS 523, 667. [arXiv:2305.06771](https://arxiv.org/abs/2305.06771)
2. White, R. M. T. et al. (2024). *The Dark Energy Survey Supernova Program: Slow supernovae show cosmological time dilation out to z ∼ 1*. MNRAS 533, 3365. [arXiv:2406.05050](https://arxiv.org/abs/2406.05050)
3. Planck Collaboration (2020). *Planck 2018 results. I*. [Table 3](https://www.aanda.org/articles/aa/full_html/2020/09/aa33880-18/T3.html)
4. Pantheon+ and SH0ES teams. [Data release](https://github.com/PantheonPlusSH0ES/DataRelease): light curves, filters and the typical supernova (SALT2).
5. Dark Energy Survey. [Five years of supernovae](https://github.com/des-science/DES-SN5YR): light curves and catalog.
6. Rubin Observatory forecast of type Ia supernovae (2024). [Astronomy & Astrophysics 686, A11](https://www.aanda.org/articles/aa/abs/2024/06/aa49012-23/aa49012-23.html)

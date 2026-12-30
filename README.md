# Does time stretch equally in every direction of the sky?

A learning project about time dilation. It uses 5,310 exploding stars as clocks and compares the pace of time in different directions of the sky, with public data.

![Map of the sky with the supernovae of the two studies](figures/twice.png)

**The answer: yes, as far as today's data can tell.** If any side of the sky differs from the average, it is by less than 1.7% (95% confidence). The question was proposed in 2023 with simulated data. I found no earlier answer with real supernovae.

There are two studies. Both start with a section without equations:

- **[First study](STUDY.md)** ([PDF](study.pdf), [PDF in Portuguese](O%20tempo%20se%20estica%20igual%20em%20todas%20as%20dire%C3%A7%C3%B5es%20do%20c%C3%A9u.pdf)): 2,717 supernovae from many telescopes, 15 directions.
- **[Second study](STUDY2.md)** ([PDF](study2.pdf), [PDF in Portuguese](O%20tempo%20se%20estica%20igual%20em%20todo%20o%20c%C3%A9u%20-%20segundo%20estudo.pdf)): 2,595 supernovae from one telescope (ZTF) added. It is finished: the [rules](PLAN.md) were published before the result ([frozen copy](https://github.com/brastronomy/cosmic-time-dilation-map/blob/37deca8/PLAN.md)), and the result is in the study.

## Before you rely on this

- **This is an amateur study** by Renato Moura Cavalcanti da Silva, not peer-reviewed research.
- **The claim of novelty is weak evidence.** It rests on a short web search and on the titles of the eight papers that cite the 2023 proposal. If you know an earlier measurement, please open an issue.
- **The idea is not mine.** It comes from [Oayda and Lewis (2023)](https://arxiv.org/abs/2305.06771).
- **It was developed with an AI assistant** (Claude, by Anthropic), which proposed the question, wrote the code, ran the calculations and drafted the text.

## Results

| Question | First study | Both together | Theory |
| --- | --- | --- | --- |
| Does time stretch with the light? (exponent *b*) | 1.05 ± 0.02 | not measured again | 1 |
| Is one side of the sky slower? | 1.1%; chance does this or more 33% of the time | 0.95%; 12% of the time | no |
| Largest possible difference (95%) | 2.2% | 1.7% | 0.12%, from our own motion |

The differences are relative to the average of the sky.

The [first study](STUDY.md#4-how-each-duration-was-measured) explains why *b* came out slightly above 1.

## What is here

| File | What it is |
| --- | --- |
| [`STUDY.md`](STUDY.md), [`study.pdf`](study.pdf) | first study: theory, calculations, data, results and conclusion |
| [`STUDY2.md`](STUDY2.md), [`study2.pdf`](study2.pdf) | second study, with ZTF |
| [`PLAN.md`](PLAN.md) | rules of the second study, written before the result |
| [`measure_durations.py`](measure_durations.py) | downloads the light curves and measures how long each explosion lasted |
| [`time_map.py`](time_map.py) | compares the directions and looks for a slower side |
| [`check_method.py`](check_method.py) | tests the method with fake universes and false delays |
| [`variations.py`](variations.py) | repeats everything with other choices |
| [`make_figures.py`](make_figures.py) | draws all the charts, in English or Portuguese |
| [`measure_ztf.py`](measure_ztf.py) | second study: measures the ZTF supernovae |
| [`check_ztf.py`](check_ztf.py) | second study: blind tests |
| [`ztf_map.py`](ztf_map.py) | second study: main measurement |
| [`ztf_after.py`](ztf_after.py) | second study: calculations made after the result |
| [`make_figures_ztf.py`](make_figures_ztf.py) | second study: charts |
| [`results/`](results) | the measured durations and the numbers behind the charts |
| [`figures/`](figures) | the charts |

## How to run it

You need Python 3.10 or newer. The measured durations are already in `results/`, so these commands work without any download of data:

```
pip install -r requirements.txt
python time_map.py
python ztf_map.py --unblind
python make_figures_ztf.py
```

To redo everything from the raw measurements, you also need [Git](https://git-scm.com):

| Command | What it does | Time on 2 cores |
| --- | --- | --- |
| `python measure_durations.py` | downloads about 200 MB and measures every explosion | 2 minutes |
| `python time_map.py` | map of the sky and slower side | a few seconds |
| `python check_method.py` | fake universes and false delays | 20 minutes |
| `python variations.py` | other choices of data and method | 4 minutes |
| `python make_figures.py` | charts (add `--lang pt` for Portuguese) | under 1 minute |
| `python measure_ztf.py` | downloads the ZTF data and measures every explosion | 1 minute, plus the download |
| `python check_ztf.py` | blind tests of the second study | 10 minutes |
| `python ztf_map.py --unblind` | main measurement of the second study | a few seconds |
| `python ztf_after.py` | calculations made after the result | 1 minute |
| `python make_figures_ztf.py` | charts of the second study (also `--lang pt`) | a few seconds |

## Data and credits

The data belong to the teams that measured them. If you use them, cite the original papers.

| Data | Where it comes from |
| --- | --- |
| Light curves, filters and typical supernova | [Pantheon+ and SH0ES](https://github.com/PantheonPlusSH0ES/DataRelease) |
| Light curves and catalog | [Dark Energy Survey, five years of supernovae](https://github.com/des-science/DES-SN5YR) |
| ZTF light curves and catalog | [ZTF SN Ia DR2](https://www.aanda.org/articles/aa/abs/2025/02/aa50388-24/aa50388-24.html), Rigault et al. (2025), read from a [public copy](https://github.com/snai-analysis/ech0ez) |
| Our motion through space | [Planck 2018](https://www.aanda.org/articles/aa/full_html/2020/09/aa33880-18/T3.html), ESA |

## License

The code is under the [MIT License](LICENSE). The text and figures are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

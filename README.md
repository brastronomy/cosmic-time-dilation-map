# Does time stretch equally in every direction of the sky?

A learning project about time dilation. It uses 2,717 exploding stars as clocks and compares the pace of time in 15 directions of the sky, with public data.

![Map of the sky with the 15 directions and the 2,717 supernovae](figures/sky_map.png)

**The answer: yes, as far as today's data can tell.** If one side of the sky has slower time, the difference is smaller than 2.2% (95% confidence). The question was proposed in 2023 with simulated data. I found no earlier answer with real supernovae.

**[Read the full study](STUDY.md)** ([PDF](study.pdf)). It starts with a section without equations.

## Before you rely on this

- **This is an amateur study**, not peer-reviewed research.
- **The claim of novelty is weak evidence.** It rests on a short web search and on the titles of the eight papers that cite the 2023 proposal. If you know an earlier measurement, please open an issue.
- **The idea is not mine.** It comes from [Oayda and Lewis (2023)](https://arxiv.org/abs/2305.06771).
- **It was developed with an AI assistant** (Claude, by Anthropic), which proposed the question, wrote the code, ran the calculations and drafted the text.

## Results

| Question | This study | Theory |
| --- | --- | --- |
| Does time stretch with the light? (exponent *b*) | 1.05 ± 0.02 | 1 |
| Is one side of the sky slower? | 1.1%; chance does this or more 33% of the time | no |
| Largest possible difference (95%) | 2.2% | 0.12%, from our own motion |

The [study](STUDY.md#4-how-each-duration-was-measured) explains why *b* came out slightly above 1.

## What is here

| File | What it is |
| --- | --- |
| [`STUDY.md`](STUDY.md), [`study.pdf`](study.pdf) | the full study: theory, calculations, data, results and conclusion |
| [`measure_durations.py`](measure_durations.py) | downloads the light curves and measures how long each explosion lasted |
| [`time_map.py`](time_map.py) | compares the directions and looks for a slower side |
| [`check_method.py`](check_method.py) | tests the method with fake universes and false delays |
| [`variations.py`](variations.py) | repeats everything with other choices |
| [`make_figures.py`](make_figures.py) | draws all the charts, in English or Portuguese |
| [`results/`](results) | the measured durations and the numbers behind the charts |
| [`figures/`](figures) | the charts |

## How to run it

You need Python 3.10 or newer. The measured durations are already in `results/`, so these two commands work without any download of data:

```
pip install -r requirements.txt
python time_map.py
python make_figures.py
```

To redo everything from the raw measurements, you also need [Git](https://git-scm.com):

| Command | What it does | Time on 2 cores |
| --- | --- | --- |
| `python measure_durations.py` | downloads about 200 MB and measures every explosion | 2 minutes |
| `python time_map.py` | map of the sky and slower side | a few seconds |
| `python check_method.py` | fake universes and false delays | 20 minutes |
| `python variations.py` | other choices of data and method | 4 minutes |
| `python make_figures.py` | charts (add `--lang pt` for Portuguese) | under 1 minute |

## Data and credits

The data belong to the teams that measured them. If you use them, cite the original papers.

| Data | Where it comes from |
| --- | --- |
| Light curves, filters and typical supernova | [Pantheon+ and SH0ES](https://github.com/PantheonPlusSH0ES/DataRelease) |
| Light curves and catalog | [Dark Energy Survey, five years of supernovae](https://github.com/des-science/DES-SN5YR) |
| Our motion through space | [Planck 2018](https://www.aanda.org/articles/aa/full_html/2020/09/aa33880-18/T3.html), ESA |

## License

The code is under the [MIT License](LICENSE). The text and figures are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

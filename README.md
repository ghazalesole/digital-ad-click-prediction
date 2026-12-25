# Digital Advertising Click Prediction

**Ghazale Soleimani** · Purdue University · QM 571 Data Mining · Fall 2026

**[Explore the interactive chart](https://ghazalesole.github.io/digital-ad-click-prediction/)** · [Model comparisons](analysis/methods.md) · [Python baseline](analysis/baseline.py) · [Aggregate data](results/deciles.csv)

**My role on a three-person team.** I built and evaluated logistic regression, CatBoost and LightGBM models. Reducing LightGBM’s maximum leaf count from 31 to 4 raised its mean cross-validation ROC-AUC from **0.7748 to 0.7922**. Our team’s early three-model ensemble scored **0.83251** on Kaggle’s public leaderboard. We used a different blend for the final submission.

## How many clicks fell in the top 10% of ranked impressions?

This follow-up analysis uses a reconstructed logistic regression baseline to rank 12,000 validation impressions. The top 1,200 contained **84 of 162 observed clicks (51.9%)**. Their click-through rate was **7.00%**, compared with 1.35% overall.

![Cumulative gains for the logistic regression baseline. The top 10% contained 51.9% of clicks and the top 30% contained 75.9%.](assets/click-ranking.svg)

**The trade-off.** Expanding from the top 10% to the top 30% would have included 39 more observed clicks across 2,400 additional impressions. Those extra impressions had a 1.63% click rate. To decide whether to expand, compare the cost of those impressions with the value of the extra conversions they generate.

I would test the ranking against the current targeting policy at equal spend, with cost per conversion as the primary metric. These historical results alone cannot establish incremental clicks, conversions or revenue.

## Team competition results

The training data contained 809 clicks in 60,000 impressions. Predicting “no click” every time would have achieved 98.65% accuracy and missed all 809 clicks. ROC-AUC measures how well a model ranks clicked impressions above unclicked ones.

| Team entry | Evaluation | ROC-AUC |
|---|---|---:|
| Earlier three-model blend of CatBoost, logistic regression and LightGBM | Public Kaggle leaderboard | **0.83251** |
| Final primary blend of five models | Out-of-fold predictions from repeated five-fold cross-validation | **0.7982** |

The scores come from different evaluation samples. Their difference cannot tell us which model would perform better on new traffic. The private leaderboard score is unavailable.

[See the model weights, validation design and evaluation details](analysis/methods.md)

## Reproduce the ranking analysis

With Python 3.10 or newer, run these commands from the project root. The public analysis needs only the standard library and the ten aggregate rows included here.

```sh
python analysis/click_metrics.py
python analysis/chart.py
python -m unittest discover -s tests
```

The [interactive chart](docs/index.html) also runs offline in a browser. The [optional training instructions](analysis/methods.md#rebuild-the-baseline) require an authorized copy of the original training data. The competition data, submission files and team slides are excluded.

# Model choices and evaluation

[Project overview](../README.md) · [Ranking analysis](click_metrics.py) · [Validation counts](../results/deciles.csv)

## Choosing a model with 809 clicks

Only 1.35% of the 60,000 training impressions received a click. The competition supplied another 20,000 unlabeled impressions for scoring. The team compared candidate models on common splits so that a change in the sample would not determine the winner.

A useful result came from reducing tree complexity. In the LightGBM experiment, mean cross-validation ROC-AUC rose from 0.7748 at 31 leaves to 0.7922 at four leaves. With so few positives, smaller trees were worth testing before adding more features. This was a result for this dataset.

| Maximum leaves | 31 | 15 | 7 | 4 |
|---|---:|---:|---:|---:|
| Cross-validation ROC-AUC | 0.7748 | 0.7846 | 0.7887 | 0.7922 |

## Keeping the scores separate

- **Early public submission.** A blend of 37.5% CatBoost, 37.5% logistic regression with context interactions and 25% LightGBM scored 0.83251 on the public leaderboard.
- **Final primary submission.** The team combined XGBoost, LightGBM, CatBoost and two logistic regressions, one with splines and one with context interactions. Each contributed 20%. The final presentation reports 0.7982 out-of-fold ROC-AUC from repeated stratified five-fold cross-validation.
- **Comparison.** The team also submitted a regularized XGBoost alternative with a validation ROC-AUC of 0.7972. The gap of 0.0010 was small relative to the variation across splits. Neither validation score establishes a private leaderboard rank.

The team competition report records the early public score. The final presentation records the model comparisons and the two final entries. The code here reproduces the logistic regression baseline described below. It does not train the competition blends.

## What the ranking figure measures

The baseline uses an 80/20 stratified split with seed 42. The training partition has 48,000 impressions and 647 clicks. The validation partition has 12,000 impressions and 162 clicks. The original model development also used this split, so it provides a development check. A fresh sample would be needed for an independent estimate.

The [reconstruction](baseline.py) preserves the distinction between blanks and the five fields where −1 means unavailable. It fits median imputation, missingness indicators, scaling and categorical encoding on the training partition. The L2-regularized logistic regression uses C = 1.0. The reconstructed validation ROC-AUC of **0.794627** matches the early baseline in the team report.

The follow-up analysis sorts the validation impressions by decreasing predicted click probability and divides them into ten equal groups. Ties retain input order. The public file contains only rank group, impression count and click count. It supports the following calculations at each decile boundary.

| Metric | Definition | Top 10% example |
|---|---|---:|
| Click capture | Selected clicks divided by all validation clicks | 84 / 162 = 51.9% |
| Click-through rate | Selected clicks divided by selected impressions | 84 / 1,200 = 7.00% |
| Lift over the average | Selected click rate divided by the overall click rate | 7.00% / 1.35% = 5.19× |

A random selection of 1,200 impressions would contain 16.2 clicks on average. The chart connects cumulative totals at each decile boundary. Individual ranks within a decile are unavailable in the public file, so these counts cannot reproduce the exact ROC-AUC.

The 10% cutoff illustrates a capacity constraint. It was not optimized for profit. Click propensity can reflect users who would already have engaged. A production test would need features available before the impression, a later validation period and a randomized comparison against current targeting.

## Rebuild the baseline

The optional training script was tested with Python 3.12. Use a virtual environment and keep the labeled CSV outside this repository.

```sh
python -m pip install -r requirements.txt
python analysis/baseline.py /path/to/QM571_Train.csv
python analysis/click_metrics.py build/deciles.csv
```

The script prints the validation ROC-AUC and average precision, then writes ten aggregate rows to `build/deciles.csv`. Compare those rows with `results/deciles.csv`. Original competition materials and row-level predictions stay private.

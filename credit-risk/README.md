# Credit risk · ranking rare outcomes

[Training pipeline](train.py) · [Original scores](scores.csv) · [Rerun with threshold metrics](rerun.csv)

Of 45,985 IDs in the credit history, 667 reached a delinquency code of 2 or higher. Joining those labels to the application table left **616 positives among 36,457 rows (1.69%)**. Predicting the majority class for every row would yield 98.31% accuracy and miss every positive.

![Original average precision by model](precision.svg)

## How the comparison works

The pipeline takes the worst observed status per ID, removes the ID from the features and reserves a stratified 25% holdout. Imputation, scaling, encoding and optional SMOTE are fitted within training. The notebook calls average precision PR-AUC. The table uses AP to distinguish it from trapezoidal integration.

| Model | Original ROC-AUC | Original AP | Rerun ROC-AUC | Rerun AP |
|---|---:|---:|---:|---:|
| Random forest | 0.801399 | 0.162676 | 0.801399 | 0.162676 |
| XGBoost | 0.709411 | 0.134906 | 0.715580 | 0.138799 |
| Logistic + SMOTE | 0.553436 | 0.036366 | 0.553003 | 0.036059 |
| Weighted logistic | 0.558067 | 0.030933 | 0.558067 | 0.030933 |

Random forest leads on both ranking metrics. At 0.5 its rerun precision is 19.7% and recall is 37.0%. A threshold for a real review queue would require separate validation. The split is by row and does not test future cohorts. The source of the two small rerun differences is unresolved.

## Run from this directory

Use Python 3.12. Place the Credit Card Approval Prediction files `application_record.csv` and `credit_record.csv` under `data/`. The script adapts my original notebook to relative paths and two training workers.

```bash
python -m pip install -r requirements.txt
python train.py
```

Without raw data, run `python compare.py` for the saved rankings. [Separate synthetic experiment](experiment.py) explores a 100-review budget with generated data.

## Research
Ruiqing Zheng. *Predicting Bad Credit Card Applicants via Delinquency-Based Label Construction and Imbalance-Aware Learning*. Accepted at the 2026 International Conference on Digital Finance and Economic Sciences (DFES 2026).

# Which model identifies rare credit risk best?

## Reproducible demo · synthetic data

[Training code](experiment.py) · [Console output](results.txt)

With 100 reviews available, which ranking catches the most positives? This separate experiment creates 12,000 artificial records and holds out 3,000 before fitting. The test split contains 60 positives. Weighted logistic regression beats ordinary logistic regression on ROC-AUC (0.921 vs 0.910), yet catches only 25 positives against 36 at this budget. Random forest catches 56. Average precision (AP) summarises the precision-recall curve across thresholds.

![Precision and recall at a fixed review budget](benchmark.svg)

These figures belong only to the synthetic example. The research results below come from a different dataset.

## Original study

I joined application and credit histories and used delinquency records to label 667 of 36,457 applicants as high risk. A classifier that always predicted the majority class would have achieved 98.17% accuracy while missing every high-risk case.

## Held-out results

| Model | ROC-AUC | PR-AUC |
|---|---:|---:|
| Logistic regression | 0.558 | 0.031 |
| Logistic regression with SMOTE | 0.553 | 0.036 |
| Random forest | 0.801 | 0.163 |

I applied SMOTE only to the training data. Random forest ranked highest on both measures. A deployment decision would also require a threshold based on the cost of missed cases and false alarms.

Run `python3 compare.py` from this directory to compare the recorded scores. This small reporting utility uses Python's standard library and reads the historical results from [scores.csv](scores.csv). The original training pipeline is outside this showcase.

## Research
Ruiqing Zheng. *Predicting Bad Credit Card Applicants via Delinquency-Based Label Construction and Imbalance-Aware Learning*. Accepted at the 2026 International Conference on Digital Finance and Economic Sciences (DFES 2026).

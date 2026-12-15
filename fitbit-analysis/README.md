# Fitbit · can daily totals be trusted?

[Analysis code](activity.py) · [Aggregate checks](coverage.csv)

My individual DATA3406 analysis compared daily step totals with minute observations. The two files contain 940 daily rows and 21,645 hourly rows with 60 minute columns each. The follow-up audit covers 33 participants across 956 distinct participant-date pairs present in either file.

![Agreement and missing coverage](coverage.svg)

**143 fully observed days disagree.** Even 24 complete hours do not guarantee the minute counts sum to the recorded daily total. I keep mismatches separate from missing coverage. I use only complete, agreeing days for within-day profiles. This selection can bias estimates if missingness varies with activity.

The initial group question concerned pet ownership. These checks establish data quality and cannot establish an effect of owning a pet.

## Reproduce

From this directory, put `dailySteps_merged.csv` and `minuteStepsWide_merged.csv` from the April–May 2016 Fitbit export in `data/`. The index selects one participant from the sorted common IDs. The final reconciliation checks all participants.

```bash
python -m pip install -r ../requirements.txt
python activity.py --participant 0
```

Four personal plots stay local. Only aggregate counts are published. The script was adapted from my second individual checkpoint, with participant selection and a cohort summary added for this portfolio.

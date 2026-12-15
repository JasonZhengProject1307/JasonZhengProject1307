# Kidney transplant rejection · checking the prediction display

Our capstone compared random forest, SVM and KNN across biopsy and peripheral blood gene expression datasets. I helped align model outputs with an R Shiny interface. One integration risk was showing a valid prediction against the wrong sample or model.

## Reconstructed interface check

[Validation code](check_display.py) · [Synthetic model output](reference.csv) · [Reordered display](display.csv)

The original Shiny application and final training scripts were unavailable. This new Python example isolates one integration problem using entirely fictional values. It contains no clinical predictions or patient records.

```bash
python check_display.py reference.csv display.csv
```

The check joins on sample and model, permits rounding to three decimal places and flags missing or unexpected keys. Duplicate rows and out-of-range probabilities fail validation. The example passes even though the rows have moved. Change one displayed probability by 0.01 to see a mismatch and a nonzero exit code.

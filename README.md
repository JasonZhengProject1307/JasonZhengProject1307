# Ruiqing Zheng

Computational Data Science at the University of Sydney · Sydney, Australia

I work on software and data analysis. I am interested in how data quality affects the decisions people make with a model, a map or a dashboard.

## Selected projects

| Project | Finding | Code |
|---|---|---|
| [Credit risk](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/credit-risk) | Among 36,457 applications, only 1.69% met the risk definition. Random forest achieved 0.801 ROC-AUC and 0.163 average precision. | [Train four models](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/credit-risk/train.py) |
| [SafeWalk](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/safewalk) | Our team combined 13 spatial layers into time-dependent street scores and received the Best Creative Award. | [Score a street](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/safewalk/score.py) |
| [Fitbit](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/fitbit-analysis) | Across 33 participants, 143 days had complete minute data that disagreed with the daily totals. | [Reconcile records](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/fitbit-analysis/activity.py) |

## Systems and integration

- [TCP data server](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/tcp-data-server) · Extract a population series with Bash and awk, then check binary transport over a local socket.
- [VSC assembler](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/vsc-assembler) · Encode instructions and preserve the previous binary if validation fails.
- [Kidney transplant capstone](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/kidney-transplant) · Reconstructed check for mismatches between model outputs and a display.

## Try the projects

Python 3.12, Bash and awk. The following examples run without external datasets.

```bash
git clone https://github.com/JasonZhengProject1307/JasonZhengProject1307.git
cd JasonZhengProject1307
python safewalk/night.py
python credit-risk/compare.py
python tcp-data-server/preview.py
python -m unittest -v test_portfolio
```

[Additional tests](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/test_demos.py) run with `python -m pip install -r requirements.txt` followed by `python -m unittest discover`. Run `python charts.py` to regenerate the three project charts. Data-dependent analyses have separate instructions in their folders.

The portfolio includes adapted project code, team contributions and separately labelled demonstrations. I used AI assistance to prepare the public extracts, examples, tests and documentation. Personal records, course materials and private datasets stay out of the repository.

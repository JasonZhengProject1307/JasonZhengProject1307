# Ruiqing Zheng
Software engineering and data analytics · Sydney, Australia

I study Computational Data Science in the Bachelor of Advanced Computing at the University of Sydney. I build data services and mobile applications, and I study how model evaluation changes when the outcomes we care about are rare.

### Explore the code

Three standalone demos built with AI assistance for this portfolio. They use synthetic data or a saved chart and are separate from the original submissions.

| Python demo | What to look for |
|---|---|
| [Train three classifiers](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/credit-risk/experiment.py) | Why a higher ROC-AUC can mean fewer hits in 100 reviews. [View chart](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/credit-risk/benchmark.svg) |
| [Compare walking routes](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/safewalk/routes.py) | How a 90 m detour becomes preferable after dark on a fictional map. |
| [Transfer a PNG over TCP](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/tcp-data-server/preview.py) | How a client distinguishes a complete image from a truncated response. |

<details>
<summary>Run locally with Python 3.12</summary>

```bash
git clone https://github.com/JasonZhengProject1307/JasonZhengProject1307.git
cd JasonZhengProject1307
python safewalk/routes.py --hour 12
python safewalk/routes.py --hour 21
python tcp-data-server/preview.py
python -m pip install -r requirements.txt
python credit-risk/experiment.py
python -m unittest -v test_demos
```

The route and TCP demos use only the standard library. [Read the tests](https://github.com/JasonZhengProject1307/JasonZhengProject1307/blob/main/test_demos.py).

</details>

### Selected work

| Project | What I worked on |
|---|---|
| [Credit risk](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/credit-risk) | Compared classifiers on 36,457 applications. Sole-author paper accepted at DFES 2026. |
| [SafeWalk](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/safewalk) | Combined 13 geospatial layers into time-dependent street scores. Our team received the Best Creative Award. |
| [TCP data server](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/tcp-data-server) | Served structured data and charts using Bash, socat and Python. |
| [Kidney transplant prediction](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/kidney-transplant) | Integrated three models into an R Shiny interface and tested the consistency of displayed predictions. |

### More projects

[Wearable activity data](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/fitbit-analysis) · [VSC assembler](https://github.com/JasonZhengProject1307/JasonZhengProject1307/tree/main/vsc-assembler)

I also spent two years providing weekly IT support at the Australian Nursing Home Foundation and worked in audit at KPMG Huazhen in Beijing.

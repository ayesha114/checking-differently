# Checking Differently: Developer Experience and the Verification of AI-Generated Code

Code and results for the paper by Ayesha Kalsoom, Arooj Fatima and Isma Ul Hassan (National University of Computer and Emerging Sciences, Islamabad).

![Study design](figures/fig1_architecture.png)

## Design: Observe, Align, Challenge

1. **Observe** checking through four lenses in surveys and in GitHub reviews.
2. **Align** the two sources: same scale, more similar people, more similar measure of experience.
3. **Challenge** the difference that remains with positive controls and four explanations that could fail.

## Questions

| Lens | Question | Data |
|---|---|---|
| **Report** (RQ1) | How do reported difficulties change with experience? | Stack Overflow Developer Survey 2025, 15,425 professional developers |
| **Say** (RQ2) | How do reported checking habits change with experience? | Stack Overflow Developer Survey 2026, 8,830 professional developers |
| **Do** (RQ3) | Do reviewers with older accounts check agent-written pull requests more closely? | GitHub (AIDev v5), 107,563 reviewer and pull request pairs |
| **Write** (RQ4) | Do they mention tests or security more often? | GitHub (AIDev v5), 48,793 reviews with written text |
| **Challenge** (RQ5) | Can the measure, bots, the agent's description or silent checks explain the difference? | GitHub (AIDev v5) |

## Main result

Developers with more experience say more often that they inspect tests or security. This positive association was not reproduced in the observable traces of GitHub reviews, where experience is measured by account age and other indirect measures. The keyword measure reacted strongly to comments on test files. Its reaction to requested changes was mostly due to longer texts. The tested predictions of four explanations received no clear empirical support, which does not rule them out. Silent checks in particular remain open, because that test is imprecise.

![All versions of the analysis](figures/fig4_robustness.png)

The surveys and GitHub cover different people, and account age is only an indirect measure of experience. The results are associations and do not show cause.

## Run it

**In Google Colab:** open [the notebook](https://colab.research.google.com/github/ayesha114/checking-differently/blob/main/Checking_Differently.ipynb) and choose Runtime > Run all. It downloads the data (about 3.2 GB in fixed versions) and recreates every table and Figures 2 to 5.

**On your computer:**

```
pip install -r requirements.txt jupyter
jupyter execute Checking_Differently.ipynb     # full analysis
python figures.py                              # only the figures, from results/
```

## Files

| Path | Content |
|---|---|
| `Checking_Differently.ipynb` | Full analysis, including the RQ4 plan and the plans for the later stages |
| `figures.py` | Draws Figures 2 to 5 from the saved tables |
| `results/` | All result tables |
| `figures/` | Figures of the paper (PDF and PNG) |
| `keyword_check/labels.csv` | Labels for the check of the RQ4 keywords |

## Status of the analyses

- RQ1 to RQ3 are exploratory.
- RQ4 was planned in writing before its result was seen, but the plan was not registered publicly.
- The checks of the Align stage (other measures of experience, more similar survey groups, direct comparison) were added after the main results were known and are exploratory.
- The tests of the Challenge stage (RQ5) were written down before they were run, but after all other results were known. They are exploratory.
- The added checks (`results/added_*.csv`) followed a critical reading of the finished manuscript: text length, missing account age, logistic models, size of the pull request, workload, exact account dates, earlier reviews in the same repository, strict and broad word lists, measurement error, a control for the security words, account age groups and a spline, and the distribution of the weights. They are exploratory, and all of their results are included.
- The plan was that two authors would label all 200 reviews of the keyword check separately. Instead, an AI model (Claude Opus 5.6, 28 December 2026) labelled all 200, and two authors jointly labelled 50 of them. One or both authors had seen the AI labels before. A later attempt at independent labelling of 200 other reviews gave no usable labels, so the keywords have not been validated by independent human labels. The review texts are not included here; the notebook recreates them in `results/labels_blank.csv` with the same ids.

## Data sources

- [Stack Overflow Developer Surveys](https://survey.stackoverflow.co/), Open Database License
- [AIDev](https://huggingface.co/datasets/hao-li/AIDev), revision `bca8e3b6`

The raw data are not copied into this repository. Generative AI (Claude, Anthropic) helped to write the code.

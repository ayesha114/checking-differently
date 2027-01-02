"""Draw Figures 2 to 5 of the paper from the tables in results/.
Run after the notebook:  python figures.py
"""
import os
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
OUT, FIG = "results", "figures"        # tables in, figures out

plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9.5,
                     "xtick.labelsize": 8.5, "ytick.labelsize": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlelocation": "left", "axes.linewidth": .7, "legend.frameon": False, "legend.fontsize": 8.5,
                     "hatch.linewidth": .6, "pdf.fonttype": 42, "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": .03})
os.makedirs(FIG, exist_ok=True)
read = lambda name: pd.read_csv(f"{OUT}/{name}.csv")
def save_figure(fig, name):
    for ext in ("pdf", "png"): fig.savefig(f"{FIG}/{name}.{ext}")          # PDF for the paper, PNG for the screen
    plt.show()
LENS = {"Report": "#1F4E79", "Say": "#A8480F", "Do": "#1B6B50", "Write": "#574487"}       # one colour for each lens
LABEL = {"hard_to_understand": "Hard to understand", "longer_debugging": "Longer debugging", "almost_right": "Almost right, but not quite",
         "less_confident": "Less confident", "run_locally": "Run it locally", "compare_codebase": "Compare with codebase",
         "inspect_tests": "Inspect tests or security", "read_docs": "Read official docs", "search_so": "Search Stack Overflow",
         "ask_coworker": "Ask a coworker", "use_as_is": "Use as-is", "silent_approval": "Approve without comment",
         "changes_requested": "Request changes", "inline_comment": "Leave an inline comment", "m_any": "Mention tests or security",
         "m_tests": "Mention tests", "m_security": "Mention security"}
num = lambda v: f"{v:.2f}".replace("-", "\u2212")
tint = lambda color, a: tuple(1 - a * (1 - c) for c in plt.matplotlib.colors.to_rgb(color))          # lighter shade on white
clear = lambda m: not (m.low <= 0 <= m.high)
models = pd.concat([read(f"rq{i}_models") for i in (1, 2, 3, 4)]).set_index("outcome")

# ---------------------------------------------------------------- Figure 2
# Shows: heatmap of the share for every outcome (rows) and experience group (columns), one block for each lens.
# Methods:
# 1. Surveys: one row per respondent. GitHub: every reviewer counts once in each group.
# 2. Shares are unadjusted and printed in the cells. All blocks use one colour scale.
# 3. The last column gives the direction of the adjusted change (Figure 5) where its 95% interval excludes zero.
blocks = [("Report", "Report: difficulties (2025 survey), by years of work", "rq1_bands", ["almost_right", "hard_to_understand", "longer_debugging", "less_confident"]),
          ("Say", "Say: checking habits (2026 survey), by years of work", "rq2_bands", ["inspect_tests", "run_locally", "compare_codebase", "use_as_is", "ask_coworker", "search_so", "read_docs"]),
          ("Do", "Do: review actions (GitHub), by account age in years", "rq3_bands", ["silent_approval", "changes_requested", "inline_comment"]),
          ("Write", "Write: review text (GitHub), by account age in years", "rq4_bands", ["m_any", "m_tests", "m_security"])]
cmap = LinearSegmentedColormap.from_list("share", ["#F7FAFC", "#C9DCEA", "#7FAECF", "#2F6FA3", "#0B3A63"])
fig, axes = plt.subplots(4, 1, figsize=(5.2, 6.9), height_ratios=[len(b[3]) for b in blocks], layout="constrained")
fig.get_layout_engine().set(hspace=.02)
for ax, (lens, head, table, outcomes) in zip(axes, blocks):
    t = read(table); bands = list(dict.fromkeys(t.band)); k = len(bands)
    v = np.array([[100 * t[(t.band == b) & (t.outcome == y)]["mean"].iloc[0] for b in bands] for y in outcomes])
    n = [t[(t.band == b) & (t.outcome == outcomes[0])].n.iloc[0] for b in bands]
    mesh = ax.pcolormesh(np.linspace(0, 5, k + 1), np.arange(len(outcomes) + 1), v, cmap=cmap, vmin=0, vmax=85, edgecolors="white", linewidth=1.5)
    mid = (np.arange(k) + .5) * 5 / k
    for i, y in enumerate(outcomes):
        for j in range(k):
            ax.text(mid[j], i + .5, f"{v[i, j]:.0f}", ha="center", va="center", color="white" if v[i, j] > 50 else "black")
        m = models.loc[y]; word = ("rises" if m.b > 0 else "falls") if clear(m) else "no clear change"
        ax.text(5.12, i + .5, word, va="center", color="black" if clear(m) else "#6B6B6B", fontweight="bold" if clear(m) else "normal", fontsize=8.5)
    if lens == "Report": ax.text(5.12, -.42, "Adjusted\nresult", va="center", fontsize=8)
    ax.set_yticks(np.arange(len(outcomes)) + .5, [LABEL[y] for y in outcomes]); ax.invert_yaxis()
    ax.xaxis.tick_top(); ax.set_xticks(mid, [f"{b}\n(n = {c:,})" for b, c in zip(bands, n)], fontsize=8)
    ax.tick_params(length=0); ax.spines[:].set_visible(False)
    ax.set_title(head, color=LENS[lens], fontweight="bold", x=-.0, pad=5)
bar = fig.colorbar(mesh, ax=axes, orientation="horizontal", shrink=.6, aspect=40, pad=.015); bar.set_label("Share (%)"); bar.outline.set_visible(False)
save_figure(fig, "fig2_shares_by_experience")

# ---------------------------------------------------------------- Figure 3
# Shows: bar charts of tests and security in both sources: share who say they inspect them, and share of reviews that mention them.
# Methods:
# 1. Left: survey respondents. Right: written reviews; every reviewer counts once in each group.
# 2. Shares are unadjusted; error bars are 95% confidence intervals.
say, wr = read("rq2_bands"), read("rq4_bands")
err = lambda z: [100 * (z["mean"] - z.low), 100 * (z.high - z["mean"])]
kw = dict(error_kw=dict(lw=.9, capsize=2.5, capthick=.9, ecolor="black"), edgecolor="black", linewidth=.5)
fig, axes = plt.subplots(1, 2, figsize=(6, 2.9), sharey=True, layout="constrained", width_ratios=[1, 1.25])
z = say[say.outcome == "inspect_tests"]; x = np.arange(len(z))
axes[0].bar(x, 100 * z["mean"], .68, yerr=err(z), color=tint(LENS["Say"], .75), **kw)
for i, r in enumerate(z.itertuples()): axes[0].text(i, 100 * r.high + 1.5, f"{100 * r.mean:.0f}", ha="center")
axes[0].set_xticks(x, z.band); axes[0].set(title="(a) Say: inspect tests or security", xlabel="Years of professional work", ylabel="Share (%)")
for i, (y, name, a, h) in enumerate([("m_any", "Tests or security", .85, None), ("m_tests", "Tests", .45, None), ("m_security", "Security", .15, "////")]):
    z = wr[wr.outcome == y]; x = np.arange(len(z)) + .27 * (i - 1)
    axes[1].bar(x, 100 * z["mean"], .27, yerr=err(z), color=tint(LENS["Write"], a), hatch=h, label=name, **kw)
    for p, r in zip(x, z.itertuples()): axes[1].text(p, 100 * r.high + 1.5, f"{100 * r.mean:.0f}", ha="center", fontsize=8)
axes[1].set_xticks(np.arange(len(z)), z.band); axes[1].set(title="(b) Write: mention them in a review", xlabel="Age of GitHub account (years)")
axes[1].legend(loc="upper right", frameon=True, facecolor="white", edgecolor="none", framealpha=1); axes[0].set_ylim(0, 70)
for ax in axes: ax.yaxis.grid(True, color="#DDDDDD", lw=.5); ax.set_axisbelow(True); ax.tick_params(axis="x", length=0)
save_figure(fig, "fig3_say_and_write")

# ---------------------------------------------------------------- Figure 4
# Shows: ridge plot of the uncertainty around the change in attention to tests and security, for all versions of the analysis.
# Methods:
# 1. Survey rows: the RQ2 model in all respondents and in four other versions (another measure or a more similar group).
# 2. GitHub rows: the RQ4 model, its five sensitivity checks, and three other measures; maintainer status is yes/no and has its own block.
# 3. Each curve is the normal approximation to the estimate and its standard error, scaled to the same height.
# 4. The dark area is the 95% confidence interval; the white line is the estimate.
s, w, e = read("extra_survey"), read("rq4_sensitivity"), read("extra_github")
S = ["All respondents", "Stack Overflow users", "Same people, by years on Stack Overflow", "Review code weekly", "Review code, use public GitHub"]
W = ["Main result (account age)", "Pull requests from human accounts", "At most 20 pull requests each", "Every reviewer weighted equally", "Adjusted for text length", "Reviews without text included"]
E, M = ["Followers", "Earlier reviews of agent code"], ["Maintainers, compared with others"]
e = e[(e.outcome0 == "mention") & (e.measure != "Account age")]
m_, e = e[e.measure == "Maintainer"], e[e.measure != "Maintainer"]
assert len(s) == len(S) and len(w) == len(W) and list(e.measure) == ["Followers", "Earlier agent reviews"] and len(m_) == 1
fig, ax = plt.subplots(figsize=(4.1, 5.7)); y = 0; grid = np.linspace(-6, 8.5, 1500); right = ax.get_yaxis_transform()
for head, color, names, t in [("Say: inspect tests or security (survey)", LENS["Say"], S, s), ("Write: mention tests or security (GitHub)", LENS["Write"], W, w),
                              ("Write: other measures of experience (GitHub)", LENS["Write"], E, e), ("Write: difference between two groups, not per doubling", LENS["Write"], M, m_)]:
    ax.text(-.66, y + .1, head, transform=right, color=color, fontweight="bold", fontsize=9.5)
    if y == 0: ax.text(1.03, y + .1, "Change (95% CI)", transform=right, fontsize=8.5)
    for name, m in zip(names, t.itertuples()):
        y += 1; b, se = 100 * m.b, 100 * (m.high - m.low) / (2 * 1.96)
        d = .82 * np.exp(-.5 * ((grid - b) / se) ** 2); inside = np.abs(grid - b) <= 1.96 * se
        near = d > .004
        ax.fill_between(grid[near], y, y - d[near], color=tint(color, .25), lw=0, zorder=y)
        ax.fill_between(grid[inside], y, y - d[inside], color=tint(color, .8), lw=0, zorder=y)
        ax.plot(grid[near], y - d[near], color=color, lw=.8, zorder=y)
        ax.plot([b, b], [y, y - .82], color="white", lw=1.2, zorder=y)
        ax.plot([-6, 8.5], [y, y], color="#BBBBBB", lw=.5, zorder=0)
        ax.text(-.02, y - .22, name, transform=right, ha="right", va="center")
        ax.text(1.03, y - .22, f"{num(b)} ({num(100 * m.low)} to {num(100 * m.high)})", transform=right, va="center", fontsize=8.5, fontweight="bold" if clear(m) else "normal")
    ax.plot([0, 0], [y, y - len(names) + .1], color="black", lw=.9, ls=(0, (4, 2)), zorder=99)
    y += 1.15
ax.set(xlim=(-6, 8.5), ylim=(y - 1, -.3), yticks=[], xlabel="Percentage points"); ax.spines["left"].set_visible(False)
ax.set_xticks(range(-6, 9, 2), [str(v).replace("-", "\u2212") for v in range(-6, 9, 2)])
ax.legend(handles=[Patch(color="#555555", label="95% confidence interval"), Patch(color="#CFCFCF", label="Outside the interval")], loc="upper center", bbox_to_anchor=(.35, -.1), ncols=2)
save_figure(fig, "fig4_robustness")

# ---------------------------------------------------------------- Figure 5
# Shows: diverging bars of the adjusted change in every outcome for one doubling of experience, grouped by lens.
# Methods:
# 1. Surveys: linear models with controls and HC3 standard errors.
# 2. GitHub: linear probability models with repository fixed effects, errors clustered by reviewer and repository.
# 3. Error bars are 95% confidence intervals; hatched pale bars have an interval that includes zero.
fig, ax = plt.subplots(figsize=(4.2, 5.2)); y = 0; right = ax.get_yaxis_transform(); ticks, names = [], []
for lens, table, head in [("Report", "rq1_models", "Report: difficulties (2025 survey)"), ("Say", "rq2_models", "Say: checking habits (2026 survey)"),
                          ("Do", "rq3_models", "Do: review actions (GitHub)"), ("Write", "rq4_models", "Write: review text (GitHub)")]:
    t = read(table); t = t[~t.outcome.isin(["n_difficulties", "n_checks"])]
    if lens in ("Report", "Say"): t = t.sort_values("b", ascending=False)
    ax.text(-.5, y, head, transform=right, color=LENS[lens], fontweight="bold", va="center", fontsize=9.5, bbox=dict(facecolor="white", edgecolor="none", pad=1))
    if y == 0: ax.text(1.03, y, "Change (95% CI)", transform=right, va="center", fontsize=8.5)
    for m in t.itertuples():
        y += 1; c = clear(m)
        ax.barh(y, 100 * m.b, .66, color=tint(LENS[lens], .8 if c else .15), hatch=None if c else "////", edgecolor=LENS[lens], linewidth=.6,
                xerr=[[100 * (m.b - m.low)], [100 * (m.high - m.b)]], error_kw=dict(lw=.9, capsize=2.2, capthick=.9, ecolor="black"))
        ax.text(1.03, y, f"{num(100 * m.b)} ({num(100 * m.low)} to {num(100 * m.high)})", transform=right, va="center", fontsize=8.5, fontweight="bold" if c else "normal")
        ticks.append(y); names.append(LABEL[m.outcome])
    y += 1.25
ax.axvline(0, color="black", lw=.8); ax.set_yticks(ticks, names); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.set(xlim=(-9.2, 4.4), ylim=(y - .6, -.6), xlabel="Percentage points per doubling of (1 + years)")
ax.set_xticks(range(-8, 5, 2), [str(v).replace("-", "\u2212") for v in range(-8, 5, 2)]); ax.xaxis.grid(True, color="#DDDDDD", lw=.5); ax.set_axisbelow(True)
ax.legend(handles=[Patch(facecolor="#6E6E6E", edgecolor="black", lw=.6, label="Interval excludes zero"), Patch(facecolor="#EEEEEE", edgecolor="black", lw=.6, hatch="////", label="Interval includes zero")],
          loc="upper center", bbox_to_anchor=(.4, -.1), ncols=2)
save_figure(fig, "fig5_adjusted_change")

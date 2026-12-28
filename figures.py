"""Draw Figures 2 to 5 of the paper from the tables in results/.
Run after the notebook:  python figures.py
"""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
OUT, FIG = "results", "figures"        # tables in, figures out

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "legend.frameon": False, "savefig.dpi": 400, "savefig.bbox": "tight"})
read = lambda name: pd.read_csv(f"{OUT}/{name}.csv")
LENS = {"Report": "#0072B2", "Say": "#B34D00", "Do": "#007A55", "Write": "#5B4A8A"}       # one colour for each lens
GREY = "#6B6B6B"
LABEL = {"hard_to_understand": "Hard to understand", "longer_debugging": "Longer debugging", "almost_right": "Almost right, but not quite",
         "less_confident": "Less confident", "run_locally": "Run it locally", "compare_codebase": "Compare with codebase",
         "inspect_tests": "Inspect tests or security", "read_docs": "Read official docs", "search_so": "Search Stack Overflow",
         "ask_coworker": "Ask a coworker", "use_as_is": "Use as-is", "silent_approval": "Approve without comment",
         "changes_requested": "Request changes", "inline_comment": "Leave an inline comment", "m_any": "Mention tests or security",
         "m_tests": "Mention tests", "m_security": "Mention security"}
num = lambda v, d=1: f"{v:.{d}f}".replace("-", "\u2212")
models = pd.concat([read(f"rq{i}_models") for i in (1, 2, 3, 4)]).set_index("outcome")

def curve(ax, z, color, marker, ls="-"):
    """Share by experience group with a 95% band."""
    x = np.arange(len(z))
    ax.fill_between(x, 100 * z.low, 100 * z.high, color=color, alpha=.18, lw=0)
    ax.plot(x, 100 * z["mean"], color=color, marker=marker, ls=ls, ms=4, lw=1.5)
    ax.set_xticks(x, z.band); ax.margins(x=.08)

# ---------------------------------------------------------------- Figure 2
# Shows: one small panel for each outcome, share by experience group with 95% bands. Colour marks a clear adjusted change, grey none.
# Methods:
# 1. Surveys: one row per respondent. GitHub: every reviewer counts once.
# 2. Shares are unadjusted; bands are 95% confidence intervals of the mean.
# 3. Marker and colour come from the adjusted models (Figure 3): up, down, or an interval that includes zero.
rows = [("Report", "rq1_bands", ["longer_debugging", "less_confident", "hard_to_understand", "almost_right"], 100),
        ("Say", "rq2_bands", ["inspect_tests", "read_docs", "run_locally", "compare_codebase"], 100),
        ("Say", "rq2_bands", ["search_so", "ask_coworker", "use_as_is"], 30),
        ("Do", "rq3_bands", ["silent_approval", "changes_requested", "inline_comment"], 60)]
fig, axes = plt.subplots(4, 4, figsize=(7.2, 7.6), layout="constrained")
fig.get_layout_engine().set(hspace=.06, wspace=.07)
for r, (lens, table, outcomes, top) in enumerate(rows):
    t = read(table)
    for c, ax in enumerate(axes[r]):
        if c >= len(outcomes): ax.axis("off"); continue
        y = outcomes[c]; z = t[t.outcome == y]; m = models.loc[y]
        clear = not (m.low <= 0 <= m.high)
        curve(ax, z, LENS[lens] if clear else GREY, ("^" if m.b > 0 else "v") if clear else "o", "-" if clear else "--")
        ax.set_title(LABEL[y]); ax.set_ylim(0, top)
        ax.set_yticks(np.linspace(0, top, 5 if top == 100 else 4))
        if c: ax.tick_params(labelleft=False)
        else: ax.set_ylabel(f"{lens}: share (%)", color=LENS[lens], fontweight="bold")
        for i in (0, len(z) - 1):                                                          # first and last value
            v = 100 * z["mean"].iloc[i]; up = 100 * z.high.iloc[i] + .03 * top
            ax.text(i, up, f"{v:.0f}", ha="center", va="bottom", fontsize=7.5)
        ax.set_xticks(range(len(z)), z.band.str.replace("under ", "<"), fontsize=6.8)
        ax.set_xlabel("Account age (years)" if lens == "Do" else "Years of work", fontsize=7.5)
key = [plt.Line2D([], [], color="black", marker="^", ms=4, lw=1.5, label="Rises with experience"),
       plt.Line2D([], [], color="black", marker="v", ms=4, lw=1.5, label="Falls with experience"),
       plt.Line2D([], [], color=GREY, marker="o", ms=4, lw=1.5, ls="--", label="No clear change")]
axes[2, 3].legend(handles=key, loc="center", title="Adjusted result", fontsize=7.5, title_fontsize=8, alignment="left")
fig.savefig(f"{FIG}/fig2_shares_by_experience.png"); plt.show()

def forest(ax, groups, digits=2):
    """Estimates with 95% intervals; filled marker = interval excludes zero."""
    y = 0; ticks, names = [], []
    for head, color, marker, items in groups:
        n = len(items); ax.axhspan(y - .5, y + n + .5, color=color, alpha=.07, lw=0)
        ax.axhspan(y - .5, y + .5, color="white", lw=0, zorder=2); ax.axhspan(y - .5, y + .5, color=color, alpha=.16, lw=0, zorder=2.1)
        ax.text(.012, y, head, transform=ax.get_yaxis_transform(), color=color, zorder=3, fontweight="bold", va="center", fontsize=8.5)
        for name, b, lo, hi in items:
            y += 1; clear = not (lo <= 0 <= hi)
            ax.plot([lo, hi], [y, y], color=color, lw=1.6, solid_capstyle="butt")
            ax.plot(b, y, marker=marker, color=color, mfc=color if clear else "white", mew=1.3, ms=5.5)
            ax.text(1.02, y, f"{num(b, digits)}  ({num(lo, digits)} to {num(hi, digits)})", transform=ax.get_yaxis_transform(), va="center", fontsize=7.5,
                    fontweight="bold" if clear else "normal")
            ticks.append(y); names.append(name)
        y += 1.25
    ax.axvline(0, color="black", lw=.8, zorder=1)
    ax.set_yticks(ticks, names); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    ax.set_ylim(y - .6, -.7); ax.text(1.02, 0, "Change (95% CI)", transform=ax.get_yaxis_transform(), va="center", fontsize=7.5)
    ax.grid(axis="x", color="#D9D9D9", lw=.6); ax.set_axisbelow(True)
    ax.legend(handles=[plt.Line2D([], [], color="black", marker="o", ms=5, lw=1.6, label="Interval excludes zero"),
                       plt.Line2D([], [], color="black", marker="o", mfc="white", ms=5, lw=1.6, label="Interval includes zero")],
              loc="upper center", bbox_to_anchor=(.5, -.09), ncols=2, fontsize=7.5)

row = lambda name, m: (name, 100 * m.b, 100 * m.low, 100 * m.high)

# ---------------------------------------------------------------- Figure 3
# Shows: adjusted change in every outcome for one doubling of experience, grouped by lens, with 95% intervals.
# Methods:
# 1. Surveys: linear models with controls and HC3 standard errors.
# 2. GitHub: linear probability models with repository fixed effects, errors clustered by reviewer and repository.
# 3. Filled markers: the 95% interval excludes zero. Outcomes are sorted by size within each lens.
groups = []
for lens, table, head in [("Report", "rq1_models", "Report: difficulties, 2025 survey"), ("Say", "rq2_models", "Say: checking habits, 2026 survey"),
                          ("Do", "rq3_models", "Do: review actions, GitHub"), ("Write", "rq4_models", "Write: review text, GitHub")]:
    t = read(table); t = t[~t.outcome.isin(["n_difficulties", "n_checks"])]
    if lens in ("Report", "Say"): t = t.sort_values("b", ascending=False)
    groups.append((head, LENS[lens], dict(Report="o", Say="s", Do="D", Write="^")[lens], [row(LABEL[m.outcome], m) for m in t.itertuples()]))
fig, ax = plt.subplots(figsize=(4.4, 5.6))
forest(ax, groups); ax.set_xlim(-9.2, 4.6); ax.set_xlabel("Change in percentage points per doubling of experience")
fig.savefig(f"{FIG}/fig3_adjusted_change.png"); plt.show()

# ---------------------------------------------------------------- Figure 4
# Shows: tests and security in both sources on one scale: what developers say (survey) and what reviewers write (GitHub).
# Methods:
# 1. Left: share of survey respondents who say they inspect tests or security.
# 2. Right: share of written reviews that mention tests or security; every reviewer counts once.
# 3. Shares are unadjusted; bands are 95% confidence intervals.
fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.1), sharey=True, layout="constrained")
say, wr = read("rq2_bands"), read("rq4_bands")
z = say[say.outcome == "inspect_tests"]; curve(axes[0], z, LENS["Say"], "s")
for i in range(len(z)): axes[0].text(i, 100 * z.high.iloc[i] + 1.5, f"{100 * z['mean'].iloc[i]:.0f}%", ha="center")
axes[0].set(title="a  Say: inspect tests or security (survey)", xlabel="Years of professional work", ylabel="Share (%)")
axes[0].set_xticks(range(len(z)), [f"{b}\nn = {n:,}" for b, n in zip(z.band, z.n)], fontsize=7)
for y, mk, ls, name in [("m_any", "^", "-", "Tests or security"), ("m_security", "v", ":", "Security")]:
    z = wr[wr.outcome == y]; curve(axes[1], z, LENS["Write"], mk, ls)
    for i in range(len(z)): axes[1].text(i, 100 * z.high.iloc[i] + 1.5, f"{100 * z['mean'].iloc[i]:.0f}%", ha="center")
    axes[1].text(1.5, 100 * z.high.max() + 6, name, ha="center", color=LENS["Write"], fontweight="bold")
axes[1].set(title="b  Write: mention it in a review (GitHub)", xlabel="Age of GitHub account (years)")
axes[1].set_xticks(range(len(z)), [f"{b}\nn = {n:,}" for b, n in zip(z.band, z.n)], fontsize=7)
axes[0].set_ylim(0, 70)
fig.savefig(f"{FIG}/fig4_say_and_write.png"); plt.show()

# ---------------------------------------------------------------- Figure 5
# Shows: change in attention to tests and security with experience in all survey versions and all GitHub versions of the analysis.
# Methods:
# 1. Survey rows: the RQ2 model in all respondents and in four other versions (another measure or a more similar group).
# 2. GitHub rows: the RQ4 model, its five sensitivity checks, and three other measures of reviewer experience.
# 3. Filled markers: the 95% interval excludes zero. The extra checks are exploratory.
s, w, e = read("extra_survey"), read("rq4_sensitivity"), read("extra_github")
S = ["All respondents", "Stack Overflow users", "Same people, by years on Stack Overflow", "Review code weekly", "Review code, use public GitHub"]
W = ["Main result (account age)", "Pull requests from human accounts", "At most 20 pull requests each", "Every reviewer weighted equally", "Adjusted for text length", "Reviews without text included"]
e = e[(e.outcome0 == "mention") & (e.measure != "Account age")]
assert len(s) == len(S) and len(w) == len(W) and list(e.measure) == ["Followers", "Maintainer", "Earlier agent reviews"]
groups = [("Say: inspect tests or security (survey)", LENS["Say"], "s", [row(n, m) for n, m in zip(S, s.itertuples())]),
          ("Write: mention tests or security (GitHub)", LENS["Write"], "^", [row(n, m) for n, m in zip(W, w.itertuples())]),
          ("Write: other measures of experience", LENS["Write"], "D", [row(n, m) for n, m in zip(["Followers", "Maintainer (compared with others)", "Earlier reviews of agent code"], e.itertuples())])]
fig, ax = plt.subplots(figsize=(3.9, 4.9))
forest(ax, groups); ax.set_xlim(-5, 7.5); ax.set_xlabel("Change in percentage points per doubling")
fig.savefig(f"{FIG}/fig5_robustness.png"); plt.show()

"""Draw the README chart from the saved results."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"


def main():
    df = pd.read_csv(ROOT / "results" / "serious_events_impact.csv")
    df = df.set_index("treatment").loc[
        ["Placebo", "Xanomeline Low Dose", "Xanomeline High Dose"]].reset_index()
    plt.rcParams.update({"font.size": 11, "text.color": INK})
    fig, ax = plt.subplots(figsize=(9, 4.8))
    fig.subplots_adjust(left=0.23, right=0.95, top=0.75, bottom=0.1)
    for offset, col, colour, label in [(-0.19, "serious_as_recorded", BLUE, "As recorded"),
                                       (0.19, "serious_after_check", ORANGE, "After the check")]:
        y = [i + offset for i in range(len(df))]
        ax.barh(y, df[col], height=0.34, color=colour, label=label)
        for yi, v in zip(y, df[col]):
            ax.text(v + 0.2, yi, str(v), va="center")
    ax.set_yticks(range(len(df)), df["treatment"], color=MUTED)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(length=0)
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color("#e4e4e4")
    total = df[["serious_as_recorded", "serious_after_check"]].sum()
    fig.text(0.02, 0.96, f"Only {total.iloc[0]} of {total.iloc[1]} serious events were flagged",
             fontsize=15, fontweight="bold", va="top")
    fig.text(0.02, 0.88, "Serious adverse event records by treatment received", color=MUTED, va="top")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.01, 0.835),
               ncol=2, frameon=False)
    fig.text(0.02, 0.02, "Source: CDISC pilot study (SDTM test data)", fontsize=9, color=MUTED)
    (ROOT / "charts").mkdir(exist_ok=True)
    fig.savefig(ROOT / "charts" / "serious_events.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    main()

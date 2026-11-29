import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import altair as alt
import pandas as pd
import streamlit as st

from analysis.risk import get_risk_scores
from dashboard.theme import apply_theme, page_header, stat_cards
from db.models import Session

st.set_page_config(page_title="Risk", layout="wide")
apply_theme()
page_header("File Risk Scores", "Score = change count (40%) + fix commits (30%) + reverts (15%) + contributors (15%).")

# Theme colours: coral = HIGH, gold = MED, emerald = LOW
LEVEL_COLORS = {"HIGH": "#ff7b72", "MED": "#e3b341", "LOW": "#10b981"}
LEVEL_TINTS = {
    "HIGH": "rgba(255, 123, 114, .14)",
    "MED": "rgba(227, 179, 65, .14)",
    "LOW": "rgba(16, 185, 129, .14)",
}


def style_risk(value):
    color = LEVEL_COLORS.get(value, "#c4cbc7")
    tint = LEVEL_TINTS.get(value, "transparent")
    return f"color: {color}; background-color: {tint}; font-weight: 600;"


with Session() as session:
    results = get_risk_scores(session, repo_id=1)

if not results:
    st.warning("No data found. Run: python -m db.seed_data")
else:
    df = pd.DataFrame(results).drop(columns=["file_id"])
    df.columns = ["File", "Changes", "Fixes", "Reverts",
                  "Contributors", "Score", "Risk"]

    stat_cards([
        ("HIGH risk files", int((df["Risk"] == "HIGH").sum()), "coral", ""),
        ("MED risk files", int((df["Risk"] == "MED").sum()), "gold", ""),
        ("LOW risk files", int((df["Risk"] == "LOW").sum()), "green", ""),
    ])

    label_filter = st.multiselect(
        "Show risk levels", ["HIGH", "MED", "LOW"],
        default=["HIGH", "MED", "LOW"],
    )
    shown = df[df["Risk"].isin(label_filter)].sort_values("Score", ascending=False)

    styled = (
        shown.style
        .format({"Score": "{:.1f}"})
        .map(style_risk, subset=["Risk"])
    )
    st.dataframe(styled, hide_index=True)

    st.subheader("Score by file")
    chart = (
        alt.Chart(shown)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("File:N", sort="-y", title=None,
                    axis=alt.Axis(labelAngle=-90, labelLimit=260)),
            y=alt.Y("Score:Q", scale=alt.Scale(domain=[0, 100]), title="Score"),
            color=alt.Color(
                "Risk:N",
                scale=alt.Scale(domain=list(LEVEL_COLORS), range=list(LEVEL_COLORS.values())),
                legend=None,
            ),
            tooltip=["File", "Score", "Risk", "Changes", "Fixes", "Reverts", "Contributors"],
        )
        .properties(width="container", height=320)
        .configure_view(strokeWidth=0, fill="transparent")
        .configure_axis(
            labelColor="#7d8c85", titleColor="#7d8c85",
            gridColor="#17241d", domainColor="#23372c",
        )
    )
    st.altair_chart(chart, use_container_width=True)
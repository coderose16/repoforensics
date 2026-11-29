import sys
from pathlib import Path

# let this file find the db/ and dashboard/ folders one level up
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from db.models import Commit, Developer, Repository, Session
from dashboard.theme import apply_theme, hero, stat_cards

st.set_page_config(page_title="RepoForensics", layout="wide")
apply_theme()

with Session() as session:
    repo = session.query(Repository).order_by(Repository.repo_id.desc()).first()
    repo_name = repo.name if repo else "no repo loaded"
    rows = (
        session.query(
            Commit.hash,
            Developer.name,
            Commit.message,
            Commit.committed_at,
            Commit.is_fix,
            Commit.is_revert,
        )
        .join(Developer, Commit.developer_id == Developer.developer_id)
        .order_by(Commit.committed_at.desc())
        .all()
    )

hero(
    "Mining Git history for",
    "forgotten code",
    "Time changes everything. "
    "Except History",
    [repo_name],
)

if not rows:
    st.warning("No commits found. Run: python analyze.py <path to a git repo>")
else:
    df = pd.DataFrame(
        rows,
        columns=["Hash", "Author", "Message", "Date", "Fix", "Revert"],
    )
    df["Hash"] = df["Hash"].str[:8]

    stat_cards([
        ("Total commits", len(df), "green", f"in {repo_name}"),
        ("Fix commits", int(df["Fix"].sum()), "gold", ""),
        ("Revert commits", int(df["Revert"].sum()), "blue", ""),
        ("Contributors", df["Author"].nunique(), "violet", ""),
    ])

    st.subheader("Commits")
    st.dataframe(df, hide_index=True)
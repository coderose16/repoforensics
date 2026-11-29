import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

import streamlit as st
import pandas as pd
from db.models import Session, Repository
from analysis.ownership import get_ownership
from dashboard.theme import apply_theme, page_header

apply_theme()
page_header("File Ownership", "Who started each file, and who maintains it now (last 5 changes).")

with Session() as s:
    repo = s.query(Repository).order_by(Repository.repo_id.desc()).first()
    if repo is None:
        st.info("No data yet. Run analyze.py first.")
        st.stop()
    rows = get_ownership(s, repo.repo_id)

if not rows:
    st.info("No ownership data found.")
    st.stop()

df = pd.DataFrame(rows)
drifted = int(df["drift"].sum())
df["drift"] = df["drift"].map({True: "Drifted", False: "Stable"})
df = df.rename(columns={
    "file": "File", "original_author": "Original author",
    "top_recent_author": "Top recent author",
    "contributors": "Contributors", "drift": "Ownership"})

c1, c2, c3 = st.columns(3)
c1.metric("Files", len(df))
c2.metric("Ownership drifted", drifted)
c3.metric("Avg contributors", f"{df['Contributors'].mean():.1f}")

st.dataframe(df, hide_index=True)
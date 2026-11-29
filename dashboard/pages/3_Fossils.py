import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import streamlit as st

from analysis.fossil import find_fossils
from dashboard.theme import apply_theme, page_header, stat_cards, callout
from db.models import Session

st.set_page_config(page_title="Fossils", layout="wide")
apply_theme()
page_header("Code Fossils", "Functions deleted from the codebase, with the commit that proves it.")

with Session() as session:
    fossils = find_fossils(session, repo_id=1)

if not fossils:
    st.info("No deleted functions found. Run: python -m db.seed_data")
else:
    replaced = sum(1 for f in fossils if f["replacement"])
    stat_cards([
        ("Fossils found", len(fossils), "violet", ""),
        ("Likely replaced", replaced, "green", ""),
        ("No replacement", len(fossils) - replaced, "gold", ""),
    ])

    only_orphans = st.checkbox("Show only fossils with no replacement")

    for f in fossils:
        if only_orphans and f["replacement"]:
            continue
        title = f"{f['function']}  ·  {f['file']}  ·  deleted {f['deleted_at']:%Y-%m-%d}"
        with st.expander(title):
            callout(
                "Deleted in commit",
                f"{f['deleted_hash'][:8]} by {f['deleted_by']}: {f['deleted_message']}",
                tone="coral",
            )
            if f["replacement"]:
                callout(
                    "Likely replaced",
                    f"{f['replacement']} (match score {f['score']})",
                    tone="green",
                )
            else:
                callout("No replacement", "No similar function found.", tone="gold")
            st.markdown("**Last known code**")
            st.code(f["last_code"], language="python")
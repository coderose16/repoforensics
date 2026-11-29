import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

import streamlit as st
from db.models import Session, Function, FunctionChange, Commit, Developer, File
from dashboard.theme import apply_theme, page_header, event_timeline

apply_theme()
page_header("Function Timeline", "The life of a function, one commit at a time.")

with Session() as s:
    funcs = s.query(Function, File).join(File, File.file_id == Function.file_id).all()
    labels = {f"{fi.path} :: {fn.name} (#{fn.function_id})": fn.function_id
              for fn, fi in funcs}
    if not labels:
        st.info("No functions yet. Run analyze.py first.")
        st.stop()

    choice = st.selectbox("Pick a function", list(labels))
    rows = (s.query(FunctionChange, Commit, Developer)
            .join(Commit, Commit.commit_id == FunctionChange.commit_id)
            .join(Developer, Developer.developer_id == Commit.developer_id)
            .filter(FunctionChange.function_id == labels[choice])
            .order_by(Commit.committed_at, Commit.commit_id.desc())
            .all())
    events = [{
        "kind": ch.change_type,
        "hash": c.hash[:7],
        "author": d.name,
        "date": c.committed_at.strftime("%d %b %Y, %H:%M"),
        "message": c.message,
    } for ch, c, d in rows]

c1, c2, c3 = st.columns(3)
c1.metric("Events", len(events))
c2.metric("Contributors", len({e["author"] for e in events}))
c3.metric("Status", "Deleted" if events and events[-1]["kind"] == "deleted" else "Alive")

st.markdown("### History")
event_timeline(events)

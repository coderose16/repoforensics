"""Shared look and feel for the RepoForensics dashboard.

Styling lives in dashboard/static/style.css (edit that file to change the design).
This module loads it and provides small HTML helpers built on the same classes.
"""
import html
import pathlib
import re

import streamlit as st

CSS_PATH = pathlib.Path(__file__).parent / "static" / "style.css"

TONES = {"green": "var(--green)", "gold": "var(--gold)", "blue": "var(--blue)",
         "violet": "var(--violet)", "coral": "var(--coral)"}


def _esc(text):
    return html.escape(str(text))


def _css():
    css = CSS_PATH.read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)  # drop comments
    return re.sub(r"\s+", " ", css).strip()           # one line, safe inside markdown


def apply_theme():
    """Call once near the top of every page (after st.set_page_config, if used)."""
    st.markdown(f"<style>{_css()}</style>", unsafe_allow_html=True)


def page_header(title, subtitle=""):
    """Big serif title. The last word is shown in green Playfair italic."""
    words = str(title).split()
    if len(words) > 1:
        title_html = f"{_esc(' '.join(words[:-1]))} <em>{_esc(words[-1])}</em>"
    else:
        title_html = f"<em>{_esc(title)}</em>"
    st.markdown(
        "<div class='rf-eyebrow'>RepoForensics</div>"
        f"<h1 class='rf-title'>{title_html}</h1>"
        f"<p class='rf-sub'>{_esc(subtitle)}</p>",
        unsafe_allow_html=True,
    )


def hero(headline, accent, text, chips=()):
    """Landing banner: headline + italic gold accent words + a line of text + small chips."""
    chips_html = "".join(f"<span class='rf-chip'>{_esc(c)}</span>" for c in chips)
    st.markdown(
        "<div class='rf-hero'>"
        f"<h2>{_esc(headline)} <em>{_esc(accent)}</em></h2>"
        f"<p>{_esc(text)}</p>"
        f"<div class='rf-chips'>{chips_html}</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def stat_card_html(label, value, tone="green", note=""):
    accent = TONES.get(tone, TONES["green"])
    note_html = f"<div class='rf-stat-note'>{_esc(note)}</div>" if note else ""
    return (f"<div class='rf-stat' style='--accent:{accent}'>"
            f"<div class='rf-stat-label'>{_esc(label)}</div>"
            f"<div class='rf-stat-value'>{_esc(value)}</div>{note_html}</div>")


def stat_cards(cards):
    """cards: list of (label, value, tone, note). Renders a responsive row of cards."""
    inner = "".join(stat_card_html(*c) for c in cards)
    st.markdown(f"<div class='rf-stats'>{inner}</div>", unsafe_allow_html=True)


def risk_badge(level):
    """HTML for a HIGH / MED / LOW pill. Use inside st.markdown(..., unsafe_allow_html=True)."""
    level = str(level).upper()
    return f"<span class='rf-badge rf-{level.lower()}'>{_esc(level)}</span>"


def risk_list(items):
    """items: list of dicts with file, score (0-100), level, and optional detail."""
    rows = []
    for it in items:
        level = str(it["level"]).upper()
        score = max(0.0, min(100.0, float(it["score"])))
        detail = it.get("detail", "")
        detail = f"{_esc(detail)} · " if detail else ""
        rows.append(
            "<div class='rf-risk'><div class='rf-risk-top'>"
            f"<span class='rf-risk-file'>{_esc(it['file'])}</span>{risk_badge(level)}</div>"
            f"<div class='rf-bar'><div class='rf-bar-fill rf-fill-{level.lower()}' style='width:{score:.0f}%'></div></div>"
            f"<div class='rf-risk-detail'>{detail}score {score:.0f}</div></div>"
        )
    st.markdown("".join(rows), unsafe_allow_html=True)


def event_timeline(events):
    """events: list of dicts with keys kind, hash, author, date, message."""
    dot_colors = {"created": "#10b981", "modified": "#58a6ff", "deleted": "#ff7b72"}
    parts = ["<div style='margin:14px 0 6px 8px;padding-left:28px;border-left:1px solid rgba(16,185,129,.14);font-family:Inter,system-ui,sans-serif'>"]
    for e in events:
        kind = _esc(e["kind"])
        color = dot_colors.get(e["kind"], "#7b828c")
        parts.append(
            "<div style='position:relative;padding-bottom:24px'>"
            f"<div style='position:absolute;left:-33px;top:5px;width:9px;height:9px;border-radius:50%;background:{color}'></div>"
            "<div style='display:flex;gap:12px;align-items:baseline;flex-wrap:wrap'>"
            f"<span style='font-weight:600;font-size:.95rem;color:#f4f4f1;text-transform:capitalize'>{kind}</span>"
            f"<span style='font-family:JetBrains Mono,monospace;font-size:.76rem;color:#c4cbc7;background:#15171a;border:1px solid rgba(16,185,129,.14);border-radius:6px;padding:1px 7px'>{_esc(e['hash'])}</span>"
            f"<span style='color:#7d8c85;font-size:.84rem'>{_esc(e['author'])} · {_esc(e['date'])}</span>"
            "</div>"
            f"<div style='color:#c4cbc7;font-size:.98rem;margin-top:4px'>{_esc(e['message'])}</div>"
            "</div>"
        )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)

def callout(label, text, tone="gold"):
    """A slim highlighted banner, e.g. callout('Code fossil found', 'greet, deleted in 8017575')."""
    tone = tone if tone in TONES else "gold"
    st.markdown(
        f"<div class='rf-callout rf-tone-{tone}'><b>{_esc(str(label).upper())}</b>{_esc(text)}</div>",
        unsafe_allow_html=True,
    )
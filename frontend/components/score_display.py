from html import escape
from typing import Any, Dict

import streamlit as st

from frontend.components._helpers import get_score_color


COMPONENTS = [
    ("Formatting", "formatting", 20),
    ("Keywords & Skills", "keywords", 25),
    ("Content Quality", "content", 25),
    ("Skill Validation", "skill_validation", 15),
    ("ATS Compatibility", "ats_compatibility", 15),
]


def display_overall_score(analysis: Dict[str, Any]) -> None:
    """Display the overall ATS score in a prominent hero card."""
    score = float(analysis.get("ATS_score", analysis.get("ats_score", 0)))
    interpretation = escape(str(analysis.get("interpretation", "") or ""))
    text_color, bg_color = get_score_color(score)

    st.markdown("## Analysis results")

    st.markdown(
        f"""
        <div class="ats-score-hero">
            <div class="ats-score-label">YOUR OVERALL ATS SCORE</div>
            <div class="ats-score-number" style="color:{text_color}">
                {score:.0f}<span>/100</span>
            </div>
            <div class="ats-score-track">
                <div class="ats-score-fill"
                     style="width:{min(max(score, 0), 100):.1f}%;
                            background:{text_color};"></div>
            </div>
            <div class="ats-score-interpretation">{interpretation}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def display_score_breakdown(analysis: Dict[str, Any]) -> None:
    """Display component scores using native Streamlit progress bars."""
    component_scores = analysis.get("component_scores") or {}

    st.markdown("### Score breakdown")
    st.caption("Your resume score across five evaluation dimensions.")

    left, right = st.columns(2)

    for index, (label, key, max_score) in enumerate(COMPONENTS):
        value = float(component_scores.get(key, 0) or 0)
        percentage = value / max_score if max_score else 0
        progress = min(max(percentage, 0.0), 1.0)

        with left if index % 2 == 0 else right:
            st.markdown(f"**{label}**")
            st.progress(progress)
            st.caption(f"{value:.0f} / {max_score} points")

"""
Meridian Industrial Components Ltd - GHG Inventory Review
As-reported vs corrected emissions dashboard.

Prepared for the Enistic Sustainability Analyst assessment.
All figures derive from the supplied FY2024/25 data sheet. Corrections reflect
GHG Protocol scope rules, PPN 006 reporting requirements, and current DEFRA factors.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ----------------------------------------------------------------------------
# Page config and styling
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Meridian GHG Inventory Review",
    page_icon="\U0001F33F",
    layout="wide",
)

NAVY = "#1F3864"
GREEN = "#2E7D5B"
AMBER = "#C8860D"
RED = "#B23A48"
GREY = "#8A8F98"
CAT_PALETTE = ["#1F3864", "#2E7D5B", "#C8860D", "#5B8DB8", "#7A9E7E",
               "#B23A48", "#A88B4C", "#C9CDD2"]

st.markdown(
    f"""
    <style>
    .block-container {{ padding-top: 2rem; padding-bottom: 2rem; max-width: 1200px; }}
    h1, h2, h3 {{ color: {NAVY}; }}
    .tag {{ display:inline-block; padding:2px 10px; border-radius:12px;
            font-size:0.78rem; font-weight:600; color:white; }}
    .ok      {{ background:{GREEN}; }}
    .partial {{ background:{AMBER}; }}
    .missing {{ background:{RED}; }}
    .muted {{ color:{GREY}; font-size:0.85rem; }}
    .rec {{ border-left:4px solid {GREEN}; background:#F4F8F5; padding:10px 14px;
            margin-bottom:8px; border-radius:4px; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Sidebar - defensible assumptions
# ----------------------------------------------------------------------------
st.sidebar.header("Assumptions")
st.sidebar.caption(
    "The data sheet applies DEFRA 2020 factors to an FY2024/25 period. "
    "Scope 2 is recalculated on the current factor below."
)
factor_2020 = 545 / 2340
factor_2024 = st.sidebar.number_input(
    "Electricity factor 2024 (kgCO2e/kWh, location-based)",
    min_value=0.150, max_value=0.260, value=0.205, step=0.001, format="%.3f",
)
grid_mwh = 2340
st.sidebar.metric("Implied 2020 factor used in sheet", f"{factor_2020:.3f}")
st.sidebar.caption("Reporting period: 1 Apr 2024 to 31 Mar 2025.")

# ----------------------------------------------------------------------------
# Core figures (tCO2e)
# ----------------------------------------------------------------------------
s1_items = {
    "Natural gas combustion": 892,
    "Diesel vans": 34,
    "HVO HGVs": 8,
    "Contracted 3PL haulage": 89,   # misclassified -> Scope 3 Cat 4
    "Refrigerant R-410A": 31,
}
s1_reported = sum(s1_items.values())               # 1,054
s2_elec_reported = 545
td_losses = 47
s3_reported_total = 4230 + 210 + 156               # 4,596
reported_total = s1_reported + s2_elec_reported + td_losses + s3_reported_total

s2_elec_corrected = round(grid_mwh * factor_2024)
s1_corrected = s1_reported - 89
s3_corrected_total = 4230 + (210 + td_losses) + 89 + 156
corrected_total = s1_corrected + s2_elec_corrected + s3_corrected_total

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
st.title("Meridian Industrial Components Ltd")
st.markdown(
    "**GHG Inventory Review - as reported vs corrected**  \n"
    "<span class='muted'>FY2024/25 | Scope 1, 2 (location-based) and reported Scope 3 | "
    "Enistic candidate assessment</span>",
    unsafe_allow_html=True,
)
st.divider()

# ----------------------------------------------------------------------------
# KPI row
# ----------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Reported footprint", f"{reported_total:,.0f} tCO\u2082e")
c2.metric("Corrected footprint", f"{corrected_total:,.0f} tCO\u2082e",
          f"{corrected_total - reported_total:+,.0f}")
c3.metric("Scope 1 reclassified out", "89 tCO\u2082e", "to Scope 3 Cat 4")
c4.metric("Scope 2 factor correction", f"{s2_elec_corrected - s2_elec_reported:+,.0f} tCO\u2082e",
          "2020 -> 2024")
st.divider()

# ----------------------------------------------------------------------------
# Concentration - two pies
# ----------------------------------------------------------------------------
st.subheader("Where emissions concentrate")

pcol1, pcol2 = st.columns(2)

with pcol1:
    fig_scope = go.Figure(go.Pie(
        labels=["Scope 1", "Scope 2", "Scope 3"],
        values=[s1_corrected, s2_elec_corrected, s3_corrected_total],
        marker_colors=[NAVY, GREEN, AMBER],
        hole=0.45, sort=False,
        textinfo="label+percent", textfont_size=13,
        hovertemplate="%{label}: %{value:,.0f} tCO\u2082e<extra></extra>",
    ))
    fig_scope.update_layout(
        title="By scope", height=340, showlegend=False,
        margin=dict(t=46, b=10, l=10, r=10), font=dict(family="Arial"),
    )
    st.plotly_chart(fig_scope, width='stretch')

with pcol2:
    cat_labels = ["Purchased goods", "Natural gas", "Grid electricity",
                  "Fuel & energy (WTT+T&D)", "Employee commuting",
                  "Upstream transport (3PL)", "Fleet (vans+HGV)", "Refrigerant"]
    cat_values = [4230, 892, s2_elec_corrected, 210 + td_losses, 156, 89, 42, 31]
    fig_cat = go.Figure(go.Pie(
        labels=cat_labels, values=cat_values,
        marker_colors=CAT_PALETTE, hole=0.45, sort=True,
        direction="clockwise", textinfo="percent", textfont_size=12,
        pull=[0.06, 0, 0, 0, 0, 0, 0, 0],
        hovertemplate="%{label}: %{value:,.0f} tCO\u2082e<extra></extra>",
    ))
    fig_cat.update_layout(
        title="By source category", height=340,
        legend=dict(font=dict(size=11), orientation="v", x=1.0, y=0.5),
        margin=dict(t=46, b=10, l=10, r=10), font=dict(family="Arial"),
    )
    st.plotly_chart(fig_cat, width='stretch')

st.caption(
    "Scope 3 is ~77% of the footprint, and purchased goods alone is ~68%. "
    "That single category is the biggest reduction lever."
)
st.divider()

# ----------------------------------------------------------------------------
# By-scope comparison
# ----------------------------------------------------------------------------
st.subheader("Where the numbers move")

scopes = ["Scope 1", "Scope 2", "Scope 3"]
reported_by_scope = [s1_reported, s2_elec_reported + td_losses, s3_reported_total]
corrected_by_scope = [s1_corrected, s2_elec_corrected, s3_corrected_total]

fig = go.Figure()
fig.add_bar(name="As reported", x=scopes, y=reported_by_scope,
            marker_color=GREY, text=[f"{v:,.0f}" for v in reported_by_scope],
            textposition="outside")
fig.add_bar(name="Corrected", x=scopes, y=corrected_by_scope,
            marker_color=GREEN, text=[f"{v:,.0f}" for v in corrected_by_scope],
            textposition="outside")
fig.update_layout(
    barmode="group", height=360, plot_bgcolor="white",
    legend=dict(orientation="h", y=1.14, x=0),
    yaxis_title="tCO\u2082e", margin=dict(t=30, b=10, l=10, r=10),
    font=dict(family="Arial", color="#333"),
)
fig.update_yaxes(gridcolor="#EEE")
st.plotly_chart(fig, width='stretch')

st.markdown(
    "- **3PL haulage (89t):** contracted, so Scope 3 Cat 4, not Scope 1\n"
    "- **T&D losses (47t):** Scope 3 Cat 3, not Scope 2\n"
    f"- **Factor year:** Scope 2 recomputed at {factor_2024:.3f} kgCO\u2082e/kWh, "
    f"{s2_elec_reported}t to {s2_elec_corrected}t"
)
st.caption("Reclassifications are total-neutral. They fix where emissions sit, not the headline.")
st.divider()

# ----------------------------------------------------------------------------
# PPN 006 tracker
# ----------------------------------------------------------------------------
st.subheader("PPN 006 mandated Scope 3 categories")

ppn = [
    ("Cat 4", "Upstream transport & distribution", "Misfiled", "partial",
     "Data sits in Scope 1 (3PL haulage). Reclassify."),
    ("Cat 5", "Waste generated in operations", "Missing", "missing",
     "Not reported. Needs tonnage and treatment routes."),
    ("Cat 6", "Business travel", "Unquantified", "partial",
     "Activity data only (12,450 miles). No tCO\u2082e."),
    ("Cat 7", "Employee commuting", "Reported", "ok",
     "Survey-based, 156 tCO\u2082e. Compliant."),
    ("Cat 9", "Downstream transport & distribution", "Missing", "missing",
     "Not reported. Assess materiality."),
]
for code, name, status, cls, note in ppn:
    a, b, c = st.columns([1.2, 3.2, 5])
    a.markdown(f"**{code}**")
    b.markdown(name)
    c.markdown(f"<span class='tag {cls}'>{status}</span> &nbsp; "
               f"<span class='muted'>{note}</span>", unsafe_allow_html=True)
st.caption("Only Cat 7 is compliant. The CRP is not submittable as it stands.")
st.divider()

# ----------------------------------------------------------------------------
# Data quality log
# ----------------------------------------------------------------------------
st.subheader("Data quality log")

issues = pd.DataFrame(
    [
        ["Conversion factors", "DEFRA 2020 factors on an FY24/25 period",
         "Apply 2024 factors. Scope 2 overstated ~60t", "High"],
        ["Scope boundary", "3PL haulage (89t) in Scope 1",
         "Reclassify to Scope 3 Cat 4", "High"],
        ["Scope boundary", "T&D losses (47t) under Scope 2",
         "Move to Scope 3 Cat 3", "Medium"],
        ["Completeness", "Scope 3.4 marked not reported",
         "Populate from reclassified haulage", "High"],
        ["Completeness", "Business travel has miles but no tCO2e",
         "Convert. Cat 6 is mandatory", "High"],
        ["Consistency", "Fleet in km, travel in miles", "Standardise units", "Low"],
        ["Method quality", "Purchased goods (~68%) spend-based",
         "Move to supplier or activity data", "Medium"],
        ["Scope 2 method", "Market-based claimed as zero",
         "Verify REGO-backed tariff", "Medium"],
        ["Baseline / SECR", "No baseline year or intensity ratio",
         "Define baseline; add intensity metric", "Medium"],
    ],
    columns=["Area", "Issue", "Correct treatment", "Priority"],
)

def colour_priority(val):
    c = {"High": RED, "Medium": AMBER, "Low": GREY}.get(val, "#333")
    return f"color: {c}; font-weight: 600;"

st.dataframe(issues.style.map(colour_priority, subset=["Priority"]),
             width='stretch', hide_index=True)
st.divider()

# ----------------------------------------------------------------------------
# Recommendations
# ----------------------------------------------------------------------------
st.subheader("Recommendations")

recs = [
    "Re-baseline the inventory on current 2024 DEFRA factors.",
    "Reclassify 3PL haulage to Scope 3 Cat 4 and T&D losses to Cat 3.",
    "Prioritise supplier or activity data for purchased goods, the largest source at ~68%.",
    "Close the PPN 006 gaps: quantify business travel (Cat 6), collect waste (Cat 5) and downstream transport (Cat 9).",
    "Set a baseline year and add at least one SECR intensity ratio.",
    "Confirm the green tariff is REGO-backed before reporting market-based Scope 2 as zero.",
]
for i, r in enumerate(recs, 1):
    st.markdown(f"<div class='rec'><b>{i}.</b> {r}</div>", unsafe_allow_html=True)

st.caption(
    "Built for the Enistic Sustainability Analyst assessment. Figures are illustrative "
    "of the candidate's analysis and are not an audited inventory."
)

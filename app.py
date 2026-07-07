import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import time

# ─── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Working Capital Control Tower | Tesco",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── BRAND COLOURS ────────────────────────────────────────────────────────────
TESCO_BLUE  = "#00539F"
TESCO_RED   = "#E2231A"
DARK        = "#1C1C1C"
GREY        = "#5B6770"
GREEN       = "#2E7D52"
AMBER       = "#C98A0B"
BG_TINT     = "#F4F6F8"
WHITE       = "#FFFFFF"

# ─── GLOBAL CSS ───────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  .main {{ background:#FFFFFF; }}
  .block-container {{ padding-top:0.8rem; padding-bottom:1rem; }}
  h1,h2,h3 {{ color:{DARK}; }}
  .tesco-header {{
    background:linear-gradient(135deg,{TESCO_BLUE} 0%,#003D75 100%);
    color:white; padding:14px 22px; border-radius:10px; margin-bottom:18px;
  }}
  .exec-brief {{
    background:#FFFDF0; border:1px solid #E5D87A;
    border-left:5px solid {AMBER};
    border-radius:8px; padding:16px 20px; margin-bottom:18px; line-height:1.7;
  }}
  .kpi-card {{
    background:{WHITE}; border:1px solid #E3E7EA; border-radius:10px;
    padding:14px 16px; margin-bottom:10px;
  }}
  .kpi-label {{ font-size:11px; font-weight:700; color:{GREY}; text-transform:uppercase; letter-spacing:0.5px; }}
  .kpi-value {{ font-size:28px; font-weight:800; color:{DARK}; margin:2px 0; }}
  .kpi-delta-bad  {{ color:{TESCO_RED}; font-size:12px; font-weight:600; }}
  .kpi-delta-good {{ color:{GREEN};     font-size:12px; font-weight:600; }}
  .kpi-delta-warn {{ color:{AMBER};     font-size:12px; font-weight:600; }}
  .kpi-sub {{ font-size:11px; color:{GREY}; margin-top:2px; }}
  .insight-critical {{ background:#FBE7E6; border-left:4px solid {TESCO_RED};
    border-radius:6px; padding:12px 16px; margin-bottom:8px; }}
  .insight-warning  {{ background:#FCF3E5; border-left:4px solid {AMBER};
    border-radius:6px; padding:12px 16px; margin-bottom:8px; }}
  .insight-info     {{ background:#EAF1F8; border-left:4px solid {TESCO_BLUE};
    border-radius:6px; padding:12px 16px; margin-bottom:8px; }}
  .badge-critical {{ background:{TESCO_RED}; color:white; padding:2px 7px;
    border-radius:4px; font-size:10px; font-weight:800; letter-spacing:0.5px; }}
  .badge-warning  {{ background:{AMBER};     color:white; padding:2px 7px;
    border-radius:4px; font-size:10px; font-weight:800; letter-spacing:0.5px; }}
  .badge-info     {{ background:{TESCO_BLUE}; color:white; padding:2px 7px;
    border-radius:4px; font-size:10px; font-weight:800; letter-spacing:0.5px; }}
  .scenario-card {{
    background:{WHITE}; border:1px solid #E3E7EA; border-radius:10px;
    padding:16px; height:100%; margin-bottom:12px;
  }}
  .scenario-card-best {{
    background:{WHITE}; border:2px solid {AMBER}; border-radius:10px;
    padding:16px; height:100%; margin-bottom:12px;
  }}
  .action-high   {{ background:#FBE7E6; color:{TESCO_RED}; padding:3px 8px;
    border-radius:4px; font-size:11px; font-weight:800; }}
  .action-medium {{ background:#FCF3E5; color:{AMBER}; padding:3px 8px;
    border-radius:4px; font-size:11px; font-weight:800; }}
  .action-low    {{ background:#EFF6F1; color:{GREEN}; padding:3px 8px;
    border-radius:4px; font-size:11px; font-weight:800; }}
  .user-msg {{ background:{TESCO_BLUE}; color:white; padding:10px 14px;
    border-radius:12px 12px 2px 12px; margin:6px 0; margin-left:18%; font-size:14px; }}
  .ai-msg   {{ background:{BG_TINT}; color:{DARK}; padding:10px 14px;
    border:1px solid #E3E7EA; border-radius:12px 12px 12px 2px; margin:6px 0;
    margin-right:18%; font-size:14px; line-height:1.6; }}
  .quick-q {{ background:{BG_TINT}; border:1px solid #E3E7EA; border-radius:20px;
    padding:8px 14px; font-size:13px; color:{TESCO_BLUE}; cursor:pointer;
    margin:4px; display:inline-block; }}
  .section-label {{
    background:{TESCO_BLUE}; color:white; padding:6px 14px; border-radius:6px;
    font-size:12px; font-weight:700; letter-spacing:1px; margin-bottom:10px;
    display:inline-block;
  }}
  .stTabs [data-baseweb="tab-list"] {{ gap:4px; }}
  .stTabs [data-baseweb="tab"] {{
    background:{BG_TINT}; border-radius:8px 8px 0 0;
    padding:8px 18px; font-size:13px; font-weight:600; color:{GREY};
  }}
  .stTabs [aria-selected="true"] {{
    background:{TESCO_BLUE} !important; color:white !important;
  }}
</style>
""", unsafe_allow_html=True)

# ─── HEADER ───────────────────────────────────────────────────────────────────
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.markdown("""
    <div class='tesco-header'>
      <span style='font-size:22px;font-weight:800;'>🏪 Tesco Working Capital Control Tower</span><br>
      <span style='font-size:13px;opacity:0.85;'>AI-Powered Decision Intelligence Across the Retail Value Chain</span>
    </div>
    """, unsafe_allow_html=True)
with col_h2:
    st.markdown(f"""
    <div style='text-align:right;padding-top:10px;'>
      <span style='font-size:12px;color:{GREY};'>Last refreshed</span><br>
      <span style='font-size:14px;font-weight:700;color:{DARK};'>Today, 07:32 AM</span><br>
      <span style='font-size:12px;color:{GREY};'>Data as at 06 Jul 2026</span>
    </div>
    """, unsafe_allow_html=True)

# ─── MOCK DATA ────────────────────────────────────────────────────────────────
@st.cache_data
def get_kpis():
    return [
        {"label":"Days Inventory Outstanding",  "value":"31.4",  "unit":"days",   "delta":"▼ 1.8 days vs prior month",  "delta_dir":"good",  "sub":"Target: 28 days",   "dot":"🟡", "sparkline":[35.1,34.2,33.2,32.4,31.8,31.4]},
        {"label":"Total Inventory Value",        "value":"£2.41", "unit":"bn",     "delta":"▲ £30M vs prior month",      "delta_dir":"bad",   "sub":"Target: £2.20bn",   "dot":"🔴", "sparkline":[2.51,2.48,2.45,2.38,2.40,2.41]},
        {"label":"Estimated Excess Inventory",   "value":"£180",  "unit":"M",      "delta":"▼ £15M vs prior month",      "delta_dir":"good",  "sub":"Target: below £80M","dot":"🔴", "sparkline":[210,205,198,195,185,180]},
        {"label":"Waste %",                      "value":"1.8",   "unit":"%",      "delta":"▼ 0.3pts vs prior month",    "delta_dir":"good",  "sub":"Target: 1.5%",      "dot":"🟡", "sparkline":[2.4,2.3,2.2,2.1,1.9,1.8]},
        {"label":"Forecast Accuracy",            "value":"84.6",  "unit":"%",      "delta":"▲ 3.1pts vs prior month",    "delta_dir":"good",  "sub":"Target: 88.0%",     "dot":"🟡", "sparkline":[79.2,80.1,81.5,82.3,83.8,84.6]},
        {"label":"Days Payable Outstanding",     "value":"42.3",  "unit":"days",   "delta":"▼ 1.8 days vs prior month",  "delta_dir":"bad",   "sub":"Target: 45.0 days", "dot":"🟡", "sparkline":[44.8,44.5,44.1,43.5,42.8,42.3]},
        {"label":"Cash Conversion Cycle",        "value":"9.6",   "unit":"days",   "delta":"▼ 1.6 days vs prior month",  "delta_dir":"good",  "sub":"Target: 8 days",    "dot":"🟢", "sparkline":[12.1,11.8,11.2,10.8,10.1,9.6]},
        {"label":"Store Availability",           "value":"96.2",  "unit":"%",      "delta":"▲ 0.4pts vs prior month",    "delta_dir":"good",  "sub":"Target: 97.5%",     "dot":"🟡", "sparkline":[95.1,95.4,95.8,96.0,96.1,96.2]},
    ]

@st.cache_data
def get_insights():
    return [
        {"id":1,  "sev":"CRITICAL","cat":"Inventory",            "title":"Post-promotion excess in BWS — £18M residual stock uncleared",          "desc":"Beer, Wine & Spirits holding 62 days cover following Christmas promotion. 8,200 pallets across 6 DCs. Markdown trigger threshold breached 4 days ago.","date":"07 Jul","status":"Open"},
        {"id":2,  "sev":"CRITICAL","cat":"Inventory",            "title":"Seasonal/Gifting DIO at 62 days — 34 days above target",                 "desc":"£22M excess in Seasonal/Gifting across 813 stores. Season end in 18 days. Write-off risk at full cost if no action taken this week.","date":"07 Jul","status":"Open"},
        {"id":3,  "sev":"CRITICAL","cat":"Store Operations",      "title":"89 phantom inventory SKUs detected across 34 stores",                   "desc":"System shows stock on hand but zero sales for 5+ days. Estimated £680K in phantom stock blocking replenishment orders from firing. Recount alerts issued.","date":"07 Jul","status":"Open"},
        {"id":4,  "sev":"WARNING", "cat":"Inventory",            "title":"142 stores above DIO target for 3+ consecutive weeks",                  "desc":"Concentrated in Hypermarket format, South East region. Average DIO variance: +6.2 days. Total excess estimated at £31M.","date":"06 Jul","status":"In Review"},
        {"id":5,  "sev":"WARNING", "cat":"Planning",             "title":"Chilled Dairy forecast accuracy declined 4.2pts this week",             "desc":"Demand signal degraded following promotional uplift revision. 34 SKUs below 75% accuracy. Replenishment orders at risk of over-ordering.","date":"05 Jul","status":"In Review"},
        {"id":6,  "sev":"WARNING", "cat":"Planning",             "title":"Summer BBQ OTB 18% above demand model — no supplier funding confirmed",  "desc":"Buyer committed £4.2M above model recommendation for Summer BBQ range. Promotional funding not yet confirmed. Overbuy risk flagged.","date":"06 Jul","status":"Open"},
        {"id":7,  "sev":"WARNING", "cat":"Store Operations",      "title":"Express par levels 22% above current demand velocity",                  "desc":"812 Express stores carrying excess safety stock set at pre-2023 demand levels. Format par-level engine recommends reduction. Release: £8.4M.","date":"05 Jul","status":"In Review"},
        {"id":8,  "sev":"WARNING", "cat":"Finance & Procurement", "title":"Early payments made without discount check on 312 invoices this week",  "desc":"Payment Agent flagged £4.1M in invoices paid early without checking discount availability. Discount income foregone: est. £82K.","date":"06 Jul","status":"Open"},
        {"id":9,  "sev":"WARNING", "cat":"Planning",             "title":"42% of Back-to-School NPIs underperforming in Weeks 1–2",               "desc":"ML NPI predictor flagged 29 of 68 NPIs as high-risk before launch. 24 now confirmed underperforming. Delist review recommended.","date":"06 Jul","status":"In Review"},
        {"id":10, "sev":"INFO",    "cat":"Inventory",            "title":"Frozen category MEIO rebalance taking effect — DIO down 3.1 days",      "desc":"Network Inventory Optimizer rebalance actioned 12 days ago. Frozen DIO reduced. 4 DCs show improved balance vs store demand.","date":"04 Jul","status":"Monitoring"},
        {"id":11, "sev":"INFO",    "cat":"Store Operations",      "title":"Store Inventory Copilot adoption at 68% — above Phase 1 target",        "desc":"1,847 of 2,720 eligible store managers used the Copilot in last 7 days. Average 3.2 questions per session. Override rate down 14%.","date":"04 Jul","status":"Monitoring"},
        {"id":12, "sev":"INFO",    "cat":"Finance & Procurement", "title":"3-Way Match auto-resolution improved to 71% straight-through",          "desc":"ML classifier retrained on 14 months of data. Straight-through rate up from 58%. Exception queue reduced 31%.","date":"02 Jul","status":"Monitoring"},
    ]

@st.cache_data
def get_actions():
    return pd.DataFrame([
        {"Priority":"High",  "Action":"Trigger markdown on BWS post-promo excess — 8,200 pallets, 6 DCs","Owner":"Head of Commercial","Deadline":"09-Jul","Status":"In Progress","WC Impact":"£18.0M released","Progress":35},
        {"Priority":"High",  "Action":"Trigger markdown — Seasonal/Gifting, 18 days to season end","Owner":"Commercial / Category Lead","Deadline":"08-Jul","Status":"Not Started","WC Impact":"Avoids £22M write-off","Progress":0},
        {"Priority":"High",  "Action":"Issue recount alerts for 89 phantom SKUs across 34 stores","Owner":"Head of Stores","Deadline":"08-Jul","Status":"In Progress","WC Impact":"£680K replenishment fix","Progress":60},
        {"Priority":"High",  "Action":"Delist 29 underperforming Back-to-School NPIs, halt replenishment","Owner":"Category Manager — GM","Deadline":"10-Jul","Status":"Not Started","WC Impact":"£3.2M inventory release","Progress":0},
        {"Priority":"Medium","Action":"Reduce Express par levels per Format Par-Level Engine output","Owner":"Head of Replenishment","Deadline":"14-Jul","Status":"In Progress","WC Impact":"£8.4M WC release","Progress":25},
        {"Priority":"Medium","Action":"Review Summer BBQ OTB — reduce 18% to align with demand model","Owner":"Buyer — Fresh & Seasonal","Deadline":"11-Jul","Status":"Not Started","WC Impact":"£4.2M overbuy prevented","Progress":0},
        {"Priority":"Medium","Action":"Rebalance Chilled Dairy allocation post-promo forecast revision","Owner":"Demand Planner","Deadline":"09-Jul","Status":"In Progress","WC Impact":"Forecast accuracy +4pts","Progress":45},
        {"Priority":"Medium","Action":"Activate Payment Agent for 312 invoices with discount opportunities","Owner":"Finance / Treasury","Deadline":"10-Jul","Status":"Not Started","WC Impact":"£82K discount income","Progress":0},
        {"Priority":"Low",   "Action":"Coach 142 High Risk stores — Regional Operations Manager calls","Owner":"Head of Distribution","Deadline":"15-Jul","Status":"Monitoring","WC Impact":"£31M excess reduction","Progress":15},
        {"Priority":"Low",   "Action":"ML Store Clustering — action 24 stores flagged for cluster migration","Owner":"Head of Range Planning","Deadline":"21-Jul","Status":"Not Started","WC Impact":"Assortment accuracy uplift","Progress":0},
    ])

# ─── SPARKLINE HELPER ─────────────────────────────────────────────────────────
def sparkline_fig(data, color, reverse_good=False):
    trend = "up" if data[-1] > data[0] else "down"
    line_color = color
    fig = go.Figure(go.Scatter(
        y=data, mode="lines", fill="tozeroy",
        line=dict(color=line_color, width=2),
        fillcolor=line_color.replace(")", ",0.15)").replace("rgb", "rgba") if "rgb" in line_color else line_color + "26"
    ))
    fig.update_layout(margin=dict(l=0,r=0,t=0,b=0), height=40,
                      xaxis=dict(visible=False), yaxis=dict(visible=False),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      showlegend=False)
    return fig

# ─── COMPUTE SCENARIO ────────────────────────────────────────────────────────
def compute_scenario(dio_pct, ss_pct, promo_pct, sku_pct):
    base = 2410  # £M total inventory
    release = base * (dio_pct/100*0.35 + ss_pct/100*0.22 + promo_pct/100*0.18 + sku_pct/100*0.08)
    new_dio   = round(max(31.4 * (1 - dio_pct/100 * 0.5), 20), 1)
    new_waste = round(max(1.8  * (1 - promo_pct/100 * 0.12), 1.0), 1)
    new_acc   = round(min(84.6 + promo_pct * 0.06, 96.0), 1)
    new_ccc   = round(max(9.6  - dio_pct * 0.08, 4.0), 1)
    weeks     = list(range(1, 14))
    trajectory = [2410 - release*(w/13)**0.7 for w in weeks]
    return {"release": round(release), "new_dio": new_dio, "new_waste": new_waste,
            "new_acc": new_acc, "new_ccc": new_ccc, "weeks": weeks, "trajectory": trajectory}

# ─── TABS ─────────────────────────────────────────────────────────────────────
tabs = st.tabs([
    "🏠 Command Centre",
    "💡 Insights",
    "✅ Action Tracker",
    "🔮 Scenario Simulator",
    "🤖 Ask Tesco AI"
])

kpis    = get_kpis()
insights= get_insights()
actions = get_actions()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — COMMAND CENTRE
# ══════════════════════════════════════════════════════════════════════════════
with tabs[0]:

    # AI Executive Briefing
    st.markdown("""
    <div class='exec-brief'>
      <b>🌅 Good morning. Here is your Working Capital briefing for 07 July 2026.</b><br><br>
      Net inventory value has increased £30M over the past 30 days to <b>£2.41bn</b>, with estimated excess
      inventory at <b>£180M</b> — still <b>£100M above the target threshold</b>. DIO has improved
      1.8 days to <b>31.4 days</b> but remains 3.4 days above the 28-day target. Three converging risks require
      your attention this week:<br><br>
      &nbsp;&nbsp;• <b>BWS post-promotion residual</b> of £18M is uncleared — markdown trigger was breached 4 days ago;<br>
      &nbsp;&nbsp;• <b>Seasonal/Gifting</b> is holding £22M at 62 days DIO with only 18 days to season end — write-off risk at full cost; and<br>
      &nbsp;&nbsp;• <b>89 phantom inventory SKUs</b> across 34 stores are blocking £680K of replenishment orders from firing.<br><br>
      I recommend the <b>Markdown & Clearance</b> scenario, which addresses all three inventory excess levers and is
      projected to release <b>£43M in working capital</b> within 30 days. Go to the <b>Scenario Simulator</b> to adjust levers and validate.
    </div>
    """, unsafe_allow_html=True)

    # Quick action buttons
    qc1,qc2,qc3,qc4 = st.columns(4)
    with qc1:
        st.button("🔍 Review Critical Insights", use_container_width=True)
    with qc2:
        st.button("📊 Open Scenario Simulator", use_container_width=True)
    with qc3:
        st.button("✅ View Action Tracker", use_container_width=True)
    with qc4:
        st.button("🤖 Ask Tesco AI", use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-label'>KEY PERFORMANCE INDICATORS</div>", unsafe_allow_html=True)

    # KPI cards — 4 per row
    for row in range(2):
        cols = st.columns(4)
        for col_idx, kpi in enumerate(kpis[row*4:(row+1)*4]):
            with cols[col_idx]:
                delta_cls = {"good":"kpi-delta-good","bad":"kpi-delta-bad","warn":"kpi-delta-warn"}[kpi["delta_dir"]]
                st.markdown(f"""
                <div class='kpi-card'>
                  <div class='kpi-label'>{kpi["dot"]} {kpi["label"]}</div>
                  <div class='kpi-value'>{kpi["value"]}<span style='font-size:16px;font-weight:500;color:{GREY};'> {kpi["unit"]}</span></div>
                  <div class='{delta_cls}'>{kpi["delta"]}</div>
                  <div class='kpi-sub'>{kpi["sub"]}</div>
                </div>
                """, unsafe_allow_html=True)
                # Sparkline
                spark_color = {"good": GREEN, "bad": TESCO_RED, "warn": AMBER}[kpi["delta_dir"]]
                fig_s = go.Figure(go.Scatter(
                    y=kpi["sparkline"], mode="lines",
                    line=dict(color=spark_color, width=2)
                ))
                fig_s.update_layout(margin=dict(l=0,r=0,t=0,b=0), height=35,
                    xaxis=dict(visible=False), yaxis=dict(visible=False),
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_s, use_container_width=True, config={"displayModeBar":False})

    st.markdown("<br>", unsafe_allow_html=True)

    # Two charts side by side
    ch1, ch2 = st.columns([1.4,1])

    with ch1:
        st.markdown("<div class='section-label'>DIO BY CATEGORY — VARIANCE VS TARGET</div>", unsafe_allow_html=True)
        cats = ["Fresh Produce","Bakery","Chilled Dairy","Frozen","Ambient Grocery",
                "Health & Beauty","Beers Wine Spirits","Seasonal / Gifting"]
        variances = [1.2, 0.8, 3.4, 2.1, 1.8, 5.6, 18.4, 34.1]
        colors = [TESCO_RED if v>10 else AMBER if v>2 else GREEN for v in variances]
        fig_cat = go.Figure(go.Bar(
            x=variances, y=cats, orientation="h",
            marker_color=colors,
            text=[f"+{v:.1f}d" for v in variances], textposition="outside"
        ))
        fig_cat.add_vline(x=0, line_color=GREY, line_width=1)
        fig_cat.update_layout(
            xaxis_title="DIO Variance vs Target (days)",
            height=320, margin=dict(t=10,b=10,l=0,r=60),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    with ch2:
        st.markdown("<div class='section-label'>STORE DIO STATUS — FORMAT MIX</div>", unsafe_allow_html=True)
        fig_pie = go.Figure(go.Pie(
            labels=["🔴 High Risk","🟡 Watch","🟢 On Target"],
            values=[142, 287, 384],
            hole=0.5,
            marker_colors=[TESCO_RED, AMBER, GREEN]
        ))
        fig_pie.update_layout(height=320, margin=dict(t=10,b=10),
                               paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_pie, use_container_width=True)

    # Active Insights preview
    st.markdown("<div class='section-label'>ACTIVE INSIGHTS — TOP PRIORITIES</div>", unsafe_allow_html=True)
    critical_insights = [i for i in insights if i["sev"]=="CRITICAL"][:3]
    for ins in critical_insights:
        st.markdown(f"""
        <div class='insight-critical'>
          <span class='badge-critical'>CRITICAL</span>
          <span style='font-size:11px;color:{GREY};margin-left:8px;'>{ins["cat"]}  ·  {ins["date"]}  ·  {ins["status"]}</span><br>
          <b style='font-size:13px;'>{ins["title"]}</b><br>
          <span style='font-size:12px;color:{GREY};'>{ins["desc"]}</span>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — INSIGHTS
# ══════════════════════════════════════════════════════════════════════════════
with tabs[1]:
    st.markdown("### 💡 AI Insight Engine")
    st.caption("Automatically surfaces critical risks across inventory, planning, store operations and finance. Updated daily.")

    # Filter bar
    f1, f2, f3 = st.columns([1.5,1.5,2])
    with f1:
        sev_filter = st.selectbox("Severity", ["All Severities","CRITICAL","WARNING","INFO"], key="sev_f")
    with f2:
        cat_filter = st.selectbox("Category",
            ["All Categories","Inventory","Planning","Store Operations","Finance & Procurement"], key="cat_f")
    with f3:
        stat_filter = st.selectbox("Status",
            ["All Statuses","Open","In Review","Monitoring"], key="stat_f")

    filtered = insights
    if sev_filter != "All Severities":
        filtered = [i for i in filtered if i["sev"] == sev_filter]
    if cat_filter != "All Categories":
        filtered = [i for i in filtered if i["cat"] == cat_filter]
    if stat_filter != "All Statuses":
        filtered = [i for i in filtered if i["status"] == stat_filter]

    # Count badges
    n_crit = sum(1 for i in filtered if i["sev"]=="CRITICAL")
    n_warn = sum(1 for i in filtered if i["sev"]=="WARNING")
    n_info = sum(1 for i in filtered if i["sev"]=="INFO")
    st.markdown(f"""
    <span style='font-size:13px;'><b>{len(filtered)}</b> insights shown &nbsp;
    <span class='badge-critical'>{n_crit} CRITICAL</span> &nbsp;
    <span class='badge-warning'>{n_warn} WARNING</span> &nbsp;
    <span class='badge-info'>{n_info} INFO</span></span>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # Group by category
    all_cats = list(dict.fromkeys(i["cat"] for i in filtered))
    for cat in all_cats:
        cat_items = [i for i in filtered if i["cat"]==cat]
        n_c = sum(1 for i in cat_items if i["sev"]=="CRITICAL")
        n_w = sum(1 for i in cat_items if i["sev"]=="WARNING")
        st.markdown(f"""
        <b style='font-size:15px;'>{cat}</b>
        &nbsp;<span style='font-size:12px;color:{GREY};'>{len(cat_items)} insights</span>
        {"&nbsp;<span class='badge-critical'>"+str(n_c)+" critical</span>" if n_c else ""}
        {"&nbsp;<span class='badge-warning'>"+str(n_w)+" warning</span>" if n_w else ""}
        <hr style='margin:6px 0;border-color:#E3E7EA;'>
        """, unsafe_allow_html=True)
        for ins in cat_items:
            sev_lower = ins["sev"].lower()
            badge_cls = {"CRITICAL":"badge-critical","WARNING":"badge-warning","INFO":"badge-info"}[ins["sev"]]
            div_cls   = {"CRITICAL":"insight-critical","WARNING":"insight-warning","INFO":"insight-info"}[ins["sev"]]
            status_color = {"Open": TESCO_RED, "In Review": AMBER, "Monitoring": GREEN}.get(ins["status"], GREY)
            st.markdown(f"""
            <div class='{div_cls}'>
              <span class='{badge_cls}'>{ins["sev"]}</span>
              <span style='font-size:11px;color:{GREY};margin-left:8px;'>{ins["date"]}</span>
              <span style='font-size:11px;font-weight:700;color:{status_color};margin-left:8px;'>● {ins["status"]}</span><br>
              <b style='font-size:13px;'>{ins["title"]}</b><br>
              <span style='font-size:12px;color:{GREY};'>{ins["desc"]}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — ACTION TRACKER
# ══════════════════════════════════════════════════════════════════════════════
with tabs[2]:
    st.markdown("### ✅ Action Tracker")
    st.caption("Every approved decision has an owner, a deadline and a full audit trail.")

    a1, a2, a3 = st.columns(3)
    with a1:
        p_filt = st.multiselect("Priority", ["High","Medium","Low"], default=["High","Medium","Low"], key="a_prio")
    with a2:
        s_filt = st.multiselect("Status", ["Not Started","In Progress","Monitoring","Complete"],
                                default=["Not Started","In Progress","Monitoring"], key="a_stat")
    with a3:
        search = st.text_input("Search actions", placeholder="e.g. markdown, BWS, forecast...", key="a_srch")

    df_a = actions[actions["Priority"].isin(p_filt) & actions["Status"].isin(s_filt)]
    if search:
        df_a = df_a[df_a["Action"].str.contains(search, case=False)]

    # Summary row
    n_ns = len(df_a[df_a["Status"]=="Not Started"])
    n_ip = len(df_a[df_a["Status"]=="In Progress"])
    n_mo = len(df_a[df_a["Status"]=="Monitoring"])
    t1,t2,t3,t4 = st.columns(4)
    t1.metric("Total Actions", len(df_a))
    t2.metric("Not Started",   n_ns,  delta=None)
    t3.metric("In Progress",   n_ip,  delta=None)
    t4.metric("Monitoring",    n_mo,  delta=None)

    st.markdown("<br>", unsafe_allow_html=True)

    for _, row in df_a.iterrows():
        r1, r2, r3, r4, r5 = st.columns([0.7, 3.8, 1.4, 1.2, 0.8])
        prio_cls = {"High":"action-high","Medium":"action-medium","Low":"action-low"}[row["Priority"]]
        stat_color = {"Not Started": GREY, "In Progress": TESCO_BLUE,
                      "Monitoring": AMBER, "Complete": GREEN}.get(row["Status"], GREY)
        with r1:
            st.markdown(f"<span class='{prio_cls}'>{row['Priority']}</span>", unsafe_allow_html=True)
        with r2:
            st.markdown(f"<b style='font-size:13px;'>{row['Action']}</b><br>"
                        f"<span style='font-size:11px;color:{GREY};'>Owner: {row['Owner']}</span>",
                        unsafe_allow_html=True)
        with r3:
            st.markdown(f"<span style='font-size:12px;color:{GREY};'>Due: {row['Deadline']}</span><br>"
                        f"<b style='font-size:12px;color:{GREEN};'>{row['WC Impact']}</b>",
                        unsafe_allow_html=True)
        with r4:
            st.markdown(f"<span style='font-size:12px;font-weight:700;color:{stat_color};'>● {row['Status']}</span>",
                        unsafe_allow_html=True)
            st.progress(row["Progress"] / 100)
        with r5:
            st.button("Review →", key=f"act_{row.name}")
        st.markdown("<hr style='margin:4px 0;border-color:#F0F0F0;'>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — SCENARIO SIMULATOR
# ══════════════════════════════════════════════════════════════════════════════
with tabs[3]:
    st.markdown("### 🔮 Scenario Builder & Simulator")
    st.caption("Model inventory optimisation scenarios and see their real-time working capital impact.")

    # Pre-built scenario cards
    st.markdown("<div class='section-label'>SCENARIO RECOMMENDATIONS</div>", unsafe_allow_html=True)
    sc1, sc2, sc3 = st.columns(3)

    with sc1:
        st.markdown(f"""
        <div class='scenario-card'>
          <b>Markdown & Clearance Only</b><br>
          <span style='font-size:12px;color:{GREY};'>Clear post-promo and seasonal excess through targeted markdowns</span><br><br>
          <b style='color:{TESCO_BLUE};'>DIO</b>: 31.4 → 29.1 days &nbsp;
          <b style='color:{TESCO_BLUE};'>WC Gain</b>: +£65M<br>
          <b style='color:{TESCO_BLUE};'>Waste Risk</b>: Reduced ↓<br><br>
          <span style='font-size:11px;background:#EFF6F1;color:{GREEN};padding:3px 8px;border-radius:4px;'>Low margin erosion risk · Fast acting</span>
        </div>
        """, unsafe_allow_html=True)

    with sc2:
        st.markdown(f"""
        <div class='scenario-card'>
          <b>Replenishment Policy Optimisation</b><br>
          <span style='font-size:12px;color:{GREY};'>Reduce safety stock and par levels across 813 stores</span><br><br>
          <b style='color:{TESCO_BLUE};'>DIO</b>: 31.4 → 27.8 days &nbsp;
          <b style='color:{TESCO_BLUE};'>WC Gain</b>: +£88M<br>
          <b style='color:{TESCO_BLUE};'>Availability Risk</b>: Moderate<br><br>
          <span style='font-size:11px;background:#FCF3E5;color:{AMBER};padding:3px 8px;border-radius:4px;'>Medium complexity · 6–8 weeks to full impact</span>
        </div>
        """, unsafe_allow_html=True)

    with sc3:
        st.markdown(f"""
        <div class='scenario-card-best'>
          <b>Combined Strategy</b> <span style='background:{AMBER};color:white;padding:2px 7px;border-radius:4px;font-size:11px;font-weight:800;'>⭐ RECOMMENDED</span><br>
          <span style='font-size:12px;color:{GREY};'>Markdowns + replenishment optimisation + payment timing</span><br><br>
          <b style='color:{TESCO_BLUE};'>DIO</b>: 31.4 → 26.2 days &nbsp;
          <b style='color:{TESCO_BLUE};'>WC Gain</b>: +£142M<br>
          <b style='color:{TESCO_BLUE};'>CCC</b>: 9.6 → 7.1 days<br><br>
          <span style='font-size:11px;background:#EFF6F1;color:{GREEN};padding:3px 8px;border-radius:4px;'>✓ Threshold met · Highest projected cash recovery</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><div class='section-label'>SIMULATION WORKSPACE — ADJUST LEVERS</div>", unsafe_allow_html=True)

    sim1, sim2 = st.columns([1, 1.4])

    with sim1:
        st.markdown(f"<b style='color:{GREY};font-size:12px;letter-spacing:0.5px;'>ADJUST LEVERS</b>", unsafe_allow_html=True)
        dio_pct   = st.slider("DIO Reduction Target (%)",    0, 40, 15, key="s_dio",   help="% reduction in average store DIO")
        ss_pct    = st.slider("Safety Stock Reduction (%)",  0, 30, 12, key="s_ss",    help="% reduction in safety stock across the network")
        promo_pct = st.slider("Promo Forecast Accuracy (%)", 0, 30, 10, key="s_promo", help="% improvement in promotional uplift accuracy")
        sku_pct   = st.slider("SKU Rationalisation (%)",     0, 20,  8, key="s_sku",   help="% of tail SKUs delisted or regionalised")

        sc = compute_scenario(dio_pct, ss_pct, promo_pct, sku_pct)
        st.markdown(f"""
        <br>
        <div style='background:{BG_TINT};border-radius:10px;padding:16px;border:1px solid #E3E7EA;'>
          <b style='font-size:13px;color:{GREY};'>SIMULATED IMPACT</b><br><br>
          <div style='display:flex;gap:20px;flex-wrap:wrap;'>
            <div><div style='font-size:11px;color:{GREY};'>WC Released</div>
              <div style='font-size:24px;font-weight:800;color:{GREEN};'>+£{sc["release"]}M</div></div>
            <div><div style='font-size:11px;color:{GREY};'>New DIO</div>
              <div style='font-size:24px;font-weight:800;color:{TESCO_BLUE};'>{sc["new_dio"]}d</div></div>
            <div><div style='font-size:11px;color:{GREY};'>New CCC</div>
              <div style='font-size:24px;font-weight:800;color:{TESCO_BLUE};'>{sc["new_ccc"]}d</div></div>
          </div><br>
          <div style='display:flex;gap:20px;flex-wrap:wrap;'>
            <div><div style='font-size:11px;color:{GREY};'>Waste %</div>
              <div style='font-size:18px;font-weight:700;color:{GREEN};'>{sc["new_waste"]}%</div></div>
            <div><div style='font-size:11px;color:{GREY};'>Forecast Accuracy</div>
              <div style='font-size:18px;font-weight:700;color:{GREEN};'>{sc["new_acc"]}%</div></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with sim2:
        st.markdown(f"<b style='color:{GREY};font-size:12px;letter-spacing:0.5px;'>13-WEEK INVENTORY TRAJECTORY</b>", unsafe_allow_html=True)
        fig_traj = go.Figure()
        # Current trajectory (flat with small drift)
        current = [2410 + i*1.5 for i in range(13)]
        fig_traj.add_trace(go.Scatter(
            x=sc["weeks"], y=current, name="Current Trajectory",
            line=dict(color=TESCO_RED, width=2, dash="dot"), mode="lines"
        ))
        # Simulated trajectory
        fig_traj.add_trace(go.Scatter(
            x=sc["weeks"], y=sc["trajectory"], name="With Scenario",
            line=dict(color=GREEN, width=3), mode="lines",
            fill="tonexty", fillcolor="rgba(46,125,82,0.08)"
        ))
        fig_traj.add_hline(y=2200, line_dash="dash", line_color=AMBER,
                            annotation_text="Target: £2.20bn", annotation_position="bottom right")
        fig_traj.update_layout(
            xaxis_title="Week", yaxis_title="Inventory Value (£M)",
            height=360, margin=dict(t=10,b=10),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            yaxis=dict(range=[2050, 2500])
        )
        st.plotly_chart(fig_traj, use_container_width=True)

        c1,c2 = st.columns(2)
        with c1:
            st.button("💾 Save Scenario", use_container_width=True)
        with c2:
            st.button("📤 Export to Excel", use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — ASK TESCO AI
# ══════════════════════════════════════════════════════════════════════════════
with tabs[4]:
    st.markdown("### 🤖 Ask Tesco AI")
    st.caption("Your conversational AI that knows your entire working capital and inventory position. Ask anything in plain English.")

    # Check for API key
    has_key = "ANTHROPIC_API_KEY" in st.secrets if hasattr(st, 'secrets') else False
    try:
        _test = st.secrets["ANTHROPIC_API_KEY"]
        has_key = True
    except:
        has_key = False

    SYSTEM_PROMPT = f"""You are Tesco's Working Capital AI assistant, with full knowledge of Tesco's current 
inventory and working capital position as of July 2026. Here is the current state:

KEY METRICS:
- Days Inventory Outstanding (DIO): 31.4 days (target: 28 days, prior: 33.2 days)
- Total Inventory Value: £2.41bn (target: £2.20bn)
- Estimated Excess Inventory: £180M (target: below £80M)
- Waste %: 1.8% (target: 1.5%)
- Forecast Accuracy: 84.6% (target: 88%)
- Days Payable Outstanding (DPO): 42.3 days (target: 45 days)
- Cash Conversion Cycle (CCC): 9.6 days (target: 8 days)
- Store Availability: 96.2% (target: 97.5%)

TOP CRITICAL ISSUES:
1. BWS post-promo excess: £18M, 62 days DIO, 8,200 pallets across 6 DCs — markdown trigger breached 4 days ago
2. Seasonal/Gifting: £22M excess, 62 days DIO, 18 days to season end — write-off risk
3. 89 phantom inventory SKUs across 34 stores blocking £680K in replenishment orders
4. 142 stores above DIO target for 3+ consecutive weeks (avg +6.2 days)
5. Summer BBQ OTB 18% above demand model with no supplier funding confirmed (£4.2M risk)

TOP ACTIONS:
- Trigger markdown on BWS (£18M release potential)
- Trigger markdown on Seasonal/Gifting before season end (avoids £22M write-off)
- Issue recount alerts for 89 phantom SKUs
- Reduce Express par levels (£8.4M release potential)
- Delist 29 underperforming Back-to-School NPIs (£3.2M release)

18 ANALYTICS SOLUTIONS available include: AI-Driven OTB Engine, Long-Range Demand Signal, ML Store Clustering, 
AI-Driven Assortment Planning, Payment Agent, Intelligent 3-Way Match, Intelligent Demand Forecasting, 
Inventory Policy Optimizer, Network Inventory Optimizer (MEIO), Promotion Planning Optimizer, 
Markdown Optimization Engine, SKU Rationalization, Smart Replenishment, Inventory Rebalancing, 
Store DIO Scorecard, Store Inventory Copilot (GenAI), Phantom Inventory Detector, Working Capital Control Tower.

SCENARIO ANALYSIS:
- Combined Strategy scenario projects £142M working capital release over 13 weeks
- This would bring DIO from 31.4 to 26.2 days and CCC from 9.6 to 7.1 days

Respond concisely and in plain English. Always reference specific £ values, days and percentages from 
the data above. Keep responses focused and actionable. Format responses with bullet points where helpful."""

    # Session state for chat
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Suggested questions
    st.markdown("<b style='font-size:13px;'>Suggested questions:</b>", unsafe_allow_html=True)
    quick_qs = [
        "Why did DIO increase this week?",
        "Which categories are locking the most cash?",
        "What are my top 3 actions to release £50M this quarter?",
        "Give me a 30-second board-ready summary of our inventory position",
        "Which stores should I coach first to reduce DIO?",
        "What is the write-off risk if I don't act on Seasonal/Gifting?",
    ]

    q_cols = st.columns(3)
    for i, q in enumerate(quick_qs):
        if q_cols[i % 3].button(q, key=f"qq_{i}", use_container_width=True):
            st.session_state.messages.append({"role":"user","content":q})
            st.rerun()

    st.markdown("---")

    # Chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"<div class='user-msg'>🧑 {msg['content']}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='ai-msg'>🤖 <b>Tesco AI</b><br>{msg['content']}</div>", unsafe_allow_html=True)

    # Input
    user_input = st.chat_input("Ask anything about Tesco's working capital position...")

    if user_input:
        st.session_state.messages.append({"role":"user","content":user_input})
        if has_key:
            try:
                import anthropic
                client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])
                with st.spinner("Tesco AI is thinking..."):
                    response = client.messages.create(
                        model="claude-sonnet-4-6",
                        max_tokens=600,
                        system=SYSTEM_PROMPT,
                        messages=[{"role": m["role"], "content": m["content"]}
                                  for m in st.session_state.messages]
                    )
                    reply = response.content[0].text
            except Exception as e:
                reply = f"⚠️ API error: {str(e)[:100]}. Please check your ANTHROPIC_API_KEY in Streamlit Secrets."
        else:
            # Demo mode — rule-based responses
            q_lower = user_input.lower()
            if "dio" in q_lower and ("increase" in q_lower or "why" in q_lower):
                reply = ("DIO increased due to three converging factors this week:\n\n"
                         "• **BWS** holding 62 days cover post-Christmas promotion — £18M residual uncleared. "
                         "Markdown trigger was breached 4 days ago with no action taken.\n"
                         "• **Seasonal/Gifting** at 62 days DIO with 18 days to season end — £22M at full write-off risk.\n"
                         "• **Express stores** carrying excess safety stock set at 2023 demand levels — 22% above current velocity.\n\n"
                         "Action: Trigger markdowns on BWS and Seasonal/Gifting immediately. "
                         "These two actions alone could release £40M and reduce DIO by ~1.8 days within 30 days.")
            elif "categor" in q_lower or "locking" in q_lower or "cash" in q_lower:
                reply = ("The categories locking the most working capital above target:\n\n"
                         "1. **Seasonal/Gifting**: +34.1 days variance — £22M excess. Highest urgency.\n"
                         "2. **Beers, Wine & Spirits**: +18.4 days variance — £18M excess post-promo.\n"
                         "3. **Health & Beauty**: +5.6 days variance — £8.4M (par levels not adjusted for format).\n"
                         "4. **Chilled Dairy**: +3.4 days variance — worsening due to forecast accuracy decline.\n\n"
                         "Seasonal/Gifting and BWS combined represent £40M that can be actioned this week.")
            elif "board" in q_lower or "summary" in q_lower:
                reply = ("**30-Second Board Summary:**\n\n"
                         "Tesco's inventory is £180M above the target excess threshold. DIO has improved "
                         "1.8 days to 31.4 days but remains 3.4 days above target. The three immediate "
                         "risks are: a £18M BWS post-promo surplus, a £22M Seasonal/Gifting position with "
                         "18 days to season end, and 89 phantom inventory SKUs blocking replenishment. "
                         "The Combined Strategy scenario projects £142M in working capital release "
                         "over 13 weeks. Immediate action on markdowns is required this week.")
            elif "action" in q_lower or "priorit" in q_lower or "release" in q_lower:
                reply = ("**Top 3 actions to release working capital this quarter:**\n\n"
                         "1. **Markdown BWS and Seasonal/Gifting immediately** — combined £40M release, "
                         "prevents £22M full write-off risk. Owner: Head of Commercial. Deadline: 8 Jul.\n\n"
                         "2. **Reduce Express par levels** per Format Par-Level Engine output — £8.4M release "
                         "over 4 weeks. Owner: Head of Replenishment. Deadline: 14 Jul.\n\n"
                         "3. **Delist 29 underperforming Back-to-School NPIs** — £3.2M inventory release "
                         "plus avoids ongoing replenishment of slow sellers. Deadline: 10 Jul.")
            elif "store" in q_lower or "coach" in q_lower:
                reply = ("**Stores to prioritise for coaching:**\n\n"
                         "142 stores are above DIO target for 3+ consecutive weeks. The highest priority "
                         "cohort is Hypermarket format in the South East region — average DIO variance "
                         "of +6.2 days, total excess £31M.\n\n"
                         "The Store DIO Scorecard ranks all 813 stores weekly. The top 20 by DIO variance "
                         "should be the focus of this week's Regional Manager coaching calls.")
            elif "write" in q_lower or "seasonal" in q_lower:
                reply = ("**Seasonal/Gifting write-off risk:**\n\n"
                         "Current position: £22M at 62 days DIO, 18 days to season end.\n\n"
                         "**If no action taken:** The full £22M would be written off at cost at season end — "
                         "this is the worst-case outcome and the most expensive.\n\n"
                         "**With markdown now (15% off):** Expected to clear 60–70% of excess before season "
                         "end. Residual write-off reduced to approximately £7–9M. Net saving vs write-off: "
                         "£13–15M.\n\n"
                         "**Recommendation:** Action markdown today. Every day of delay reduces sell-through "
                         "time available before write-off.")
            else:
                reply = ("I can see all of Tesco's current working capital and inventory data. "
                         "Our key position: DIO at 31.4 days (target 28), £180M excess inventory, "
                         "with BWS and Seasonal/Gifting as the two most urgent categories. "
                         "The Combined Strategy scenario projects £142M release over 13 weeks.\n\n"
                         "Try asking me: *'Which categories are locking the most cash?'* or "
                         "*'What are my top 3 actions this week?'*")

        st.session_state.messages.append({"role":"assistant","content":reply})
        st.rerun()

    if st.session_state.messages:
        if st.button("🗑️ Clear conversation"):
            st.session_state.messages = []
            st.rerun()

    if not has_key:
        st.info("💡 **Demo mode active.** The AI is responding with pre-built answers. "
                "To enable the full conversational AI, add your `ANTHROPIC_API_KEY` to Streamlit Secrets "
                "(see setup instructions below).")

st.markdown("---")
st.markdown(f"""
<div style='text-align:center;font-size:11px;color:{GREY};padding:10px;'>
  Tesco Working Capital Control Tower  |  AI & Advanced Analytics for Working Capital Optimisation  |  Demo Data Only
</div>
""", unsafe_allow_html=True)

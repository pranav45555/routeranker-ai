"""
RouteRanker AI — 5-Section Transit Intelligence Platform
Matches the 5 reference layouts:
1. Main Intelligence Dashboard (TransitLens)
2. Route Explorer (Transit Data In Motion)
3. Analytics (Multi-Widget Dark Blue Analytics)
4. Route Intelligence (Surpluss Intelligent Insights & Activity Score)
5. Data Management (FlowParse Validation Overview)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from routeranker.config import RF_EVALUATION, WEEK6_SIMULATION_SUMMARY
from routeranker.styles import get_custom_css
from routeranker.motion import inject_interactions
from routeranker.ui_components import ref_kpi_card, ref_progress_bar, apply_chart_theme, render_hubs_map, render_route_map
from routeranker.data_loader import DataLoader, GTFSValidator
from routeranker.ml_engine import MLEngine
from routeranker.route_analytics import RouteAnalytics
from routeranker.timetable_engine import TimetableEngine
from routeranker.recommender import RecommendationEngine


st.set_page_config(
    page_title="RouteRanker AI — Transit Intelligence",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(get_custom_css(), unsafe_allow_html=True)
inject_interactions()


@st.cache_data(show_spinner=False)
def get_data() -> dict:
    return DataLoader.load_all_baseline_data()


data = get_data()
routes_df = data.get("routes_enriched", pd.DataFrame())
route_geometries = data.get("route_geometries", {})
route_hours = data.get("route_hours", pd.DataFrame())
hp_gaps = data.get("high_priority_gaps", pd.DataFrame())
identical_df = data.get("identical_patterns", pd.DataFrame())
top_stops = data.get("top_density_stops", pd.DataFrame())

PAGES = [
    ("Main Intelligence Dashboard", "📊"),
    ("Route Explorer", "🗺️"),
    ("Analytics", "📈"),
    ("Route Intelligence", "🧠"),
    ("Data Management", "📥"),
]

if "active_page" not in st.session_state:
    st.session_state.active_page = "Main Intelligence Dashboard"

# -------------------------------------------------------------
# SIDEBAR (Clean 5-Page Navigation)
# -------------------------------------------------------------
with st.sidebar:
    st.markdown(
        '<div style="padding:6px 4px 16px 4px;border-bottom:1px solid #162033;margin-bottom:14px;">'
        '<div style="display:flex;align-items:center;gap:10px;">'
        '<div style="width:32px;height:32px;border-radius:8px;background:linear-gradient(135deg,#2563EB,#06B6D4);display:flex;align-items:center;justify-content:center;color:#FFF;font-weight:800;font-size:15px;">R</div>'
        '<div><div style="font-size:1rem;font-weight:700;color:#F8FAFC;">RouteRanker AI</div>'
        '<div style="font-size:0.68rem;color:#64748B;font-weight:600;letter-spacing:0.06em;">DELHI NCR · GTFS</div></div>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    for page_name, icon in PAGES:
        is_active = st.session_state.active_page == page_name
        if st.button(
            f"{icon}  {page_name}",
            key=f"nav_{page_name}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_page = page_name
            st.rerun()

    st.markdown(
        '<div style="margin-top:24px;padding:12px;background:#0B1221;border:1px solid #17233B;border-radius:10px;font-size:0.76rem;color:#94A3B8;">'
        '<div style="color:#F8FAFC;font-weight:600;margin-bottom:6px;">Active Feed · Delhi NCR</div>'
        '<div style="display:flex;justify-content:space-between;"><span>Routes</span><span style="color:#38BDF8;font-weight:600;">2,403</span></div>'
        '<div style="display:flex;justify-content:space-between;margin-top:3px;"><span>Trips</span><span style="color:#34D399;font-weight:600;">89,393</span></div>'
        '<div style="display:flex;justify-content:space-between;margin-top:3px;"><span>Stops</span><span style="color:#F8FAFC;font-weight:600;">10,559</span></div>'
        '</div>',
        unsafe_allow_html=True,
    )

active_page = st.session_state.active_page


# =============================================================
# PAGE 1: MAIN INTELLIGENCE DASHBOARD (Reference Image 1)
# =============================================================
if active_page == "Main Intelligence Dashboard":
    st.markdown(
        '<div class="ref-topbar">'
        '<div style="display:flex;align-items:center;gap:12px;">'
        '<span style="font-weight:700;color:#F8FAFC;font-size:0.95rem;">RouteRanker Intelligence</span>'
        '<span class="ref-pill ref-pill-blue">DELHI · GTFS BASELINE</span>'
        '</div>'
        '<div style="display:flex;align-items:center;gap:10px;">'
        '<span class="ref-pill ref-pill-green">● Live · DTC & DIMTS</span>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="ref-page-head">'
        '<div><h1 class="ref-page-title">Network Operations</h1>'
        '<p class="ref-page-sub">Real Delhi transport network overview · 2,403 routes · 89,393 scheduled trips</p></div>'
        '<span class="ref-pill ref-pill-amber">⚠ 123 High-gap routes active</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Row 1: 6 KPI Cards
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        ref_kpi_card("Routes Analyzed", "2,403", "DTC 1,225 · DIMTS 1,178", "100% Feed", "blue", "🚌", "blue")
    with k2:
        ref_kpi_card("Scheduled Trips", "89.4K", "89,393 daily trips", "Peak 16:00", "teal", "⏱", "green")
    with k3:
        ref_kpi_card("Network Stops", "10,559", "Delhi NCR geocoded", "0 orphans", "blue", "📍", "blue")
    with k4:
        ref_kpi_card("ML Accuracy", "83.8%", "Random Forest (300 trees)", "86.97% agree", "teal", "✦", "green")
    with k5:
        ref_kpi_card("Gap Candidates", "123", "Internal gap > 4.0 hrs", "Avg 7.69 hrs", "amber", "⚠", "amber")
    with k6:
        ref_kpi_card("Overlap Pairs", "20", "100% shared stops", "207K scanned", "purple", "⇄", "purple")

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    # Row 2: 24-Hour Service Curve (7) + AI Network Briefing (5)
    r2_left, r2_right = st.columns([7, 5], gap="medium")
    with r2_left:
        if not route_hours.empty:
            hourly_agg = route_hours.groupby("departure_hour")["scheduled_trips"].sum().reset_index()
            hourly_agg = hourly_agg[hourly_agg["departure_hour"] <= 23]
            fig_24 = px.area(
                hourly_agg,
                x="departure_hour",
                y="scheduled_trips",
                labels={"departure_hour": "Hour (00:00 – 23:00)", "scheduled_trips": "Scheduled Trips"},
            )
            fig_24.update_traces(line_color="#00D2FF", line_width=2.5, fillcolor="rgba(0, 210, 255, 0.16)")
            st.plotly_chart(apply_chart_theme(fig_24, title="24-Hour Scheduled Service Pattern", height=320), use_container_width=True)

    with r2_right:
        st.markdown(
            '<div class="ref-briefing">'
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">'
            '<span class="ref-pill ref-pill-blue">✦ Network Intelligence Briefing</span>'
            '<span style="font-size:0.74rem;color:#64748B;">Verified GTFS</span>'
            '</div>'
            '<p style="color:#CBD5E1;font-size:0.88rem;line-height:1.6;margin:0;">'
            'The Delhi transit network operates <b style="color:#F8FAFC;">89,393 scheduled trips</b> across <b style="color:#F8FAFC;">2,403 routes</b>, '
            'peaking at 09:00 (13,790 trips/hr) and 16:00 (13,970 trips/hr). While 86.97% of routes show full RF/XGBoost model consensus, '
            '<b style="color:#FBBF24;">123 routes suffer from >4h midday gaps</b> and <b style="color:#38BDF8;">20 route pairs</b> share 100% identical stops.'
            '</p>'
            '<div class="ref-mini-grid">'
            '<div class="ref-mini-box"><div style="font-size:0.68rem;color:#64748B;font-weight:600;">MODEL CONSENSUS</div>'
            '<div style="font-size:1.1rem;font-weight:700;color:#F8FAFC;margin-top:2px;">86.97%</div>'
            '<div style="font-size:0.72rem;color:#34D399;">2,090 agreed · 313 review</div></div>'
            '<div class="ref-mini-box"><div style="font-size:0.68rem;color:#64748B;font-weight:600;">SIMULATED GAP CUT</div>'
            '<div style="font-size:1.1rem;font-weight:700;color:#F8FAFC;margin-top:2px;">-43.95%</div>'
            '<div style="font-size:0.72rem;color:#38BDF8;">7.69h → 4.31h avg</div></div>'
            '</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    # Row 3: Priority Alerts (4) + Top Busiest Routes (4) + Network Preview Map (4)
    r3_1, r3_2, r3_3 = st.columns([4, 4, 4], gap="medium")
    with r3_1:
        st.markdown('<div class="ref-card"><div style="font-weight:600;font-size:0.92rem;margin-bottom:10px;color:#F8FAFC;">Priority Timetable Alerts</div>', unsafe_allow_html=True)
        if not hp_gaps.empty:
            dot_colors = ["#FACC15", "#EC4899", "#EF4444", "#38BDF8", "#F97316"]
            rows_html = []
            for idx, (_, row) in enumerate(hp_gaps.head(5).iterrows()):
                col = dot_colors[idx % len(dot_colors)]
                gap_h = row.get("largest_internal_gap_hours", round(row.get("maximum_gap_min", 0) / 60, 1))
                rows_html.append(
                    f'<div class="ref-list-row">'
                    f'<div style="display:flex;align-items:center;">'
                    f'<span class="ref-route-dot" style="background:{col};">{row["route_id"]}</span>'
                    f'<div><div style="font-size:0.82rem;font-weight:600;color:#F8FAFC;">{row["route_long_name"]}</div>'
                    f'<div style="font-size:0.72rem;color:#64748B;">Max gap: {gap_h} hrs · {row.get("scheduled_trips", 2)} trips</div></div>'
                    f'</div>'
                    f'<span class="ref-pill ref-pill-amber">HIGH</span>'
                    f'</div>'
                )
            st.markdown("".join(rows_html) + "</div>", unsafe_allow_html=True)

    with r3_2:
        if not routes_df.empty:
            top_busiest = routes_df.nlargest(6, "distinct_trips").sort_values("distinct_trips", ascending=True)
            top_busiest["label"] = top_busiest["route_id"].astype(str) + " · " + top_busiest["route_long_name"].astype(str).str[:12]
            bar_colors = ["#EF4444", "#EF4444", "#EF4444", "#EC4899", "#10B981", "#FACC15"]
            fig_busy = go.Figure(
                go.Bar(
                    x=top_busiest["distinct_trips"],
                    y=top_busiest["label"],
                    orientation="h",
                    marker_color=bar_colors[: len(top_busiest)],
                    text=top_busiest["distinct_trips"],
                    textposition="outside",
                )
            )
            st.plotly_chart(apply_chart_theme(fig_busy, title="Top Busiest Routes (Daily Trips)", height=315), use_container_width=True)

    with r3_3:
        if not top_stops.empty:
            st.markdown('<div style="font-weight:600;font-size:0.9rem;color:#F8FAFC;margin-bottom:6px;">Network Preview · Delhi NCR</div>', unsafe_allow_html=True)
            render_hubs_map(top_stops, height=285, zoom=10, key="dash_hubs_map")


# =============================================================
# PAGE 2: ROUTE EXPLORER (Reference Image 2 — Transit Data In Motion)
# =============================================================
elif active_page == "Route Explorer":
    st.markdown(
        '<div class="ref-page-head">'
        '<div><h1 class="ref-page-title">GTFS Route Explorer</h1>'
        '<p class="ref-page-sub">Interactive route-wise details, bus stop locations, schedules, and map visualization</p></div>'
        '<span class="ref-pill ref-pill-blue">🗺️ GTFS Map Viewer · 2,403 Routes</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    t_routes, t_stops, t_sched, t_overlaps = st.tabs(["Routes", "Stops", "Schedules", "Overlaps"])

    with t_routes:
        left_panel, right_map = st.columns([4, 8], gap="medium")
        with left_panel:
            search_r = st.text_input("Search Routes", "", placeholder="Filter by ID or terminal (e.g. 526, 142)...")
            agency_r = st.selectbox("Agency", ["All", "DTC", "DIMTS"])

            r_filtered = RouteAnalytics.filter_routes(
                routes_df,
                agencies=None if agency_r == "All" else [agency_r],
                search_query=search_r,
            )
            r_list = (r_filtered["route_id"].astype(str) + " · " + r_filtered["route_long_name"].astype(str)).tolist()[:200]
            if r_list:
                sel_r_str = st.selectbox("Select Route", r_list)
                sel_id = sel_r_str.split(" · ")[0]
                r_row = r_filtered[r_filtered["route_id"].astype(str) == sel_id].iloc[0]
                geo = route_geometries.get(sel_id, {})
                coords = geo.get("coordinates", [])
                stops_seq = geo.get("stops", [])

                st.markdown(
                    f'<div class="ref-card ref-card-blue" style="margin-top:8px;">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">'
                    f'<span style="font-weight:700;color:#F8FAFC;">Route {sel_id} · {r_row["route_long_name"]}</span>'
                    f'<span class="ref-pill ref-pill-amber">{int(r_row["distinct_trips"])} Trips</span>'
                    f'</div>'
                    f'<div style="font-size:0.8rem;color:#94A3B8;margin-bottom:8px;">'
                    f'<div><b style="color:#E2E8F0;">Origin:</b> {geo.get("start_stop", "—")}</div>'
                    f'<div><b style="color:#E2E8F0;">Terminal:</b> {geo.get("end_stop", "—")}</div>'
                    f'</div>'
                    f'<div style="display:flex;gap:8px;flex-wrap:wrap;">'
                    f'<span class="ref-pill ref-pill-blue">{r_row["agency_id"]}</span>'
                    f'<span class="ref-pill ref-pill-green">{len(stops_seq)} Stops</span>'
                    f'<span class="ref-pill ref-pill-purple">{r_row["average_trip_distance_km"]:.1f} km</span>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )

                st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
                st.dataframe(
                    pd.DataFrame([{"Seq": i + 1, "Stop": s["name"]} for i, s in enumerate(stops_seq)]),
                    use_container_width=True,
                    hide_index=True,
                    height=310,
                )
            else:
                coords, stops_seq, sel_id, geo = [], [], "", {}
                st.warning("No routes matched.")

        with right_map:
            if coords and stops_seq:
                render_route_map(
                    coords=coords,
                    stops_seq=stops_seq,
                    start_stop=geo.get("start_stop", ""),
                    end_stop=geo.get("end_stop", ""),
                    route_id=sel_id,
                    height=590,
                    key=f"explorer_map_{sel_id}",
                )

    with t_stops:
        stops_df = data.get("stops", pd.DataFrame())
        if not stops_df.empty:
            st.dataframe(stops_df[["stop_id", "stop_code", "stop_name", "stop_lat", "stop_lon"]].head(500), use_container_width=True, hide_index=True, height=480)

    with t_sched:
        if r_list and not route_hours.empty:
            r_hr = route_hours[route_hours["route_id"].astype(str) == sel_id]
            if not r_hr.empty:
                fig_hr = px.bar(r_hr, x="departure_hour", y="scheduled_trips", labels={"departure_hour": "Hour", "scheduled_trips": "Trips"})
                fig_hr.update_traces(marker_color="#38BDF8")
                st.plotly_chart(apply_chart_theme(fig_hr, title=f"Hourly Schedule · Route {sel_id}", height=360), use_container_width=True)

    with t_overlaps:
        if not identical_df.empty:
            st.dataframe(identical_df[["route_a", "route_b", "shared_stops", "jaccard_similarity", "A_distinct_trips", "B_distinct_trips"]], use_container_width=True, hide_index=True, height=440)


# =============================================================
# PAGE 3: ANALYTICS (Reference Image 3 — Dark Blue Multi-Widget Grid)
# =============================================================
elif active_page == "Analytics":
    st.markdown(
        '<div class="ref-page-head">'
        '<div><h1 class="ref-page-title">Transit Performance Analytics</h1>'
        '<p class="ref-page-sub">Frequency analysis, network coverage, route comparisons, and clustering performance</p></div>'
        '<span class="ref-pill ref-pill-blue">DTC vs DIMTS · 2,403 Corridors</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    col_left, col_center, col_right = st.columns([3, 6, 3], gap="medium")

    with col_left:
        st.markdown('<div class="ref-card"><div style="font-weight:600;font-size:0.86rem;color:#F8FAFC;margin-bottom:8px;">Analytics Filters</div>', unsafe_allow_html=True)
        ag_f = st.multiselect("Operating Agency", ["DIMTS", "DTC"], default=["DIMTS", "DTC"], key="an_ag")
        cl_f = st.multiselect("K-Means Cluster", [0, 1], default=[0, 1], key="an_cl")
        hr_f = st.slider("Active Hours", 1, 24, (1, 24), key="an_hr")
        st.markdown("</div>", unsafe_allow_html=True)

        an_df = RouteAnalytics.filter_routes(routes_df, agencies=ag_f, clusters=cl_f, min_hours=hr_f[0], max_hours=hr_f[1])
        cl_sum = RouteAnalytics.get_cluster_summary(an_df)

        if not cl_sum.empty:
            fig_cl_pie = px.pie(
                cl_sum,
                names="kmeans_cluster",
                values="route_count",
                hole=0.62,
                color_discrete_sequence=["#2563EB", "#F97316"],
            )
            st.plotly_chart(apply_chart_theme(fig_cl_pie, title="K-Means Clusters", height=250), use_container_width=True)

    with col_center:
        if not top_stops.empty:
            render_hubs_map(top_stops, height=230, zoom=10, key="analytics_hubs_map")

        c_m1, c_m2 = st.columns(2)
        with c_m1:
            if not route_hours.empty and not an_df.empty:
                rh_m = route_hours.merge(an_df[["route_id", "agency_id"]], on="route_id", how="inner")
                hr_ag = rh_m[rh_m["departure_hour"] <= 23].groupby(["departure_hour", "agency_id"])["scheduled_trips"].sum().reset_index()
                fig_dual = px.line(
                    hr_ag,
                    x="departure_hour",
                    y="scheduled_trips",
                    color="agency_id",
                    markers=True,
                    color_discrete_map={"DTC": "#2563EB", "DIMTS": "#F97316"},
                    labels={"departure_hour": "Hour", "scheduled_trips": "Trips"},
                )
                fig_dual.update_layout(xaxis_rangeslider_visible=True)
                st.plotly_chart(apply_chart_theme(fig_dual, title="DTC vs DIMTS Hourly Trend", height=260), use_container_width=True)

        with c_m2:
            if not an_df.empty:
                fig_bar = px.histogram(
                    an_df,
                    x="active_route_hours",
                    nbins=16,
                    color_discrete_sequence=["#2563EB"],
                    labels={"active_route_hours": "Active Hours", "count": "Routes"},
                )
                st.plotly_chart(apply_chart_theme(fig_bar, title="Active Span Distribution", height=260), use_container_width=True)

    with col_right:
        if not an_df.empty and "random_forest_prediction" in an_df.columns:
            rf_c = an_df["random_forest_prediction"].value_counts().reset_index()
            rf_c.columns = ["class", "count"]
            fig_rf_d = px.pie(rf_c, names="class", values="count", hole=0.62, color_discrete_sequence=["#2563EB", "#F97316", "#10B981"])
            st.plotly_chart(apply_chart_theme(fig_rf_d, title="RF Activity Tiers", height=230), use_container_width=True)

        fi_df = MLEngine.get_feature_importances()
        if not fi_df.empty:
            fig_fi = px.bar(fi_df, x="random_forest_importance", y="feature", orientation="h", color_discrete_sequence=["#38BDF8"])
            st.plotly_chart(apply_chart_theme(fig_fi, title="Feature Weights", height=250), use_container_width=True)

    st.markdown("##### Route Performance Comparison Table")
    t_cols = ["route_id", "route_long_name", "agency_id", "distinct_trips", "active_route_hours", "average_stops_per_trip", "average_trip_distance_km", "kmeans_cluster", "random_forest_prediction"]
    st.dataframe(an_df[[c for c in t_cols if c in an_df.columns]].head(200), use_container_width=True, hide_index=True, height=240)


# =============================================================
# PAGE 4: ROUTE INTELLIGENCE (Reference Image 4 — Surpluss)
# =============================================================
elif active_page == "Route Intelligence":
    st.markdown(
        '<div class="ref-page-head">'
        '<div><h1 class="ref-page-title">Route Intelligence & Optimization</h1>'
        '<p class="ref-page-sub">Explainable recommendations, what-if gap simulation, and ML model activity insights</p></div>'
        '<div style="display:flex;gap:8px;">'
        '<span class="ref-pill ref-pill-blue">● 2 ML Models Active</span>'
        '<span class="ref-pill ref-pill-green">-43.95% Gap Reduction</span>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    # Top 2-Column Row (7:5) — Dual Curve Simulator + Activity Score Radial Gauge
    top_l, top_r = st.columns([7, 5], gap="medium")
    with top_l:
        if not hp_gaps.empty:
            cands = [f"{r['route_id']} · {r['route_long_name']}" for _, r in hp_gaps.head(20).iterrows()]
            sel_c = st.selectbox("Select Candidate Route for What-If Optimization", cands)
            c_id = int(sel_c.split(" · ")[0])
            c_row = hp_gaps[hp_gaps["route_id"] == c_id].iloc[0]
            ex_deps = [t.strip() for t in str(c_row.get("departure_times", "")).split(",") if t.strip()]
        else:
            c_id, ex_deps = 526, ["07:00:00", "19:36:00"]

        prop_min = st.slider("Proposed Additional Departure (Minutes from Midnight)", 300, 1380, 810, 15)
        prop_str = f"{prop_min // 60:02d}:{prop_min % 60:02d}:00"
        sim = TimetableEngine.simulate_departure_addition(ex_deps, prop_str, f"Route {c_id}")

        fig_curve = go.Figure()
        fig_curve.add_trace(go.Scatter(x=["Before Simulation", "After Simulation"], y=[sim["largest_gap_before_hrs"], sim["largest_gap_after_hrs"]], mode="lines+markers+text", text=[f"{sim['largest_gap_before_hrs']}h", f"{sim['largest_gap_after_hrs']}h"], textposition="top center", line=dict(color="#14B8A6", width=3), name="Selected Route Gap"))
        fig_curve.add_trace(go.Scatter(x=["Before Simulation", "After Simulation"], y=[7.69, 4.31], mode="lines+markers+text", text=["7.69h", "4.31h"], textposition="bottom center", line=dict(color="#8B5CF6", width=2, dash="dot"), name="Week 6 Avg (123 Routes)"))
        st.plotly_chart(apply_chart_theme(fig_curve, title=f"Hypothetical Gap Reduction: -{sim['reduction_hours']} hrs (-{sim['reduction_percentage']}%)", height=260), use_container_width=True)

    with top_r:
        fig_gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=round(RF_EVALUATION["accuracy"] * 100, 1),
                number={"suffix": "%", "font": {"size": 34, "color": "#F8FAFC"}},
                title={"text": "Random Forest Accuracy Score", "font": {"size": 13, "color": "#94A3B8"}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": "#334155"},
                    "bar": {"color": "#2DD4BF"},
                    "bgcolor": "#080E1A",
                    "borderwidth": 1,
                    "bordercolor": "#18253E",
                },
            )
        )
        st.plotly_chart(apply_chart_theme(fig_gauge, height=210), use_container_width=True)

        st.markdown(
            '<div class="ref-mini-grid">'
            '<div class="ref-mini-box"><div style="font-size:0.72rem;color:#94A3B8;">Model Consensus</div>'
            '<div style="font-size:1.15rem;font-weight:700;color:#2DD4BF;">+2,090 routes</div></div>'
            '<div class="ref-mini-box"><div style="font-size:0.72rem;color:#94A3B8;">Edge Cases Flagged</div>'
            '<div style="font-size:1.15rem;font-weight:700;color:#A78BFA;">313 routes</div></div>'
            '</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    # Bottom 2-Column Row (6:6) — Intelligent Insights & Recommendations + Latest Impact Metrics
    bot_l, bot_r = st.columns(2, gap="medium")
    recs_df = RecommendationEngine.generate_all_recommendations(data)

    with bot_l:
        st.markdown("##### Intelligent Insights & Explainable Recommendations")
        cat_sel = st.selectbox("Filter Recommendation Category", ["All Categories"] + list(recs_df["category"].unique()))
        f_recs = recs_df if cat_sel == "All Categories" else recs_df[recs_df["category"] == cat_sel]
        for _, r in f_recs.head(5).iterrows():
            with st.expander(f"{r['rec_id']} · {r['route_identifier']} ({r['category']})"):
                st.markdown(f"**Issue:** {r['issue_detected']}")
                st.markdown(f"**Evidence:** `{r['supporting_evidence']}`")
                st.markdown(f"**Suggested Action:** {r['suggested_action']}")
                st.markdown(f"**Manual Check:** {r['manual_validation']}")

    with bot_r:
        st.markdown("##### Top Optimization Opportunities")
        st.markdown(
            '<div class="ref-card">'
            '<div class="ref-list-row"><div><span class="ref-pill ref-pill-amber">Gap Cut</span> <b style="color:#F8FAFC;margin-left:6px;">123 Severe Gap Routes</b><div style="font-size:0.74rem;color:#64748B;">Single midday departure insertion</div></div><b style="color:#2DD4BF;">-43.95%</b></div>'
            '<div class="ref-list-row"><div><span class="ref-pill ref-pill-blue">Overlap</span> <b style="color:#F8FAFC;margin-left:6px;">20 Identical Stop Pairs</b><div style="font-size:0.74rem;color:#64748B;">100% shared ordered sequences</div></div><b style="color:#38BDF8;">Jaccard 1.0</b></div>'
            '<div class="ref-list-row"><div><span class="ref-pill ref-pill-purple">Split Peak</span> <b style="color:#F8FAFC;margin-left:6px;">214 Commuter Corridors</b><div style="font-size:0.74rem;color:#64748B;">Morning & evening peak only</div></div><b style="color:#A78BFA;">214 routes</b></div>'
            '<div class="ref-list-row"><div><span class="ref-pill ref-pill-green">ML Audit</span> <b style="color:#F8FAFC;margin-left:6px;">313 Divergent Routes</b><div style="font-size:0.74rem;color:#64748B;">RF vs XGBoost boundary review</div></div><b style="color:#34D399;">13.03%</b></div>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.download_button(
            "📥 Export All 36 Recommendations (CSV)",
            data=recs_df.to_csv(index=False).encode("utf-8"),
            file_name="routeranker_recommendations.csv",
            mime="text/csv",
            use_container_width=True,
        )


# =============================================================
# PAGE 5: DATA MANAGEMENT (Reference Image 5 — FlowParse)
# =============================================================
elif active_page == "Data Management":
    st.markdown(
        '<div class="ref-page-head">'
        '<div><h1 class="ref-page-title">GTFS Validation & Data Management</h1>'
        '<p class="ref-page-sub">Monitor GTFS feed quality, upload new transit archives, and inspect validation reports</p></div>'
        '<span class="ref-pill ref-pill-blue">Baseline · Delhi NCR GTFS</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    dq_report = data.get("data_quality_report", pd.DataFrame())
    passed_cnt = int((dq_report["status"] == "Passed").sum()) if not dq_report.empty else 6
    review_cnt = int((dq_report["status"] != "Passed").sum()) if not dq_report.empty else 1
    total_chk = max(1, passed_cnt + review_cnt)
    pass_rate = round(passed_cnt / total_chk * 100, 1)

    # Row 1: 4 KPI Cards
    d1, d2, d3, d4 = st.columns(4)
    with d1:
        ref_kpi_card("Routes Processed", "2,403", "89,393 trips · 10,559 stops", "Active Feed", "blue", "📄", "green")
    with d2:
        ref_kpi_card("Validation Pass Rate", f"{pass_rate}%", f"{passed_cnt} of {total_chk} checks passed", "Schema Verified", "teal", "✓", "green")
    with d3:
        ref_kpi_card("Passed Integrity Checks", str(passed_cnt), "0 missing route/trip/stop refs", "100% Referential", "purple", "★", "blue")
    with d4:
        ref_kpi_card("Exceptions / Review", str(review_cnt), "Constant route_type column", "Low Impact", "amber", "⚠", "amber")

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    # Row 2: 3 Charts (Line Trend + Validation Donut + Confidence/Completeness Bars)
    v1, v2, v3 = st.columns(3, gap="medium")
    with v1:
        if not route_hours.empty:
            hr_vol = route_hours[route_hours["departure_hour"] <= 23].groupby("departure_hour")["scheduled_trips"].sum().reset_index()
            fig_vol = px.line(hr_vol, x="departure_hour", y="scheduled_trips", markers=True, color_discrete_sequence=["#3B82F6"])
            st.plotly_chart(apply_chart_theme(fig_vol, title="Scheduled Records Over 24h", height=270), use_container_width=True)

    with v2:
        val_df = pd.DataFrame({"Status": ["Passed", "Needs Review"], "Count": [passed_cnt, review_cnt]})
        fig_val = px.pie(val_df, names="Status", values="Count", hole=0.68, color="Status", color_discrete_map={"Passed": "#3B82F6", "Needs Review": "#8B5CF6"})
        fig_val.add_annotation(text=f"<b>{total_chk}</b><br>Checks", showarrow=False, font=dict(size=14, color="#F8FAFC"))
        st.plotly_chart(apply_chart_theme(fig_val, title="Validation Results", height=270), use_container_width=True)

    with v3:
        bars_html = (
            '<div class="ref-card" style="height:270px;">'
            '<div style="font-weight:600;font-size:0.88rem;color:#F8FAFC;margin-bottom:14px;">GTFS Table Completeness</div>'
            + ref_progress_bar("routes.txt", "2,403 (100%)", 100, "#3B82F6")
            + ref_progress_bar("trips.txt", "89,393 (100%)", 100, "#6366F1")
            + ref_progress_bar("stops.txt", "10,559 (100%)", 100, "#10B981")
            + ref_progress_bar("calendar.txt", "1 active (100%)", 100, "#38BDF8")
            + ref_progress_bar("route_type", "Constant (Review)", 65, "#F59E0B")
            + "</div>"
        )
        st.markdown(bars_html, unsafe_allow_html=True)

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    # Row 3: GTFS Upload + Recent Validation Checks Table
    up_col, hist_col = st.columns([5, 7], gap="medium")
    with up_col:
        st.markdown("##### Upload New GTFS ZIP Feed")
        uploaded_zip = st.file_uploader("Upload GTFS (.zip)", type=["zip"])
        if uploaded_zip is not None:
            with st.spinner("Running 10-point GTFS validation..."):
                report = GTFSValidator.validate_gtfs_zip(uploaded_zip)
            if report["valid"]:
                st.success(f"Validated `{report['filename']}` ({report['file_size_mb']} MB)")
            else:
                st.error(f"Validation failed for `{report['filename']}`")
            st.dataframe(pd.DataFrame(report["checks"]), use_container_width=True, hide_index=True)

    with hist_col:
        st.markdown("##### Baseline Data Quality & Import Audit")
        if not dq_report.empty:
            st.dataframe(dq_report, use_container_width=True, hide_index=True, height=250)
        ag_summary = data.get("agency_summary", pd.DataFrame())
        if not ag_summary.empty:
            st.dataframe(ag_summary, use_container_width=True, hide_index=True)

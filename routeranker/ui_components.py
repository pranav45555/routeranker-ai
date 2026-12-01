"""
UI component helpers matching the 5 reference dashboard layouts.
All HTML strings are single-line to prevent CommonMark 4-space code block parsing.
"""

import streamlit as st
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium


def ref_kpi_card(
    label: str,
    value: str,
    sub: str,
    delta: str,
    variant: str = "blue",
    icon: str = "●",
    delta_variant: str = "green",
) -> None:
    """Renders a rounded KPI card matching Reference Images 1 and 5."""
    icon_colors = {
        "blue": ("rgba(56, 189, 248, 0.16)", "#38BDF8"),
        "teal": ("rgba(20, 184, 166, 0.16)", "#2DD4BF"),
        "amber": ("rgba(245, 158, 11, 0.16)", "#FBBF24"),
        "purple": ("rgba(139, 92, 246, 0.16)", "#A78BFA"),
    }
    bg_ic, fg_ic = icon_colors.get(variant, icon_colors["blue"])
    html = (
        f'<div class="ref-card ref-card-{variant}">'
        f'<div class="ref-kpi-top">'
        f'<span class="ref-kpi-label">{label}</span>'
        f'<span class="ref-icon-badge" style="background:{bg_ic};color:{fg_ic};">{icon}</span>'
        f'</div>'
        f'<div class="ref-kpi-val">{value}</div>'
        f'<div class="ref-kpi-sub">{sub}</div>'
        f'<span class="ref-kpi-delta ref-pill-{delta_variant}">{delta}</span>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def ref_progress_bar(label: str, count_text: str, pct: float, color: str = "#3B82F6") -> str:
    """Returns single-line HTML for a horizontal confidence/completeness bar (Reference Image 5)."""
    pct_clamped = max(0.0, min(100.0, float(pct)))
    return (
        f'<div class="ref-prog-row">'
        f'<span style="width:92px;color:#94A3B8;font-weight:500;">{label}</span>'
        f'<div class="ref-prog-track"><div class="ref-prog-fill" style="width:{pct_clamped:.1f}%;background:{color};"></div></div>'
        f'<span style="width:86px;text-align:right;color:#E2E8F0;font-weight:600;">{count_text}</span>'
        f'</div>'
    )


def apply_chart_theme(fig: go.Figure, title: str = "", height: int = 300) -> go.Figure:
    """Applies the deep-navy Plotly chart styling matching the 5 reference images."""
    fig.update_layout(
        title={
            "text": f"<b>{title}</b>",
            "y": 0.95,
            "x": 0.02,
            "xanchor": "left",
            "yanchor": "top",
            "font": {"size": 13, "color": "#F8FAFC", "family": "Inter, sans-serif"},
        }
        if title
        else None,
        template="plotly_dark",
        paper_bgcolor="#0C1424",
        plot_bgcolor="#0C1424",
        margin=dict(l=34, r=18, t=46 if title else 18, b=34),
        height=height,
        font=dict(family="Inter, sans-serif", color="#94A3B8", size=11),
        xaxis=dict(
            gridcolor="#152138",
            zerolinecolor="#1A2844",
            showgrid=True,
            linecolor="#1A2844",
            tickfont=dict(color="#64748B"),
        ),
        yaxis=dict(
            gridcolor="#152138",
            zerolinecolor="#1A2844",
            showgrid=True,
            linecolor="#1A2844",
            tickfont=dict(color="#64748B"),
        ),
        legend=dict(
            bgcolor="rgba(12, 20, 36, 0.85)",
            bordercolor="#1A2844",
            borderwidth=1,
            font=dict(color="#CBD5E1", size=11),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#38BDF8",
            font=dict(color="#F8FAFC", family="Inter, sans-serif", size=12),
        ),
    )
    return fig


def create_google_base_map(center_lat: float = 28.6139, center_lon: float = 77.2090, zoom: int = 11) -> folium.Map:
    """Creates a real Google Maps street map with Satellite & OpenStreetMap layer controls."""
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=zoom,
        tiles="https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}",
        attr="Google Maps",
        name="Google Maps (Streets)",
        control_scale=True,
    )
    folium.TileLayer(
        tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
        attr="Google Satellite",
        name="Google Satellite",
    ).add_to(m)
    folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(m)
    folium.LayerControl(collapsed=True).add_to(m)
    return m


def render_hubs_map(top_stops_df, height: int = 285, zoom: int = 10, key: str = "hubs_map") -> None:
    """Renders top transit bus hubs on real Google Maps."""
    m = create_google_base_map(28.6139, 77.2090, zoom=zoom)
    for _, row in top_stops_df.iterrows():
        folium.CircleMarker(
            location=[float(row["stop_lat"]), float(row["stop_lon"])],
            radius=max(5, min(16, int(row["route_count"]) / 7)),
            color="#2563EB",
            fill=True,
            fill_color="#38BDF8",
            fill_opacity=0.8,
            tooltip=f"{row['stop_name']} · {int(row['route_count'])} routes",
            popup=folium.Popup(f"<b>{row['stop_name']}</b><br>Routes serving stop: {int(row['route_count'])}", max_width=240),
        ).add_to(m)
    st_folium(m, width=None, height=height, use_container_width=True, returned_objects=[], key=key)


def render_route_map(coords: list, stops_seq: list, start_stop: str, end_stop: str, route_id: str, height: int = 580, key: str = "route_map") -> None:
    """Renders an individual bus route trajectory, stops, and terminals on real Google Maps."""
    latlon_coords = [[c[1], c[0]] for c in coords]
    mid_lat = sum(p[0] for p in latlon_coords) / len(latlon_coords)
    mid_lon = sum(p[1] for p in latlon_coords) / len(latlon_coords)
    m = create_google_base_map(mid_lat, mid_lon, zoom=12)

    folium.PolyLine(
        locations=latlon_coords,
        color="#DC2626",
        weight=5,
        opacity=0.9,
        tooltip=f"Route {route_id}: {start_stop} → {end_stop}",
    ).add_to(m)

    for idx, s in enumerate(stops_seq):
        folium.CircleMarker(
            location=[s["lat"], s["lon"]],
            radius=4,
            color="#1D4ED8",
            fill=True,
            fill_color="#38BDF8",
            fill_opacity=0.9,
            tooltip=f"#{idx + 1}: {s['name']}",
        ).add_to(m)

    folium.Marker(
        location=latlon_coords[0],
        tooltip=f"Origin: {start_stop}",
        popup=f"<b>Origin</b><br>{start_stop}",
        icon=folium.Icon(color="green", icon="play", prefix="fa"),
    ).add_to(m)
    folium.Marker(
        location=latlon_coords[-1],
        tooltip=f"Terminal: {end_stop}",
        popup=f"<b>Terminal</b><br>{end_stop}",
        icon=folium.Icon(color="red", icon="stop", prefix="fa"),
    ).add_to(m)

    m.fit_bounds(latlon_coords)
    st_folium(m, width=None, height=height, use_container_width=True, returned_objects=[], key=key)

import folium
import streamlit as st
from streamlit_folium import st_folium
from districts_data import TIER_COLORS, TN_38_DISTRICTS
from engines import build_district_dataframe, scrape_tamil_news_rss
from geojson_loader import attach_risk_to_geojson, load_tn_districts_geojson

st.set_page_config(page_title="TN-HEAT WATCH | 38 Districts", page_icon="🌡️", layout="wide")

if "sentinel_reports" not in st.session_state:
    st.session_state.sentinel_reports = [
        {"district": "Chennai", "media_score": 45.0, "cases": 14, "source": "Tamil Media RSS", "note": "Dehydration alerts in North Chennai"},
        {"district": "Vellore", "media_score": 60.0, "cases": 19, "source": "Tamil Media RSS", "note": "Severe afternoon heat stress in Vellore"},
        {"district": "Madurai", "media_score": 40.0, "cases": 11, "source": "Volunteer PWA", "note": "Increased ORS demand near Madurai bus terminus"}
    ]

st.title("🌡️ TN-HEAT WATCH | தமிழ்நாடு வெப்ப அலை கண்காணிப்பு")
st.caption("38-District Hybrid Heat-Related Illness Early Warning System (Open-Source MVP -> Govt IHIP / 108 Bridge)")

with st.sidebar:
    st.header("Surveillance Controls")
    day_offset = st.selectbox("Forecast Horizon", [0, 1, 2, 3, 4], format_func=lambda x: "Today (Day 0)" if x == 0 else f"Day +{x} (+{x*24}h)")
    stage = st.radio("Architecture Mode", [1, 2], format_func=lambda x: "Stage 1: Open-Source MVP" if x == 1 else "Stage 2: Govt IHIP/108 Integrated")
    st.divider()
    st.subheader("Log Sentinel / PHC Report")
    with st.form("sentinel_form", clear_on_submit=True):
        rep_dist = st.selectbox("District", sorted([d["name"] for d in TN_38_DISTRICTS]))
        rep_cases = st.number_input("Suspected Heat Cases", min_value=1, max_value=500, value=5)
        rep_source = st.selectbox("Source", ["Volunteer / NGO PWA", "Occupational Nurse", "Stage 2: PHC / IHIP Pilot"])
        rep_note = st.text_input("Note (Optional)")
        if st.form_submit_button("Submit & Recalculate"):
            st.session_state.sentinel_reports.append({
                "district": rep_dist, "media_score": min(100.0, 35.0 + rep_cases * 3.0),
                "cases": int(rep_cases), "source": rep_source, "note": rep_note or f"{rep_cases} cases logged"
            })
            st.success(f"Logged {rep_cases} cases for {rep_dist}!")

df = build_district_dataframe(day_offset, stage, st.session_state.sentinel_reports)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Districts", len(df))
k2.metric("RED (Severe)", int((df["Alert Tier"] == "RED").sum()))
k3.metric("ORANGE (High)", int((df["Alert Tier"] == "ORANGE").sum()))
k4.metric("YELLOW (Watch)", int((df["Alert Tier"] == "YELLOW").sum()))
k5.metric("GREEN (Normal)", int((df["Alert Tier"] == "GREEN").sum()))

col_map, col_info = st.columns([1.5, 1])
with col_map:
    st.subheader("Tamil Nadu 38-District Polygon Heat Risk Map")
    m = folium.Map(location=[10.85, 78.65], zoom_start=7, tiles="OpenStreetMap")
    raw_geo = load_tn_districts_geojson()
    if raw_geo:
        enriched_geo = attach_risk_to_geojson(raw_geo, df)
        folium.GeoJson(
            enriched_geo,
            style_function=lambda feat: {
                "fillColor": TIER_COLORS.get(feat["properties"].get("Alert_Tier", "GREEN"), "#16a34a"),
                "color": "#1e293b",
                "weight": 1.2,
                "fillOpacity": 0.68,
            },
            tooltip=folium.GeoJsonTooltip(
                fields=["District", "Tamil_Name", "Alert_Tier", "Composite_Score", "Heat_Index", "Max_Temp"],
                aliases=["District:", "Tamil:", "Risk Tier:", "Score:", "Heat Index (°C):", "Max Temp (°C):"],
                sticky=True
            )
        ).add_to(m)
    else:
        for _, row in df.iterrows():
            folium.CircleMarker(
                location=[row["Lat"], row["Lon"]], radius=10, color="#fff", weight=1,
                fill=True, fill_color=TIER_COLORS[row["Alert Tier"]], fill_opacity=0.85,
                tooltip=f"{row['District']}: {row['Alert Tier']} ({row['Composite Score']})"
            ).add_to(m)
    st_folium(m, width=None, height=490, returned_objects=[])

with col_info:
    st.subheader("District Action Inspector")
    sel = st.selectbox("Select District", df["District"].tolist())
    r = df[df["District"] == sel].iloc[0]
    st.markdown(f"### {r['District']} ({r['Tamil Name']}) — **{r['Alert Tier']}**")
    st.write(f"**LGD:** `{r['LGD']}` | **Zone:** {r['Zone']} | **Heat Index:** `{r['Heat Index (C)']} C` | **Score:** `{r['Composite Score']}/100`")
    st.info(f"**TN HAP Action:** {r['Recommended TN HAP Action']}")

tab1, tab2 = st.tabs(["All 38 Districts Table", "Live Tamil News RSS Scraper"])
with tab1:
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Download CSV Report", df.to_csv(index=False).encode("utf-8"), f"TN_HEAT_WATCH_Day{day_offset}.csv", "text/csv")

with tab2:
    if st.button("Scan Live Tamil News Feeds"):
        news_df = scrape_tamil_news_rss()
        if not news_df.empty:
            st.dataframe(news_df, use_container_width=True, hide_index=True)
        else:
            st.info("No acute heatstroke headlines in latest RSS items.")

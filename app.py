"""Mission-control-inspired Streamlit dashboard for NASA NeoWs data."""

from datetime import date, timedelta

import streamlit as st

from src.asteroid_view import asteroid_model, distance_diagram
from src.charts import distance_diameter_chart, lunar_distribution_chart
from src.neows import NeoWsError, cache_pull_dates, load_objects

st.set_page_config(page_title="Orbit Atlas | NEO Observatory", page_icon="🪐", layout="wide")

st.markdown("""
<style>
.stApp {
  background-color: #080e1c;
  background-image: radial-gradient(1px 1px at 13px 31px, #7994bb 90%, transparent),
    radial-gradient(1px 1px at 74px 83px, #58749e 90%, transparent),
    radial-gradient(1.5px 1.5px at 117px 19px, #a4bde2 90%, transparent),
    radial-gradient(ellipse at 85% 0%, #18284a 0%, transparent 40%);
  background-size: 151px 127px, 193px 173px, 263px 211px, 100% 650px;
  background-repeat: repeat, repeat, repeat, no-repeat;
}
.block-container {max-width: 1440px; padding-top: 2rem;}
.orbit-hero {
  border: 1px solid #34466b; border-radius: 22px; padding: clamp(20px, 4vw, 42px);
  background: radial-gradient(ellipse at 90% 20%, #304578 0%, transparent 43%),
    linear-gradient(115deg, #111b31, #11172b 70%);
  position: relative; overflow: hidden; margin-bottom: 22px;
}
.orbit-hero:after {
  content: ""; position: absolute; width: 230px; height: 230px; right: -65px; top: -100px;
  border: 1px solid #6e8bc1; border-radius: 50%; transform: rotate(-25deg) scaleY(.55);
  box-shadow: 0 0 0 18px #829ee51c, 0 0 0 40px #829ee514, 0 0 0 66px #829ee50c;
  pointer-events: none;
}
.orbit-kicker {font: 700 11px/1.4 monospace; letter-spacing: .22em; color: #94b8ff;}
.orbit-title {font-size: clamp(34px, 6vw, 70px); font-weight: 750; line-height: 1.08;
  letter-spacing: -.055em; margin: 10px 0; color: #edf3ff;}
.orbit-sub {color: #b9c9e6; font-size: clamp(14px, 2vw, 19px); max-width: 640px;}
[data-testid="stMetric"] {background: #111c30; border: 1px solid #293c5d;
  border-radius: 15px; padding: 12px 16px;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color: #304469 !important;}
.orbit-label {font: 700 11px/1.5 monospace; letter-spacing: .16em; color: #8fb1f3;}
@media (max-width: 640px) {
  .block-container {padding: 1rem .8rem;}
  [data-testid="stMetric"] {padding: 8px;}
}
</style>
<div class="orbit-hero">
  <div class="orbit-kicker">◉ &nbsp; ORBIT ATLAS &nbsp; / &nbsp; NEO OBSERVATORY</div>
  <div class="orbit-title">Near-Earth Observatory</div>
  <div class="orbit-sub">Explore close approaches, inspect individual objects and compare their paths through the near-Earth neighborhood.</div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### Observation controls")
    today = date.today()
    with st.form("date_range"):
        selected = st.date_input("Approach date range", (today, today + timedelta(days=6)))
        refresh = st.checkbox("Refresh cached NASA data")
        submitted = st.form_submit_button("Load approaches", use_container_width=True)
    st.markdown("### Filter the catalog")
    hazard_only = st.checkbox("Potentially hazardous only")
    query = st.text_input("Search name or NASA ID").strip()
    sort = st.selectbox("Sort by", ["Miss distance (km)", "Diameter midpoint (m)",
                                   "Speed (km/h)", "Date", "Name"], index=1)
    descending = st.checkbox("Descending order", value=True)
    st.caption("Source · NASA NeoWs / JPL")

if submitted or "approaches" not in st.session_state:
    if not isinstance(selected, (tuple, list)) or len(selected) != 2:
        st.warning("Select both a start and an end date in Observation controls.")
        st.stop()
    start, end = selected
    try:
        with st.spinner("Loading NASA approaches…"):
            data = load_objects(start, end, refresh=refresh if submitted else False)
        st.session_state["approaches"] = data
        st.session_state["pull_dates"] = cache_pull_dates(start, end)
        st.session_state["range_label"] = f"{start} to {end}"
    except (NeoWsError, ValueError, OSError) as exc:
        st.error(str(exc))
        st.stop()

st.caption(f"OBSERVATION WINDOW  ·  {st.session_state['range_label']}  |  "
           f"Cache pull dates (UTC)  ·  {', '.join(st.session_state['pull_dates'])}")
frame = st.session_state["approaches"].copy()
if hazard_only:
    frame = frame[frame["hazardous"] == True]
if query:
    frame = frame[frame["name"].str.contains(query, case=False, regex=False)
                  | frame["neo_id"].str.contains(query, case=False, regex=False)]
sort_column = {"Miss distance (km)": "miss_km", "Diameter midpoint (m)": "diameter_mid_m",
               "Speed (km/h)": "speed_kmh", "Date": "date", "Name": "name"}[sort]
frame = frame.sort_values(sort_column, ascending=not descending).reset_index(drop=True)
if frame.empty:
    st.warning("No approaches match this observation window and these filters.")
    st.stop()

st.markdown('<div class="orbit-label">01 / OBJECT INSPECTOR</div>', unsafe_allow_html=True)
labels = [f"{row['name']} · {row['date']} · ID {row['neo_id']}" for _, row in frame.iterrows()]
selected_label = st.selectbox("Choose an asteroid approach", labels, key="object_selection")
row = frame.iloc[labels.index(selected_label)]
with st.container(border=True):
    model_col, detail_col = st.columns([1.35, 1])
    with model_col:
        st.markdown("### 3D surface explorer")
        st.caption("Drag to rotate · Scroll or pinch to zoom · Use the toolbar to reset the view")
        st.plotly_chart(asteroid_model(str(row["neo_id"])), use_container_width=True,
                        theme=None, config={"displaylogo": False, "scrollZoom": True},
                        key=f"model_{row['neo_id']}")
        st.caption("Procedural illustration only. This surface is not a measured shape or a real image.")
    with detail_col:
        st.markdown("### Selected approach")
        st.markdown(f"**{row['name']}**")
        st.caption(f"NASA ID {row['neo_id']}  ·  Approach date {row['date']}")
        if row["hazardous"]:
            st.warning("Potentially hazardous classification")
        else:
            st.info("Not classified as potentially hazardous")
        a, b = st.columns(2)
        a.metric("Miss distance (LD)", f"{row['lunar_distances']:.2f}")
        b.metric("Speed (km/h)", f"{row['speed_kmh']:,.0f}")
        st.metric("Estimated diameter range (m)",
                  f"{row['diameter_min_m']:,.1f}–{row['diameter_max_m']:,.1f}")
        st.caption(f"Miss distance: {row['miss_km']:,.0f} km")
        st.plotly_chart(distance_diagram(float(row["lunar_distances"])),
                        use_container_width=True, theme=None, config={"displayModeBar": False})
        st.caption("Radial distance comparison only. Positions do not show orbital direction.")

st.info("Estimated diameter is a brightness-derived uncertainty range (min/max), not an exact measurement. "
        "Potentially hazardous is an orbit/size classification, not an impact prediction. "
        "Distances use km or LD, diameter uses m, and speed uses km/h.")

st.markdown('<div class="orbit-label">02 / OBSERVATION ANALYTICS</div>', unsafe_allow_html=True)
left, right = st.columns(2)
left.metric("Approaches (count)", f"{len(frame):,}")
right.metric("Potentially hazardous (count)", f"{int(frame['hazardous'].sum()):,}")
scatter, distribution = st.tabs(["Distance vs. diameter", "Lunar distance distribution"])
with scatter:
    st.caption("Error bars show estimated diameter ranges. Red markers indicate the hazardous classification.")
    st.plotly_chart(distance_diameter_chart(frame), use_container_width=True)
with distribution:
    st.plotly_chart(lunar_distribution_chart(frame), use_container_width=True)

st.markdown('<div class="orbit-label">03 / APPROACH CATALOG</div>', unsafe_allow_html=True)
st.dataframe(frame, use_container_width=True, hide_index=True,
             column_config={
                 "diameter_min_m": "Min diameter (m)", "diameter_max_m": "Max diameter (m)",
                 "diameter_mid_m": "Diameter midpoint (m)", "miss_km": "Miss distance (km)",
                 "lunar_distances": "Miss distance (LD)", "speed_kmh": "Speed (km/h)",
             })
st.download_button("Download filtered CSV", frame.to_csv(index=False).encode("utf-8"),
                   file_name="neows_approaches.csv", mime="text/csv")

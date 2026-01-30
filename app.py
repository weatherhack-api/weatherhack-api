import streamlit as st
import httpx
import json
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Weatherhack API Dashboard",
    page_icon="🌤️",
    layout="wide",
)

# Custom CSS for glassmorphic premium look
st.markdown(
    """
    <style>
    .main {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        color: white;
    }
    .stApp {
        background: transparent;
    }
    [data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
    }
    .stMetric {
        background: rgba(255, 255, 255, 0.1);
        padding: 15px;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .stJson {
        background-color: #0e1117;
        border-radius: 5px;
        padding: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌤️ Weatherhack API Dashboard")
st.markdown("---")

# Sidebar - API Configuration
st.sidebar.header("🔑 API Configuration")
api_base_url = st.sidebar.text_input("API Base URL", value="http://localhost:8000")
access_key = st.sidebar.text_input(
    "Access Key", value="b55a6ab9aec1ab156c0b46f0a9ef93dd", type="password"
)

st.sidebar.markdown("---")
st.sidebar.subheader("📍 Quick Test")
query = st.sidebar.text_input("Location Query", value="New York")
units = st.sidebar.selectbox(
    "Units",
    options=["m", "f", "s"],
    format_func=lambda x: {"m": "Metric", "f": "Fahrenheit", "s": "Scientific"}[x],
)

# Main Area - Tabs
tab1, tab2, tab3 = st.tabs(
    ["🌤️ Current Weather", "📅 Forecast / Historical", "🔍 Autocomplete"]
)

with tab1:
    st.header("Real-time Weather Data")
    if st.button("Fetch Current Weather"):
        with st.spinner("Requesting data..."):
            try:
                url = f"{api_base_url}/current"
                params = {"access_key": access_key, "query": query, "units": units}
                response = httpx.get(url, params=params, timeout=10.0)

                if response.status_code == 200:
                    data = response.json()

                    # Dashboard Layout
                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.metric("Temperature", f"{data['current']['temperature']}°")
                        st.write(f"Feels like: {data['current']['feelslike']}°")
                    with col2:
                        st.metric("Humidity", f"{data['current']['humidity']}%")
                        st.write(f"Cloudcover: {data['current']['cloudcover']}%")
                    with col3:
                        st.metric("Wind Speed", f"{data['current']['wind_speed']}")
                        st.write(
                            f"Direction: {data['current']['wind_dir']} ({data['current']['wind_degree']}°)"
                        )
                    with col4:
                        st.metric("UV Index", f"{data['current']['uv_index']}")
                        st.write(f"Visibility: {data['current']['visibility']} km")

                    st.markdown("### 🍃 Air Quality Indices")
                    aq = data["current"].get("air_quality")
                    if aq:
                        aq_col1, aq_col2, aq_col3 = st.columns(3)
                        with aq_col1:
                            st.write(f"**PM2.5**: {aq['pm2_5']}")
                            st.write(f"**PM10**: {aq['pm10']}")
                        with aq_col2:
                            st.write(f"**CO**: {aq['co']}")
                            st.write(f"**NO2**: {aq['no2']}")
                        with aq_col3:
                            st.write(f"**US EPA Index**: {aq.get('us-epa-index')}")
                            st.write(f"**GB DEFRA Index**: {aq.get('gb-defra-index')}")

                    st.markdown("### 📜 Raw JSON Response")
                    st.json(data)
                else:
                    st.error(f"Error {response.status_code}: {response.text}")
            except Exception as e:
                st.error(f"Request failed: {str(e)}")

with tab2:
    st.header("Historical & Forecast Data")
    sub_tab1, sub_tab2 = st.tabs(["7-Day Forecast", "Historical Query"])

    with sub_tab1:
        if st.button("Get Forecast"):
            params = {
                "access_key": access_key,
                "query": query,
                "forecast_days": 7,
                "units": units,
            }
            res = httpx.get(f"{api_base_url}/forecast", params=params)
            if res.status_code == 200:
                st.json(res.json())
            else:
                st.error(res.text)

    with sub_tab2:
        hist_date = st.date_input("Select Date", value=datetime.now())
        if st.button("Get Historical"):
            params = {
                "access_key": access_key,
                "query": query,
                "historical_date": hist_date.isoformat(),
                "units": units,
            }
            res = httpx.get(f"{api_base_url}/historical", params=params)
            if res.status_code == 200:
                st.json(res.json())
            else:
                st.error(res.text)

with tab3:
    st.header("Location Autocomplete")
    ac_query = st.text_input("Type a city name...", value="San Fran")
    if st.button("Search Suggestions"):
        params = {"access_key": access_key, "query": ac_query}
        res = httpx.get(f"{api_base_url}/autocomplete", params=params)
        if res.status_code == 200:
            data = res.json()
            if data.get("locations"):
                df = pd.DataFrame(data["locations"])
                st.table(df[["name", "country", "region", "timezone_id"]])
            else:
                st.info("No suggestions found.")
        else:
            st.error(res.text)

st.markdown("---")
st.caption("Weatherhack API | Zero-Cost Infrastructure | Open-Meteo & Nominatim")

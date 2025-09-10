import streamlit as st
import pandas as pd
import requests
from datetime import datetime

# 📁 Local CSV path
CSV_PATH = "9ef84268-d588-465a-a308-a864a43d0070.csv"

# 🔑 API details
API_URL = "https://api.data.gov.in/resource/35985678-0d79-46b4-9ed6-6f13308a1d24"
API_KEY = "579b464db66ec23bdd00000127c644494c964eb77c7e8945e600e246"

# 🚀 Load CSV with caching
@st.cache_data
def load_csv(path):
    df = pd.read_csv(path)
    df.drop(columns=["Arrival_Date"], inplace=True)
    return df

# 🔧 Reusable dropdown logic
def get_states(df):
    return sorted(df["State"].dropna().unique())

def get_districts(df, state):
    return sorted(df[df["State"] == state]["District"].dropna().unique())

def get_commodities(df, district):
    return sorted(df[df["District"] == district]["Commodity"].dropna().unique())

def get_markets(df, district, commodity):
    filtered = df[(df["District"] == district) & (df["Commodity"] == commodity)]
    return sorted(filtered["Market"].dropna().unique())

# 🌐 API fetch function
def fetch_market_data(state, district, market, commodity, arrival_date, limit=10):
    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": limit,
        "filters[State]": state,
        "filters[District]": district,
        "filters[Market]": market,
        "filters[Commodity]": commodity,
        "filters[Arrival_Date]": arrival_date.strftime("%d-%m-%Y")
    }
    response = requests.get(API_URL, params=params, headers={"accept": "application/json"})
    if response.status_code == 200:
        data = response.json()
        if data.get("count", 0) > 0:
            return data["records"]
        else:
            return "⚠️ No records found for the given filters."
    else:
        return f"❌ Error: {response.status_code} - {response.text}"

# 🧭 UI starts here
st.title("📈 Agmarknet Market Data Explorer")
st.markdown("Choose between today's data (CSV) or historical fetch (API).")

# 📌 Mode selector
mode = st.radio("Select data source:", ["📁 Today's CSV", "🌐 Historical API"])

# Load CSV for dropdown population
df = load_csv(CSV_PATH)

# 🌍 State selection
states = get_states(df)
selected_state = st.selectbox("📍 Select State", states)

# 🏞️ District selection
districts = get_districts(df, selected_state)
selected_district = st.selectbox("🏞️ Select District", districts)

# 🥦 Commodity selection
commodities = get_commodities(df, selected_district)
selected_commodity = st.selectbox("🥬 Select Commodity", commodities)

# 🏪 Market selection
markets = get_markets(df, selected_district, selected_commodity)
if markets:
    selected_market = st.selectbox("🏪 Select Market", markets)
else:
    st.warning("⚠️ No markets found for this district and commodity combination.")
    selected_market = None

# 🔍 Data display
if selected_market:
    if mode == "📁 Today's CSV":
        preview_df = df[
            (df["State"] == selected_state) &
            (df["District"] == selected_district) &
            (df["Commodity"] == selected_commodity) &
            (df["Market"] == selected_market)
        ]
        if not preview_df.empty:
            st.markdown("### 📊 Today's Market Data")
            st.dataframe(preview_df, use_container_width=True)
        else:
            st.error("❌ No matching records found in today's CSV.")
    else:
        arrival_date = st.date_input("📅 Select Arrival Date", value=datetime.today())
        if st.button("🔍 Fetch from API"):
            result = fetch_market_data(
                selected_state, selected_district, selected_market,
                selected_commodity, arrival_date
            )
            if isinstance(result, str):
                st.warning(result)
            else:
                st.success(f"✅ Found {len(result)} records")
                st.dataframe(result, use_container_width=True)

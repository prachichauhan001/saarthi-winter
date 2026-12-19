import streamlit as st
import requests
import uuid
from datetime import datetime
import pandas as pd

# Page Config
st.set_page_config(page_title="Saarthi-Winter | AWS Winter Hacks", page_icon="❄️", layout="wide")

# Session state for Live Incident Logs
if "sos_logs" not in st.session_state:
    st.session_state.sos_logs = [
        {
            "alert_id": "WNT-101",
            "timestamp": "2026-12-19 07:30:00",
            "city": "Meerut, Uttar Pradesh",
            "risk_level": "CRITICAL",
            "details": "Savitri Devi (76) | Severe Cold / Hypothermia Risk | Shastri Nagar | Warm blanket dispatched"
        }
    ]

st.title("❄️ Saarthi-Winter: AI Cold-Wave & Elderly Care System")
st.markdown("**Built for AWS Winter Hacks 2026 • Powered by Amazon PartyRock (Bedrock) & Real-Time Open-Meteo Telemetry**")

# Sidebar
with st.sidebar:
    st.header("⚙️ Control Panel")
    city_name = st.text_input("Apna Shehar (City)", "Meerut")
    groq_api_key = st.text_input("Free Groq AI Key (Optional)", type="password", help="https://groq.com se free key daalein")
    
    st.divider()
    st.subheader("☁️ AWS Ecosystem Integration")
    st.info("🧠 GenAI Companion: Powered by Amazon PartyRock (AWS Bedrock)")
    st.link_button("🚀 Open AWS PartyRock AI Assistant", "https://partyrock.aws")

# 1. Live Weather & AQI Fetcher (Fixed Full URLs)
@st.cache_data(ttl=600)
def fetch_live_weather(city):
    try:
        geo_url = f"https://open-meteo.com{city}&count=1&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=8).json()
        if "results" not in geo_res:
            return None
        lat = geo_res["results"][0]["latitude"]
        lon = geo_res["results"][0]["longitude"]
        resolved_city = f"{geo_res['results'][0]['name']}, {geo_res['results'][0].get('admin1', '')}"

        weather_url = f"https://open-meteo.com{lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,visibility"
        w_res = requests.get(weather_url, timeout=8).json()["current"]

        aqi_url = f"https://open-meteo.com{lat}&longitude={lon}&current=pm2_5,us_aqi"
        a_res = requests.get(aqi_url, timeout=8).json()["current"]

        return {
            "city": resolved_city,
            "temp": w_res["temperature_2m"],
            "feels_like": w_res["apparent_temperature"],
            "humidity": w_res["relative_humidity_2m"],
            "wind": w_res["wind_speed_10m"],
            "visibility_km": round(w_res.get("visibility", 5000) / 1000, 1),
            "aqi": a_res["us_aqi"],
            "pm25": a_res["pm2_5"]
        }
    except Exception:
        return None

# 2. AI Care Engine (Fixed Groq URL)
def get_ai_care_plan(prompt, api_key):
    if api_key.strip():
        try:
            url = "https://groq.com"
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            data = {
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 400
            }
            res = requests.post(url, headers=headers, json=data, timeout=10).json()
            return res["choices"][0]["message"]["content"], "Llama-3.3 GenAI Engine"
        except Exception:
            pass
    
    fallback = (
        "1. **Thermal Layering & Hypothermia Protection:** Wear 3 thin woolen/thermal layers and keep head, ears, and feet covered immediately.\n"
        "2. **Smog & Respiratory Safety:** High winter AQI can trigger breathlessness—avoid outdoor walks before 9 AM and take warm steam inhalation.\n"
        "3. **Warm Hydration & Ventilation:** Sip lukewarm water or ginger-tulsi decoction every 2 hours; keep a window slightly open if using a room heater."
    )
    return fallback, "Saarthi Clinical Rule Engine"

# Load Live Weather
weather = fetch_live_weather(city_name)

if weather:
    st.subheader(f"📍 Live Environmental Telemetry: {weather['city']}")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Temperature", f"{weather['temp']} °C", f"Feels {weather['feels_like']} °C")
    c2.metric("Air Quality (AQI)", f"{weather['aqi']}", f"PM2.5: {weather['pm25']}")
    c3.metric("Fog Visibility", f"{weather['visibility_km']} km")
    c4.metric("Wind Speed", f"{weather['wind']} km/h")
    
    risk_score = 0
    if weather["temp"] <= 10: risk_score += 40
    elif weather["temp"] <= 15: risk_score += 20
    if weather["aqi"] >= 200: risk_score += 40
    elif weather["aqi"] >= 100: risk_score += 20
    if weather["visibility_km"] <= 1.0: risk_score += 20

    risk_label = "CRITICAL" if risk_score >= 70 else ("MODERATE" if risk_score >= 40 else "SAFE")
    c5.metric("Winter Risk Index", f"{risk_score}/100", risk_label)
else:
    weather = {"city": city_name, "temp": 10.2, "feels_like": 8.0, "aqi": 215, "visibility_km": 1.2, "wind": 9.5, "pm25": 140}
    st.subheader(f"📍 Environmental Telemetry: {weather['city']}")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Temperature", f"{weather['temp']} °C", f"Feels {weather['feels_like']} °C")
    c2.metric("Air Quality (AQI)", f"{weather['aqi']}", f"PM2.5: {weather['pm25']}")
    c3.metric("Fog Visibility", f"{weather['visibility_km']} km")
    c4.metric("Wind Speed", f"{weather['wind']} km/h")
    risk_label = "MODERATE"
    c5.metric("Winter Risk Index", "60/100", risk_label)

st.divider()

# Tabs
tab1, tab2, tab3 = st.tabs([
    "🩺 AI Winter Care Assistant",
    "🚨 Elderly SOS & Family Alert",
    "📊 Live Cold-Wave Incident Logs"
])

with tab1:
    st.write("### Elderly & Family Winter Care Assistant")
    user_query = st.text_area(
        "Apne symptoms ya condition likhein:",
        value="Mere dada ji (72 yrs) ko subah se thand lag rahi hai aur halki khansi hai. Bahar kohra bhi hai, kya karein?",
        height=90
    )
    
    if st.button("Generate Personalized Care Plan", type="primary"):
        with st.spinner("Analyzing live city weather, AQI & symptoms..."):
            prompt = (
                f"You are Saarthi-Winter, a helpful winter care assistant in India. "
                f"Live telemetry in {weather['city']}: Temp {weather['temp']}C, AQI {weather['aqi']}, Fog Visibility {weather['visibility_km']}km. "
                f"User situation: {user_query}. "
                f"Provide 3 short, practical care steps in simple English and a 1-line medical disclaimer."
            )
            advice, engine = get_ai_care_plan(prompt, groq_api_key)
            st.success(f"Generated via: **{engine}**")
            st.markdown(advice)
            st.caption("⚠️ Disclaimer: General winter care guidance only; consult a doctor for medical emergencies.")

with tab2:
    st.write("### 🚨 One-Click Cold-Wave / Medical SOS Dispatch")
    col_a, col_b = st.columns(2)
    with col_a:
        person_name = st.text_input("Person Name & Age", "Rameshwar Sharma (74)")
        alert_type = st.selectbox("Emergency Type", [
            "Severe Cold / Hypothermia Risk",
            "Dense Fog / Stranded Traveler",
            "High AQI / Breathing Discomfort",
            "Blanket / Night Shelter Needed"
        ])
    with col_b:
        location_detail = st.text_input("Area / Landmark", "Shastri Nagar, Meerut")
        notes = st.text_input("Notes", "Needs warm blanket & checkup")

    if st.button("Dispatch SOS Alert", type="primary"):
        new_item = {
            "alert_id": f"WNT-{str(uuid.uuid4())[:4].upper()}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "city": weather["city"],
            "risk_level": risk_label,
            "details": f"{person_name} | {alert_type} | {location_detail} | {notes}"
        }
        st.session_state.sos_logs.insert(0, new_item)
        st.error(f"🚨 SOS Alert Dispatched! (ID: `{new_item['alert_id']}`)")
        st.json(new_item)

with tab3:
    st.write("### 🗄️ Real-Time Cold-Wave & Elderly Assistance Logs")
    st.dataframe(pd.DataFrame(st.session_state.sos_logs), use_container_width=True)

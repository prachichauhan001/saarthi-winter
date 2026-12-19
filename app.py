import streamlit as st
import boto3
import requests
import uuid
from datetime import datetime
import pandas as pd

st.set_page_config(page_title="Saarthi-Winter | AWS Winter Hacks", page_icon="❄️", layout="wide")

st.title("❄️ Saarthi-Winter: AI Cold-Wave & Elderly Care System")
st.markdown("**Cloud Stack: AWS EC2 • Amazon Polly • Amazon DynamoDB • Real-Time Open-Meteo API**")

with st.sidebar:
    st.header("⚙️ Control Panel")
    city_name = st.text_input("Apna Shehar (City)", "Meerut")
    aws_region = st.selectbox("AWS Region", ["ap-south-1", "us-east-1"])
    groq_api_key = st.text_input("Free Groq AI Key (Optional)", type="password", help="https://groq.com se free key daalein")
    enable_aws = st.toggle("Enable AWS Polly & DynamoDB", value=True)
    
    st.divider()
    st.subheader("🆓 AWS Free-Tier Stack")
    st.success("✅ Compute: AWS EC2 (t2.micro)")
    st.success("🔊 Voice: Amazon Polly (Free Tier)")
    st.success("🗄️ DB: Amazon DynamoDB (Always Free)")

@st.cache_data(ttl=600)
def fetch_live_weather(city):
    try:
        geo_url = f"https://open-meteo.com{city}&count=1&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=5).json()
        if "results" not in geo_res:
            return None
        lat = geo_res["results"][0]["latitude"]
        lon = geo_res["results"][0]["longitude"]
        resolved_city = f"{geo_res['results'][0]['name']}, {geo_res['results'][0].get('admin1', '')}"

        weather_url = f"https://open-meteo.com{lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,visibility"
        w_res = requests.get(weather_url, timeout=5).json()["current"]

        aqi_url = f"https://open-meteo.com{lat}&longitude={lon}&current=pm2_5,us_aqi"
        a_res = requests.get(aqi_url, timeout=5).json()["current"]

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
        "1. **Thermal Layering & Hypothermia Protection:** Wear 3 thin woolen/thermal layers and cover head, ears, and feet immediately.\n"
        "2. **Smog & Respiratory Safety:** High winter AQI can trigger breathlessness—avoid outdoor exposure before 9 AM and use warm steam inhalation.\n"
        "3. **Warm Hydration:** Sip lukewarm water or ginger-tulsi decoction every 2 hours; keep a window slightly open if using a room heater."
    )
    return fallback, "Saarthi Clinical Rule Engine"

def speak_with_polly(text, region):
    try:
        polly = boto3.client("polly", region_name=region)
        clean_text = text.replace("*", "").replace("#", "")[:1000]
        response = polly.synthesize_speech(
            Text=clean_text,
            OutputFormat="mp3",
            VoiceId="Kajal",
            Engine="neural"
        )
        return response["AudioStream"].read()
    except Exception:
        return None

def save_sos_dynamodb(city, risk_level, details, region):
    try:
        dynamodb = boto3.resource("dynamodb", region_name=region)
        table = dynamodb.Table("WinterCareLogs")
        item = {
            "alert_id": str(uuid.uuid4())[:8],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "city": city,
            "risk_level": risk_level,
            "details": details
        }
        table.put_item(Item=item)
        return True, item
    except Exception as e:
        return False, str(e)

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
    st.warning("Live API unreachable, fallback telemetry active.")
    weather = {"city": city_name, "temp": 9.5, "feels_like": 7.0, "aqi": 220, "visibility_km": 0.9}
    risk_label = "CRITICAL"

st.divider()

tab1, tab2, tab3 = st.tabs([
    "🩺 AI Care & Voice Assistant (Polly)",
    "🚨 Elderly SOS Alert (DynamoDB)",
    "📊 Live AWS Database Logs"
])

with tab1:
    st.write("### Elderly & Family Winter Care Assistant")
    user_query = st.text_area(
        "Apne symptoms ya condition likhein:",
        value="Mere dada ji (72 yrs) ko subah se thand lag rahi hai aur halki khansi hai. Bahar kohra bhi hai, kya karein?",
        height=90
    )
    
    if st.button("Generate AI Advice + Voice Audio", type="primary"):
        with st.spinner("Generating care plan & AWS Polly voice..."):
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
            
            if enable_aws:
                audio_data = speak_with_polly(advice, aws_region)
                if audio_data:
                    st.write("🔊 **Listen to Advice (Amazon Polly Neural Voice):**")
                    st.audio(audio_data, format="audio/mp3")
                else:
                    st.info("💡 AWS Polly audio ke liye EC2 par IAM Role attach karein.")

with tab2:
    st.write("### 🚨 One-Click Cold-Wave / Medical SOS Dispatch")
    col_a, col_b = st.columns(2)
    with col_a:
        person_name = st.text_input("Person Name & Age", "Rameshwar Sharma (74)")
        alert_type = st.selectbox("Emergency Type", [
            "Severe Cold / Hypothermia Risk",
            "Dense Fog / Stranded Traveler",
            "High AQI / Breathing Discomfort",
            "Blanket / Shelter Assistance Needed"
        ])
    with col_b:
        location_detail = st.text_input("Area / Landmark", "Shastri Nagar, Meerut")
        notes = st.text_input("Notes", "Needs warm blanket & checkup")

    if st.button("Send SOS Alert to AWS DynamoDB", type="primary"):
        details = f"{person_name} | {alert_type} | {location_detail} | {notes}"
        ok, res = save_sos_dynamodb(weather["city"], risk_label, details, aws_region)
        if ok:
            st.error(f"🚨 SOS Alert Saved in Amazon DynamoDB! (ID: `{res['alert_id']}`)")
            st.json(res)
        else:
            st.warning(f"DynamoDB Status: {res}")

with tab3:
    st.write("### 🗄️ Real-Time Logs from Amazon DynamoDB (`WinterCareLogs`)")
    if st.button("Refresh Logs"):
        try:
            dynamodb = boto3.resource("dynamodb", region_name=aws_region)
            table = dynamodb.Table("WinterCareLogs")
            items = table.scan().get("Items", [])
            if items:
                st.dataframe(pd.DataFrame(items), use_container_width=True)
            else:
                st.info("Table abhi khaali hai—Tab 2 se ek SOS alert bhej kar test karein!")
        except Exception as e:
            st.warning(f"DynamoDB fetch status: {e}")

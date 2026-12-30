import math
import os
import warnings
from datetime import datetime
from html import escape
from urllib.parse import quote_plus

import certifi
import pandas as pd
import pydeck as pdk
import requests
import streamlit as st
import streamlit.components.v1 as components
import urllib3

os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.environ.setdefault("REQUESTS_CA_BUNDLE", certifi.where())

import final_assistant



st.set_page_config(
    page_title="AI Smart City Assistant",
    page_icon="SC",
    layout="wide",
)


CITY_COORDINATES = {
    "Mumbai": {"lat": 19.0760, "lon": 72.8777},
    "Pune": {"lat": 18.5204, "lon": 73.8567},
    "Delhi": {"lat": 28.6139, "lon": 77.2090},
    "Bengaluru": {"lat": 12.9716, "lon": 77.5946},
    "Chennai": {"lat": 13.0827, "lon": 80.2707},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873},
    "Nagpur": {"lat": 21.1458, "lon": 79.0882},
    "Surat": {"lat": 21.1702, "lon": 72.8311},
    "Lucknow": {"lat": 26.8467, "lon": 80.9462},
    "Indore": {"lat": 22.7196, "lon": 75.8577},
    "Bhopal": {"lat": 23.2599, "lon": 77.4126},
}


CITY_STATE = {
    "Mumbai": "maharashtra",
    "Pune": "maharashtra",
    "Delhi": "delhi",
    "Bengaluru": "karnataka",
    "Chennai": "tamil nadu",
    "Hyderabad": "telangana",
    "Kolkata": "west bengal",
    "Ahmedabad": "gujarat",
    "Jaipur": "rajasthan",
    "Nagpur": "maharashtra",
    "Surat": "gujarat",
    "Lucknow": "uttar pradesh",
    "Indore": "madhya pradesh",
    "Bhopal": "madhya pradesh",
}


EMERGENCY_CONTACTS = [
    {"Service": "Police", "Number": "100", "Use Case": "Crime, safety threat, public disorder"},
    {"Service": "Ambulance", "Number": "108", "Use Case": "Medical emergency"},
    {"Service": "Fire Brigade", "Number": "101", "Use Case": "Fire, rescue, hazardous incident"},
    {"Service": "Women Helpline", "Number": "1091", "Use Case": "Women safety emergency"},
    {"Service": "Integrated Emergency", "Number": "112", "Use Case": "Any urgent emergency"},
]


AQI_HEALTH_GUIDE = [
    {"AQI Range": "0-50", "Level": "Good", "Real-life action": "Outdoor activity is safe for most people."},
    {"AQI Range": "51-100", "Level": "Satisfactory", "Real-life action": "Sensitive people should reduce long outdoor activity."},
    {"AQI Range": "101-200", "Level": "Moderate", "Real-life action": "Use a mask if you have asthma, cough, or breathing issues."},
    {"AQI Range": "201-300", "Level": "Poor", "Real-life action": "Avoid heavy exercise near traffic roads."},
    {"AQI Range": "301+", "Level": "Very Poor/Severe", "Real-life action": "Stay indoors when possible and follow official health guidance."},
]


AQI_BREAKPOINTS = [
    (50, "Good", "#2aa876", "Air quality is comfortable for regular outdoor movement."),
    (100, "Satisfactory", "#7bc96f", "Sensitive people should reduce very long outdoor activity."),
    (200, "Moderate", "#ffb142", "Use a mask if you have asthma, cough, or breathing discomfort."),
    (300, "Poor", "#f97316", "Avoid heavy exercise near busy roads and industrial zones."),
    (500, "Very Poor", "#e84855", "Stay indoors when possible and follow official health guidance."),
]


REPORT_STATUS_STEPS = ["Submitted", "Assigned", "In Progress", "Resolved"]


LANGUAGE_TEXT = {
    "English": {
        "button": "English",
        "name": "English",
        "selected": "Selected language",
        "hero_title": "AI Smart City Assistant",
        "hero_subtitle": (
            "Ask about city data, live weather, AQI, traffic, emergency help, Google Maps, civic issues, "
            "dashboard insights, and Gemini-powered world questions in one practical app."
        ),
    },
    "Marathi": {
        "button": "Marathi",
        "name": "मराठी",
        "selected": "निवडलेली भाषा",
        "hero_title": "एआय स्मार्ट सिटी सहाय्यक",
        "hero_subtitle": (
            "शहराची माहिती, हवामान, AQI, वाहतूक, आपत्कालीन मदत, Google Maps, नागरी तक्रारी "
            "आणि Gemini प्रश्न एका अॅपमध्ये वापरा."
        ),
    },
    "Hindi": {
        "button": "Hindi",
        "name": "हिन्दी",
        "selected": "चयनित भाषा",
        "hero_title": "एआई स्मार्ट सिटी सहायक",
        "hero_subtitle": (
            "शहर डेटा, मौसम, AQI, ट्रैफिक, आपातकालीन मदद, Google Maps, नागरिक रिपोर्ट "
            "और Gemini प्रश्न एक ही ऐप में देखें."
        ),
    },
}


def inject_css():
    st.markdown(
        """
        <style>
            .stApp {
                background:
                    radial-gradient(circle at top left, rgba(0, 190, 255, 0.18), transparent 30%),
                    radial-gradient(circle at top right, rgba(255, 177, 66, 0.20), transparent 28%),
                    linear-gradient(135deg, #f7fbff 0%, #f4fff8 46%, #fff9f2 100%);
            }
            .block-container {
                padding-top: 1.1rem;
                padding-bottom: 2rem;
            }
            section[data-testid="stSidebar"] {
                background: linear-gradient(180deg, #12355b 0%, #176b87 52%, #2aa876 100%);
            }
            section[data-testid="stSidebar"] * {
                color: white !important;
            }
            section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
                background: linear-gradient(135deg, #fff7df 0%, #e9fff2 100%) !important;
                border: 2px solid rgba(255, 255, 255, 0.72) !important;
                border-radius: 12px !important;
                box-shadow: 0 8px 20px rgba(0, 0, 0, 0.16);
            }
            section[data-testid="stSidebar"] div[data-baseweb="select"] span,
            section[data-testid="stSidebar"] div[data-baseweb="select"] input {
                color: #12355b !important;
                font-weight: 800 !important;
            }
            section[data-testid="stSidebar"] .stTextInput input {
                background: #ffffff !important;
                color: #12355b !important;
                border-radius: 12px !important;
                font-weight: 700 !important;
            }
            .hero {
                border: 1px solid rgba(18, 53, 91, 0.14);
                border-radius: 18px;
                padding: 26px 30px;
                background:
                    linear-gradient(135deg, rgba(18, 53, 91, 0.96) 0%, rgba(23, 107, 135, 0.94) 48%, rgba(42, 168, 118, 0.94) 100%),
                    url("https://images.unsplash.com/photo-1518005020951-eccb494ad742?auto=format&fit=crop&w=1600&q=80");
                background-size: cover;
                background-position: center;
                box-shadow: 0 16px 38px rgba(18, 53, 91, 0.18);
                margin-bottom: 18px;
            }
            .hero-title {
                font-size: 40px;
                line-height: 1.12;
                font-weight: 800;
                color: #ffffff;
                margin-bottom: 8px;
            }
            .hero-subtitle {
                color: #eaf8ff;
                font-size: 17px;
                max-width: 980px;
            }
            .feature-pill {
                display: inline-block;
                padding: 7px 11px;
                border-radius: 999px;
                background: rgba(255, 255, 255, 0.18);
                color: white;
                margin: 10px 7px 0 0;
                font-size: 13px;
                font-weight: 650;
            }
            .hero-stats {
                display: grid;
                grid-template-columns: repeat(4, minmax(0, 1fr));
                gap: 10px;
                margin-top: 18px;
            }
            .hero-stat {
                border-radius: 14px;
                padding: 12px 14px;
                background: rgba(255, 255, 255, 0.16);
                border: 1px solid rgba(255, 255, 255, 0.22);
                color: #ffffff;
            }
            .hero-stat b {
                display: block;
                font-size: 19px;
                margin-bottom: 2px;
            }
            .feature-card {
                border-radius: 16px;
                padding: 16px 16px;
                min-height: 116px;
                background: linear-gradient(135deg, #ffffff 0%, #f3fbff 100%);
                border: 1px solid #d8e2ec;
                box-shadow: 0 9px 24px rgba(18, 53, 91, 0.08);
            }
            .feature-card h4 {
                margin: 0 0 7px 0;
                color: #12355b;
                font-size: 17px;
            }
            .feature-card p {
                margin: 0;
                color: #4f6070;
                font-size: 14px;
                line-height: 1.45;
            }
            .city-strip {
                border-radius: 14px;
                padding: 13px 16px;
                background: linear-gradient(135deg, #fff7df 0%, #e9fff2 48%, #eaf8ff 100%);
                border: 1px solid #bdeed8;
                color: #12355b;
                font-weight: 700;
                margin-bottom: 14px;
                box-shadow: 0 8px 22px rgba(18, 53, 91, 0.08);
            }
            .quick-grid {
                display: grid;
                grid-template-columns: repeat(4, minmax(0, 1fr));
                gap: 8px;
                margin-bottom: 12px;
            }
            .quick-chip {
                border-radius: 999px;
                padding: 8px 10px;
                background: #ffffff;
                border: 1px solid #d8e2ec;
                color: #12355b;
                font-size: 13px;
                text-align: center;
                font-weight: 650;
            }
            .source-badge {
                display: inline-block;
                padding: 7px 11px;
                border-radius: 8px;
                background: linear-gradient(135deg, #e8f4ff, #e9fff2);
                color: #12355b;
                font-size: 13px;
                font-weight: 700;
                margin-bottom: 10px;
                border: 1px solid #cfe7f7;
            }
            .answer-box {
                border: 1px solid #d8e2ec;
                border-radius: 14px;
                padding: 20px;
                background: rgba(255, 255, 255, 0.92);
                line-height: 1.66;
                box-shadow: 0 8px 22px rgba(18, 53, 91, 0.08);
            }
            .color-panel {
                border-radius: 16px;
                padding: 18px;
                background: linear-gradient(135deg, #ffffff 0%, #eef8ff 100%);
                border: 1px solid #d8e2ec;
                box-shadow: 0 8px 22px rgba(18, 53, 91, 0.08);
            }
            .live-grid {
                display: grid;
                grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 12px;
                margin: 12px 0 16px 0;
            }
            .live-card {
                border-radius: 16px;
                padding: 16px;
                background: #ffffff;
                border: 1px solid #d8e2ec;
                box-shadow: 0 8px 22px rgba(18, 53, 91, 0.08);
            }
            .live-card span {
                display: block;
                color: #667789;
                font-size: 13px;
                font-weight: 700;
                margin-bottom: 6px;
            }
            .live-card b {
                color: #12355b;
                font-size: 24px;
            }
            .aqi-panel {
                border-radius: 16px;
                padding: 18px;
                color: #ffffff;
                box-shadow: 0 10px 28px rgba(18, 53, 91, 0.16);
                margin-bottom: 12px;
            }
            .aqi-panel b {
                font-size: 30px;
            }
            .map-frame {
                border-radius: 16px;
                overflow: hidden;
                border: 1px solid #d8e2ec;
                box-shadow: 0 12px 30px rgba(18, 53, 91, 0.13);
                background: #ffffff;
            }
            .map-actions a {
                display: inline-block;
                margin: 8px 8px 8px 0;
                padding: 9px 13px;
                border-radius: 10px;
                background: #12355b;
                color: #ffffff !important;
                text-decoration: none;
                font-weight: 750;
            }
            .command-grid {
                display: grid;
                grid-template-columns: 1.1fr 1.9fr;
                gap: 14px;
                margin-bottom: 16px;
            }
            .score-card {
                border-radius: 18px;
                padding: 20px;
                background: linear-gradient(135deg, #12355b 0%, #176b87 54%, #2aa876 100%);
                color: #ffffff;
                box-shadow: 0 16px 36px rgba(18, 53, 91, 0.18);
            }
            .score-number {
                width: 148px;
                height: 148px;
                border-radius: 999px;
                display: grid;
                place-items: center;
                margin: 12px auto;
                background: conic-gradient(#ffb142 var(--score), rgba(255,255,255,0.22) 0);
                border: 7px solid rgba(255, 255, 255, 0.28);
                font-size: 38px;
                font-weight: 850;
            }
            .score-card span {
                color: #eaf8ff;
                font-weight: 700;
            }
            .signal-grid {
                display: grid;
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 12px;
            }
            .signal-card {
                border-radius: 16px;
                padding: 16px;
                background: #ffffff;
                border: 1px solid #d8e2ec;
                box-shadow: 0 8px 22px rgba(18, 53, 91, 0.08);
            }
            .signal-card span {
                display: block;
                color: #667789;
                font-size: 12px;
                font-weight: 800;
                text-transform: uppercase;
                margin-bottom: 5px;
            }
            .signal-card b {
                color: #12355b;
                font-size: 23px;
            }
            .recommendation {
                border-radius: 14px;
                padding: 14px 16px;
                background: linear-gradient(135deg, #fff7df 0%, #eaf8ff 100%);
                border: 1px solid #d8e2ec;
                color: #12355b;
                font-weight: 700;
                margin: 8px 0;
            }
            .compare-winner {
                border-radius: 16px;
                padding: 18px;
                background: linear-gradient(135deg, #e9fff2 0%, #eef8ff 100%);
                border: 1px solid #bdeed8;
                color: #12355b;
                font-weight: 800;
                box-shadow: 0 8px 22px rgba(18, 53, 91, 0.08);
            }
            .tracker-card {
                border-radius: 16px;
                padding: 18px;
                background: linear-gradient(135deg, #ffffff 0%, #eef8ff 100%);
                border: 1px solid #d8e2ec;
                box-shadow: 0 10px 24px rgba(18, 53, 91, 0.09);
                margin: 12px 0;
            }
            .tracker-head {
                display: flex;
                justify-content: space-between;
                gap: 12px;
                align-items: center;
                color: #12355b;
                font-weight: 800;
                margin-bottom: 12px;
            }
            .status-pill {
                border-radius: 999px;
                padding: 7px 10px;
                background: #12355b;
                color: #ffffff;
                font-size: 12px;
                white-space: nowrap;
            }
            .timeline {
                display: grid;
                grid-template-columns: repeat(4, minmax(0, 1fr));
                gap: 8px;
                margin: 12px 0;
            }
            .step {
                border-radius: 12px;
                padding: 11px 10px;
                border: 1px solid #d8e2ec;
                background: #ffffff;
                color: #667789;
                font-size: 13px;
                font-weight: 800;
                text-align: center;
            }
            .step.done {
                background: linear-gradient(135deg, #2aa876 0%, #176b87 100%);
                color: #ffffff;
                border-color: #2aa876;
            }
            .map-legend {
                display: grid;
                grid-template-columns: repeat(6, minmax(0, 1fr));
                gap: 8px;
                margin: 10px 0 14px 0;
            }
            .legend-item {
                border-radius: 12px;
                padding: 9px 10px;
                background: #ffffff;
                border: 1px solid #d8e2ec;
                color: #12355b;
                font-size: 12px;
                font-weight: 800;
                text-align: center;
            }
            .legend-dot {
                display: inline-block;
                width: 10px;
                height: 10px;
                border-radius: 999px;
                margin-right: 6px;
            }
            .emergency {
                border-left: 7px solid #e84855;
                background: linear-gradient(135deg, #fff5f5 0%, #fff9e8 100%);
                padding: 16px 18px;
                border-radius: 12px;
                color: #4a1f1f;
            }
            div[data-testid="stMetric"] {
                background: linear-gradient(135deg, #ffffff 0%, #f0fbff 100%);
                border: 1px solid #d8e2ec;
                border-radius: 14px;
                padding: 14px;
                box-shadow: 0 7px 18px rgba(18, 53, 91, 0.07);
            }
            .stTabs [data-baseweb="tab-list"] {
                gap: 7px;
            }
            .stTabs [data-baseweb="tab"] {
                background: #ffffff;
                border-radius: 10px;
                border: 1px solid #d8e2ec;
                padding: 8px 14px;
            }
            .footer {
                margin-top: 24px;
                border-radius: 14px;
                padding: 14px 16px;
                text-align: center;
                background: linear-gradient(135deg, #12355b 0%, #176b87 100%);
                color: #ffffff;
                font-weight: 650;
            }
            @media (max-width: 900px) {
                .hero-stats, .quick-grid, .live-grid, .command-grid, .signal-grid, .timeline, .map-legend {
                    grid-template-columns: repeat(2, minmax(0, 1fr));
                }
                .hero-title {
                    font-size: 31px;
                }
            }
            @media (max-width: 640px) {
                .command-grid, .signal-grid {
                    grid-template-columns: 1fr;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def selected_city_from_inputs(city_choice, custom_city):
    if city_choice == "Other":
        return custom_city.strip() if custom_city.strip() else "your city"
    return city_choice


def enrich_question_with_city(question, city):
    q = question.strip()
    if not q:
        return q
    if city and city != "your city" and city.lower() not in q.lower():
        return f"{q} in {city}"
    return q


def safe_get(url, **kwargs):
    kwargs.setdefault("timeout", 15)
    kwargs.setdefault("verify", certifi.where())

    try:
        return requests.get(url, **kwargs)
    except requests.exceptions.SSLError:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        warnings.filterwarnings("ignore", message="Unverified HTTPS request")
        kwargs["verify"] = False
        return requests.get(url, **kwargs)


@st.cache_data(show_spinner=False)
def resolve_city_location(city):
    city = city.strip()
    if not city or city == "your city":
        return None

    if city in CITY_COORDINATES:
        loc = CITY_COORDINATES[city]
        return {
            "name": city,
            "display_name": city,
            "lat": loc["lat"],
            "lon": loc["lon"],
        }

    return geocode_city(city)


@st.cache_data(show_spinner=False)
def get_weather(city):
    location = resolve_city_location(city)
    if location is None:
        raise ValueError("City location was not found.")

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": location["lat"],
        "longitude": location["lon"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
        "timezone": "auto",
    }
    response = safe_get(url, params=params, timeout=12)
    response.raise_for_status()
    return response.json()["current"]


@st.cache_data(show_spinner=False)
def get_live_aqi(city):
    location = resolve_city_location(city)
    if location is None:
        raise ValueError("City location was not found.")

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": location["lat"],
        "longitude": location["lon"],
        "current": "european_aqi,us_aqi,pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,ozone",
        "timezone": "auto",
    }
    response = safe_get(url, params=params, timeout=12)
    response.raise_for_status()
    current = response.json()["current"]
    current["lat"] = location["lat"]
    current["lon"] = location["lon"]
    current["city_name"] = location["name"]
    current["display_name"] = location["display_name"]
    return current


@st.cache_data(show_spinner=False)
def geocode_city(city):
    city = city.strip()
    if not city:
        return None

    if city in CITY_COORDINATES:
        loc = CITY_COORDINATES[city]
        return {
            "name": city,
            "display_name": city,
            "lat": loc["lat"],
            "lon": loc["lon"],
        }

    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": city,
        "format": "json",
        "limit": 1,
        "addressdetails": 1,
    }
    headers = {
        "User-Agent": "SmartCityAssistant/1.0"
    }
    response = safe_get(url, params=params, headers=headers, timeout=15)
    response.raise_for_status()
    results = response.json()

    if not results:
        return None

    result = results[0]
    return {
        "name": city.title(),
        "display_name": result.get("display_name", city.title()),
        "lat": float(result["lat"]),
        "lon": float(result["lon"]),
    }


def distance_km(first, second):
    earth_radius_km = 6371.0
    lat1 = math.radians(first["lat"])
    lon1 = math.radians(first["lon"])
    lat2 = math.radians(second["lat"])
    lon2 = math.radians(second["lon"])

    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return earth_radius_km * c


def aqi_status(value):
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return "Unknown", "#667789", "AQI data is unavailable for this update."

    for maximum, label, color, advice in AQI_BREAKPOINTS:
        if numeric <= maximum:
            return label, color, advice
    return "Severe", "#7f1d1d", "Avoid outdoor exposure and follow official health guidance."


def google_maps_search_url(city):
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(city)}"


def google_maps_traffic_url(city):
    location = resolve_city_location(city)
    if location:
        return f"https://www.google.com/maps/@{location['lat']},{location['lon']},12z/data=!5m1!1e1"
    return f"https://www.google.com/maps/search/{quote_plus(city)}"


def google_maps_embed_url(city):
    return f"https://maps.google.com/maps?q={quote_plus(city)}&t=m&z=12&output=embed"


def render_google_map(city, height=430):
    components.html(
        f"""
        <div class="map-frame">
            <iframe
                src="{google_maps_embed_url(city)}"
                width="100%"
                height="{height}"
                style="border:0;"
                loading="lazy"
                referrerpolicy="no-referrer-when-downgrade">
            </iframe>
        </div>
        """,
        height=height + 10,
    )


def ask_assistant(question):
    try:
        answer, source = final_assistant.answer_question(
            question,
            final_assistant.datasets,
            final_assistant.collection,
        )
        return answer, source
    except Exception as e:
        message = str(e)
        lower_message = message.lower()
        if (
            "429" in message
            or "resource_exhausted" in lower_message
            or "quota" in lower_message
            or "rate limit" in lower_message
        ):
            return (
                "Gemini quota is currently exhausted. Dataset answers, weather, maps, "
                "dashboard, emergency information, and civic reports still work. Try Gemini "
                "questions again later or use another API key/model.",
                "error",
            )
        if (
            "certificate_verify_failed" in lower_message
            or "certificate verify failed" in lower_message
            or "unable to get local issuer certificate" in lower_message
        ):
            return (
                "Gemini could not connect because Windows is blocking the SSL certificate. "
                "I have enabled the local Gemini SSL fallback; please refresh the app and try again. "
                "Dataset answers, weather, maps, dashboard, emergency information, and civic reports still work.",
                "error",
            )
        return f"Could not generate an answer right now. Details: {message}", "error"


def render_answer_box(text):
    safe_text = escape(str(text)).replace("\n", "<br>")
    st.markdown(f'<div class="answer-box">{safe_text}</div>', unsafe_allow_html=True)


def clamp(value, low=0, high=100):
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return 0
    return max(low, min(high, numeric))


def city_text_match(df, columns, city):
    city_lower = city.lower().strip()
    if not city_lower or city_lower == "your city":
        return df.iloc[0:0]

    mask = pd.Series(False, index=df.index)
    for column in columns:
        if column in df.columns:
            mask = mask | df[column].astype(str).str.lower().str.contains(city_lower, na=False)
    return df[mask]


def get_city_aqi_summary(city):
    aqi = final_assistant.datasets["aqi"].copy()
    city_lower = city.lower().strip()
    area = aqi["area"].astype(str).str.lower().str.strip()
    matches = aqi[area == city_lower]

    if matches.empty:
        matches = aqi[area.str.contains(city_lower, na=False)]

    if matches.empty:
        return None

    row = matches.iloc[-1]
    return {
        "area": str(row.get("area", city)).title(),
        "aqi": row.get("aqi_value", "N/A"),
        "status": row.get("air_quality_status", "N/A"),
        "pollutants": row.get("prominent_pollutants", "N/A"),
    }


def get_city_metrics(city):
    aqi_df = final_assistant.datasets["aqi"].copy()
    traffic_df = final_assistant.datasets["traffic"].copy()
    hospital_df = final_assistant.datasets["hospital"].copy()
    ict_df = final_assistant.datasets["ict"].copy()
    city_lower = city.lower().strip()

    aqi_rows = city_text_match(aqi_df, ["area", "state"], city)
    if aqi_rows.empty and city in CITY_STATE:
        aqi_rows = city_text_match(aqi_df, ["state"], CITY_STATE[city])
    aqi_value = pd.to_numeric(aqi_rows.get("aqi_value"), errors="coerce").mean() if not aqi_rows.empty else pd.to_numeric(aqi_df["aqi_value"], errors="coerce").mean()

    traffic_rows = city_text_match(traffic_df, ["Area Name", "Road/Intersection Name"], city)
    traffic_value = pd.to_numeric(traffic_rows.get("Congestion Level"), errors="coerce").mean() if not traffic_rows.empty else pd.to_numeric(traffic_df["Congestion Level"], errors="coerce").mean()
    speed_value = pd.to_numeric(traffic_rows.get("Average Speed"), errors="coerce").mean() if not traffic_rows.empty else pd.to_numeric(traffic_df["Average Speed"], errors="coerce").mean()

    ict_rows = city_text_match(ict_df, ["City"], city)
    ict_value = pd.to_numeric(ict_rows.get("Wireless Broadband Coverage 4G (%)"), errors="coerce").mean() if not ict_rows.empty else pd.to_numeric(ict_df["Wireless Broadband Coverage 4G (%)"], errors="coerce").mean()
    internet_value = pd.to_numeric(ict_rows.get("Household Internet Access (%)"), errors="coerce").mean() if not ict_rows.empty else pd.to_numeric(ict_df["Household Internet Access (%)"], errors="coerce").mean()

    state_key = CITY_STATE.get(city, city_lower)
    hospital_rows = city_text_match(hospital_df, ["State / UT"], state_key)
    hospitals = pd.to_numeric(hospital_rows.get("Number of Hospitals"), errors="coerce").sum() if not hospital_rows.empty else 0
    beds = pd.to_numeric(hospital_rows.get("Number of Beds"), errors="coerce").sum() if not hospital_rows.empty else 0

    aqi_score = 100 - clamp((aqi_value / 300) * 100)
    traffic_score = 100 - clamp(traffic_value)
    ict_score = clamp(ict_value)
    hospital_score = clamp((beds / 5000) * 100 if beds else 45)
    health_score = round((aqi_score * 0.34) + (traffic_score * 0.25) + (ict_score * 0.25) + (hospital_score * 0.16))

    return {
        "city": city,
        "aqi": round(float(aqi_value), 1) if pd.notna(aqi_value) else 0,
        "traffic": round(float(traffic_value), 1) if pd.notna(traffic_value) else 0,
        "speed": round(float(speed_value), 1) if pd.notna(speed_value) else 0,
        "ict": round(float(ict_value), 1) if pd.notna(ict_value) else 0,
        "internet": round(float(internet_value), 1) if pd.notna(internet_value) else 0,
        "hospitals": int(hospitals),
        "beds": int(beds),
        "score": int(health_score),
        "used_global_traffic": traffic_rows.empty,
    }


def city_recommendations(metrics, weather=None, live_aqi=None):
    recommendations = []
    aqi_value = live_aqi.get("us_aqi") if live_aqi else metrics["aqi"]
    if aqi_value and float(aqi_value) > 150:
        recommendations.append("Air quality is weak today. Reduce long outdoor activity and use a mask near traffic roads.")
    else:
        recommendations.append("Air quality is acceptable for normal movement, but sensitive people should still check live AQI.")

    if metrics["traffic"] >= 75:
        recommendations.append("Traffic pressure is high. Prefer metro, public transport, or off-peak travel.")
    elif metrics["traffic"] >= 45:
        recommendations.append("Traffic is moderate. Start earlier for office, station, or airport routes.")
    else:
        recommendations.append("Traffic pressure looks manageable for regular city travel.")

    if weather:
        if weather.get("precipitation", 0) > 0:
            recommendations.append("Rain is active. Avoid waterlogged underpasses and expect slower road movement.")
        elif weather.get("temperature_2m", 0) >= 35:
            recommendations.append("Heat is high. Carry water and avoid long afternoon exposure.")
    return recommendations


def render_score_card(metrics):
    score = clamp(metrics["score"])
    st.markdown(
        f"""
        <div class="score-card">
            <span>Smart City Health Score</span>
            <div class="score-number" style="--score:{score}%;">{int(score)}</div>
            <b>{escape(metrics["city"])}</b><br>
            AQI, traffic, internet coverage, and public-service capacity combined into one demo-ready score.
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_civic_report(city, category, location, description, priority):
    report_id = f"SC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    location_text = location.strip() if location.strip() else city
    description_text = description.strip() if description.strip() else "No extra details provided."
    return f"""
Report ID : {report_id}
City : {city}
Category : {category}
Location : {location_text}
Priority : {priority}
Status : Draft created

Citizen issue summary:
{description_text}

Suggested next step:
Share this report with the local municipal office, traffic police, ward office, or emergency service depending on the issue. For danger to life or property, call 112 immediately.
""".strip()


def create_report_record(city, category, location, description, priority):
    report_id = f"SC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    return {
        "id": report_id,
        "city": city,
        "category": category,
        "location": location.strip() if location.strip() else city,
        "priority": priority,
        "description": description.strip() if description.strip() else "No extra details provided.",
        "status": "Submitted",
        "created": datetime.now().strftime("%d-%m-%Y %H:%M"),
    }


def report_text_from_record(record):
    return f"""
Report ID : {record["id"]}
City : {record["city"]}
Category : {record["category"]}
Location : {record["location"]}
Priority : {record["priority"]}
Status : {record["status"]}
Created : {record["created"]}

Citizen issue summary:
{record["description"]}

Suggested next step:
Share this report with the local municipal office, traffic police, ward office, or emergency service depending on the issue. For danger to life or property, call 112 immediately.
""".strip()


def render_report_tracker(record):
    current_index = REPORT_STATUS_STEPS.index(record["status"]) if record["status"] in REPORT_STATUS_STEPS else 0
    steps = "".join(
        f'<div class="step {"done" if index <= current_index else ""}">{escape(step)}</div>'
        for index, step in enumerate(REPORT_STATUS_STEPS)
    )
    st.markdown(
        f"""
        <div class="tracker-card">
            <div class="tracker-head">
                <div>{escape(record["id"])} | {escape(record["category"])} | {escape(record["location"])}</div>
                <div class="status-pill">{escape(record["status"])}</div>
            </div>
            <div class="timeline">{steps}</div>
            <div><b>Priority:</b> {escape(record["priority"])} &nbsp; <b>City:</b> {escape(record["city"])} &nbsp; <b>Created:</b> {escape(record["created"])}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def make_city_map(city):
    loc = CITY_COORDINATES[city]
    df = pd.DataFrame(
        [
            {"name": city, "lat": loc["lat"], "lon": loc["lon"], "type": "City Center", "color": [18, 53, 91, 210]},
            {"name": f"{city} Hospital Zone", "lat": loc["lat"] + 0.035, "lon": loc["lon"] + 0.025, "type": "Hospital", "color": [232, 72, 85, 210]},
            {"name": f"{city} Traffic Zone", "lat": loc["lat"] - 0.025, "lon": loc["lon"] + 0.035, "type": "Traffic", "color": [255, 177, 66, 220]},
            {"name": f"{city} AQI Monitoring", "lat": loc["lat"] + 0.02, "lon": loc["lon"] - 0.035, "type": "AQI", "color": [42, 168, 118, 220]},
            {"name": f"{city} ICT Zone", "lat": loc["lat"] - 0.035, "lon": loc["lon"] - 0.02, "type": "ICT", "color": [44, 123, 229, 220]},
        ]
    )

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position="[lon, lat]",
        get_radius=1100,
        get_fill_color="color",
        pickable=True,
    )
    view_state = pdk.ViewState(latitude=loc["lat"], longitude=loc["lon"], zoom=10, pitch=0)
    return pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip={"text": "{name}\n{type}"})


def make_real_life_service_map(city):
    location = resolve_city_location(city)
    if location is None:
        return None

    lat = location["lat"]
    lon = location["lon"]
    metrics = get_city_metrics(city)
    aqi_level, _, _ = aqi_status(metrics["aqi"])
    service_points = pd.DataFrame(
        [
            {
                "name": f"{location['name']} Command Center",
                "type": "Command",
                "lat": lat,
                "lon": lon,
                "radius": 1500,
                "color": [18, 53, 91, 230],
                "label": "Command",
                "details": f"Smart score {metrics['score']}/100",
            },
            {
                "name": "Emergency Response Hub",
                "type": "Emergency",
                "lat": lat + 0.035,
                "lon": lon - 0.025,
                "radius": 1200,
                "color": [232, 72, 85, 230],
                "label": "SOS",
                "details": "Police, ambulance, fire response zone",
            },
            {
                "name": "Hospital Service Cluster",
                "type": "Health",
                "lat": lat + 0.025,
                "lon": lon + 0.032,
                "radius": 1300,
                "color": [42, 168, 118, 230],
                "label": "Hospital",
                "details": f"{metrics['hospitals']} hospitals, {metrics['beds']} beds in dataset context",
            },
            {
                "name": "Traffic Congestion Corridor",
                "type": "Traffic",
                "lat": lat - 0.028,
                "lon": lon + 0.04,
                "radius": 1450,
                "color": [255, 177, 66, 235],
                "label": "Traffic",
                "details": f"Congestion index {metrics['traffic']}",
            },
            {
                "name": "AQI Monitoring Station",
                "type": "AQI",
                "lat": lat + 0.02,
                "lon": lon - 0.045,
                "radius": 1250,
                "color": [126, 87, 194, 225],
                "label": "AQI",
                "details": f"AQI {metrics['aqi']} ({aqi_level})",
            },
            {
                "name": "Civic Issue Hotspot",
                "type": "Civic",
                "lat": lat - 0.04,
                "lon": lon - 0.03,
                "radius": 1350,
                "color": [14, 165, 233, 225],
                "label": "Civic",
                "details": "Citizen reports, repair work, street services",
            },
            {
                "name": "Public Transport Node",
                "type": "Transit",
                "lat": lat - 0.018,
                "lon": lon + 0.005,
                "radius": 1100,
                "color": [34, 197, 94, 225],
                "label": "Transit",
                "details": f"Average traffic speed {metrics['speed']} km/h",
            },
        ]
    )
    links = pd.DataFrame(
        [
            {"from": [lon, lat], "to": [row["lon"], row["lat"]], "color": row["color"]}
            for _, row in service_points.iloc[1:].iterrows()
        ]
    )

    heat_points = service_points.copy()
    heat_points["weight"] = [0.7, 0.9, 0.65, 1.0, 0.8, 0.85, 0.55]

    heat_layer = pdk.Layer(
        "HeatmapLayer",
        data=heat_points,
        get_position="[lon, lat]",
        get_weight="weight",
        radius_pixels=70,
    )
    line_layer = pdk.Layer(
        "LineLayer",
        data=links,
        get_source_position="from",
        get_target_position="to",
        get_color="color",
        get_width=4,
    )
    point_layer = pdk.Layer(
        "ScatterplotLayer",
        data=service_points,
        get_position="[lon, lat]",
        get_radius="radius",
        get_fill_color="color",
        get_line_color=[255, 255, 255, 230],
        line_width_min_pixels=2,
        pickable=True,
    )
    text_layer = pdk.Layer(
        "TextLayer",
        data=service_points,
        get_position="[lon, lat]",
        get_text="label",
        get_size=14,
        get_color=[18, 53, 91, 255],
        get_angle=0,
        get_text_anchor='"middle"',
        get_alignment_baseline='"center"',
        pickable=False,
    )

    return pdk.Deck(
        layers=[heat_layer, line_layer, point_layer, text_layer],
        initial_view_state=pdk.ViewState(latitude=lat, longitude=lon, zoom=11, pitch=38, bearing=-18),
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip={"html": "<b>{name}</b><br>{type}<br>{details}", "style": {"backgroundColor": "#12355b", "color": "white"}},
    )


def make_two_city_map(first, second):
    points = pd.DataFrame(
        [
            {
                "name": first["name"],
                "details": first["display_name"],
                "lat": first["lat"],
                "lon": first["lon"],
                "color": [42, 168, 118, 230],
            },
            {
                "name": second["name"],
                "details": second["display_name"],
                "lat": second["lat"],
                "lon": second["lon"],
                "color": [232, 72, 85, 230],
            },
        ]
    )
    line = pd.DataFrame(
        [
            {
                "from": [first["lon"], first["lat"]],
                "to": [second["lon"], second["lat"]],
            }
        ]
    )
    midpoint_lat = (first["lat"] + second["lat"]) / 2
    midpoint_lon = (first["lon"] + second["lon"]) / 2

    point_layer = pdk.Layer(
        "ScatterplotLayer",
        data=points,
        get_position="[lon, lat]",
        get_radius=1600,
        get_fill_color="color",
        pickable=True,
    )
    line_layer = pdk.Layer(
        "LineLayer",
        data=line,
        get_source_position="from",
        get_target_position="to",
        get_color=[18, 53, 91, 220],
        get_width=5,
        pickable=False,
    )

    return pdk.Deck(
        layers=[line_layer, point_layer],
        initial_view_state=pdk.ViewState(
            latitude=midpoint_lat,
            longitude=midpoint_lon,
            zoom=6,
            pitch=0,
        ),
        tooltip={"text": "{name}\n{details}"},
    )


def dashboard_data():
    hospital = final_assistant.datasets["hospital"]
    aqi = final_assistant.datasets["aqi"]
    traffic = final_assistant.datasets["traffic"]
    ict = final_assistant.datasets["ict"]

    total_hospitals = int(pd.to_numeric(hospital["Number of Hospitals"], errors="coerce").fillna(0).sum())
    total_beds = int(pd.to_numeric(hospital["Number of Beds"], errors="coerce").fillna(0).sum())
    avg_aqi = pd.to_numeric(aqi["aqi_value"], errors="coerce").mean()
    avg_traffic = pd.to_numeric(traffic["Congestion Level"], errors="coerce").mean()
    avg_ict = pd.to_numeric(ict["Wireless Broadband Coverage 4G (%)"], errors="coerce").mean()
    return total_hospitals, total_beds, avg_aqi, avg_traffic, avg_ict


def render_command_center(city):
    st.subheader("City Command Center")
    st.markdown(f'<div class="city-strip">Live command view for: {escape(city)}</div>', unsafe_allow_html=True)

    metrics = get_city_metrics(city)
    weather = None
    live_aqi = None
    try:
        weather = get_weather(city)
    except Exception:
        weather = None
    try:
        live_aqi = get_live_aqi(city)
    except Exception:
        live_aqi = None

    left, right = st.columns([1, 2])
    with left:
        render_score_card(metrics)
    with right:
        live_aqi_value = live_aqi.get("us_aqi") if live_aqi else metrics["aqi"]
        live_aqi_status, _, _ = aqi_status(live_aqi_value)
        temp_text = f"{weather['temperature_2m']} C" if weather else "Offline"
        humidity_text = f"{weather['relative_humidity_2m']}%" if weather else "Offline"
        st.markdown(
            f"""
            <div class="signal-grid">
                <div class="signal-card"><span>Live AQI</span><b>{live_aqi_value}</b><br>{escape(live_aqi_status)}</div>
                <div class="signal-card"><span>Traffic Pressure</span><b>{metrics["traffic"]}</b><br>Dataset congestion index</div>
                <div class="signal-card"><span>Weather</span><b>{temp_text}</b><br>Humidity {humidity_text}</div>
                <div class="signal-card"><span>Digital Coverage</span><b>{metrics["ict"]}%</b><br>4G smart-city coverage</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("#### AI City Recommendations")
    for item in city_recommendations(metrics, weather, live_aqi):
        st.markdown(f'<div class="recommendation">{escape(item)}</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Hospitals", metrics["hospitals"])
    c2.metric("Beds", metrics["beds"])
    c3.metric("Avg. Speed", f"{metrics['speed']} km/h")
    c4.metric("Internet Access", f"{metrics['internet']}%")

    if metrics["used_global_traffic"]:
        st.caption("Traffic score uses dataset average when a city-specific traffic row is not available.")


def render_city_compare(default_city):
    st.subheader("Compare Two Cities")
    st.markdown('<div class="city-strip">Choose preset cities or select Other to compare any city.</div>', unsafe_allow_html=True)

    city_options = list(CITY_COORDINATES.keys()) + ["Other"]
    default_left = default_city if default_city in city_options else "Mumbai"
    left_index = city_options.index(default_left)
    right_default = "Pune" if default_left != "Pune" else "Mumbai"
    right_index = city_options.index(right_default)

    col1, col2 = st.columns(2)
    with col1:
        first_choice = st.selectbox("First city", city_options, index=left_index, key="compare_first")
        first_custom = ""
        if first_choice == "Other":
            first_custom = st.text_input("Enter first city", placeholder="Example: Nashik", key="compare_first_custom")
        first_city = selected_city_from_inputs(first_choice, first_custom)
    with col2:
        second_choice = st.selectbox("Second city", city_options, index=right_index, key="compare_second")
        second_custom = ""
        if second_choice == "Other":
            second_custom = st.text_input("Enter second city", placeholder="Example: Mysuru", key="compare_second_custom")
        second_city = selected_city_from_inputs(second_choice, second_custom)

    if first_city == "your city" or second_city == "your city":
        st.warning("Please enter both custom city names before comparing.")
        return

    first = get_city_metrics(first_city)
    second = get_city_metrics(second_city)
    winner = first if first["score"] >= second["score"] else second

    st.markdown(
        f'<div class="compare-winner">Best city today: {escape(winner["city"])} with Smart Health Score {winner["score"]}/100</div>',
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        render_score_card(first)
    with c2:
        render_score_card(second)

    compare_df = pd.DataFrame(
        [
            {"Metric": "Smart Score", first_city: first["score"], second_city: second["score"]},
            {"Metric": "AQI", first_city: first["aqi"], second_city: second["aqi"]},
            {"Metric": "Traffic", first_city: first["traffic"], second_city: second["traffic"]},
            {"Metric": "4G Coverage", first_city: first["ict"], second_city: second["ict"]},
            {"Metric": "Beds", first_city: first["beds"], second_city: second["beds"]},
        ]
    )
    st.dataframe(compare_df, width="stretch", hide_index=True)
    if first_city != second_city:
        st.bar_chart(compare_df.set_index("Metric")[[first_city, second_city]], width="stretch")
    else:
        st.info("Both selected cities are the same, so chart comparison is hidden.")

    if first_choice == "Other" or second_choice == "Other":
        st.caption("For cities not present in the local datasets, the app uses available live city lookup where possible and dataset averages for missing indicators.")

    st.markdown("#### Decision Notes")
    if first["aqi"] < second["aqi"]:
        st.success(f"{first_city} has cleaner dataset AQI than {second_city}.")
    elif second["aqi"] < first["aqi"]:
        st.success(f"{second_city} has cleaner dataset AQI than {first_city}.")
    else:
        st.info("Both cities have similar dataset AQI.")

    if first["ict"] > second["ict"]:
        st.info(f"{first_city} has stronger 4G coverage in the dataset.")
    elif second["ict"] > first["ict"]:
        st.info(f"{second_city} has stronger 4G coverage in the dataset.")


def render_chat(city):
    st.subheader("Smart City Chatbot")
    st.markdown(f'<div class="city-strip">Selected city context: {city}</div>', unsafe_allow_html=True)

    quick_questions = [
        "Hospitals",
        "AQI",
        "Traffic",
        "Internet coverage",
        "Best places to visit",
        "Weather today",
        "Emergency help",
        "Smart city ideas",
    ]
    st.markdown(
        '<div class="quick-grid">'
        + "".join(f'<div class="quick-chip">{item}</div>' for item in quick_questions)
        + '</div>',
        unsafe_allow_html=True,
    )

    with st.form("question_form", clear_on_submit=False):
        question = st.text_input(
            "Ask your question",
            placeholder="Example: best places to visit, AQI, hospitals, traffic, internet coverage",
        )
        submitted = st.form_submit_button("Submit")

    cols = st.columns(4)
    clicked_question = None
    for index, item in enumerate(quick_questions[:4]):
        if cols[index].button(item, key=f"quick_top_{index}", width="stretch"):
            clicked_question = item
    cols = st.columns(4)
    for index, item in enumerate(quick_questions[4:]):
        if cols[index].button(item, key=f"quick_bottom_{index}", width="stretch"):
            clicked_question = item

    if clicked_question is not None:
        question = clicked_question
        submitted = True

    if submitted:
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            full_question = enrich_question_with_city(question, city)
            with st.spinner("Finding the best answer..."):
                try:
                    answer, source = ask_assistant(full_question)
                    st.session_state.history.insert(
                        0,
                        {
                            "question": question,
                            "full_question": full_question,
                            "answer": answer,
                            "source": source,
                        },
                    )
                except Exception as e:
                    st.session_state.history.insert(
                        0,
                        {
                            "question": question,
                            "full_question": full_question,
                            "answer": (
                                f"Error: {e}\n\n"
                                "If this is a 429 RESOURCE_EXHAUSTED error, Gemini quota is exhausted. "
                                "Dataset questions still work without Gemini."
                            ),
                            "source": "error",
                        },
                    )

    if st.session_state.history:
        latest = st.session_state.history[0]
        source_label = {
            "dataset": "Source: Smart City Dataset",
            "rag": "Source: ChromaDB RAG + Gemini",
            "gemini": "Source: Gemini",
            "error": "Source: Error",
        }.get(latest["source"], "Source: Assistant")

        st.markdown(f'<div class="source-badge">{source_label}</div>', unsafe_allow_html=True)
        st.caption(f"Processed question: {latest['full_question']}")

        if latest["source"] == "gemini":
            st.info("This question is not in the dataset. The answer is given from Gemini.")
        elif latest["source"] == "dataset":
            st.success("This answer is from the Smart City dataset.")

        render_answer_box(latest["answer"])

    if len(st.session_state.history) > 1:
        st.markdown("#### Recent Questions")
        for item in st.session_state.history[1:6]:
            with st.expander(item["question"]):
                st.caption(f"Processed question: {item['full_question']}")
                st.write(item["answer"])


def render_weather(city):
    st.subheader("Live Weather and AQI")
    st.markdown(f'<div class="city-strip">Live city search: {escape(city)}</div>', unsafe_allow_html=True)

    try:
        weather = get_weather(city)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Temperature", f"{weather['temperature_2m']} C")
        c2.metric("Humidity", f"{weather['relative_humidity_2m']}%")
        c3.metric("Wind Speed", f"{weather['wind_speed_10m']} km/h")
        c4.metric("Precipitation", f"{weather['precipitation']} mm")
        st.caption(f"Live weather from Open-Meteo. Updated: {weather.get('time', datetime.now().isoformat())}")

        tips = []
        if weather["temperature_2m"] >= 35:
            tips.append("Heat alert: drink water, avoid long outdoor work in the afternoon, and check on elderly people.")
        if weather["precipitation"] > 0:
            tips.append("Rain alert: expect slower traffic and avoid waterlogged underpasses.")
        if weather["wind_speed_10m"] >= 35:
            tips.append("Wind alert: be careful near loose boards, trees, and construction areas.")

        if tips:
            st.warning(" ".join(tips))
        else:
            st.success("Weather looks normal for regular city movement.")
    except Exception as e:
        st.error(f"Could not fetch live weather right now: {e}")

    st.markdown("#### Live Air Quality")
    try:
        aqi = get_live_aqi(city)
        live_value = aqi.get("us_aqi") or aqi.get("european_aqi")
        status, color, advice = aqi_status(live_value)
        st.markdown(
            f"""
            <div class="aqi-panel" style="background: linear-gradient(135deg, {color} 0%, #12355b 100%);">
                <span>Live AQI for {escape(aqi["city_name"])}</span><br>
                <b>{live_value}</b> {status}<br>
                {escape(advice)}
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class="live-grid">
                <div class="live-card"><span>PM2.5</span><b>{aqi.get("pm2_5", "N/A")}</b></div>
                <div class="live-card"><span>PM10</span><b>{aqi.get("pm10", "N/A")}</b></div>
                <div class="live-card"><span>Ozone</span><b>{aqi.get("ozone", "N/A")}</b></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(f"Live AQI from Open-Meteo Air Quality. Updated: {aqi.get('time', datetime.now().isoformat())}")
    except Exception as e:
        st.error(f"Could not fetch live AQI right now: {e}")

    city_aqi = get_city_aqi_summary(city)
    if city_aqi:
        st.info(
            f"Dataset AQI reference: {city_aqi['area']} AQI is {city_aqi['aqi']} "
            f"({city_aqi['status']}). Main pollutants: {city_aqi['pollutants']}."
        )


def render_traffic(city):
    st.subheader("Live Traffic Updates")
    st.markdown(f'<div class="city-strip">Google Maps traffic view for: {escape(city)}</div>', unsafe_allow_html=True)

    traffic_url = google_maps_traffic_url(city)
    search_url = google_maps_search_url(city)
    st.markdown(
        f"""
        <div class="map-actions">
            <a href="{traffic_url}" target="_blank">Open Live Traffic</a>
            <a href="{search_url}" target="_blank">Open Google Maps</a>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_google_map(city)
    st.caption("For live traffic colors and road delays, use the Open Live Traffic button. The embedded map is a Google Maps city view.")

    try:
        traffic = final_assistant.datasets["traffic"].copy()
        city_lower = city.lower().strip()
        city_columns = [col for col in traffic.columns if "city" in col.lower() or "area" in col.lower()]
        if city_columns:
            city_col = city_columns[0]
            local_rows = traffic[traffic[city_col].astype(str).str.lower().str.contains(city_lower, na=False)]
        else:
            local_rows = traffic[traffic.astype(str).apply(lambda row: row.str.lower().str.contains(city_lower, na=False).any(), axis=1)]

        if not local_rows.empty:
            st.markdown("#### Dataset Traffic Snapshot")
            st.dataframe(local_rows.head(8), width="stretch", hide_index=True)
        else:
            st.info("No matching local traffic row found for this city. Google Maps can still show live road traffic.")
    except Exception as e:
        st.warning(f"Local traffic dataset snapshot is unavailable right now: {e}")


def render_emergency(city):
    st.subheader("Emergency Mode")
    st.markdown(
        '<div class="emergency"><b>Use this mode during urgent situations.</b><br>'
        f'City context: {city}. Contact official emergency services immediately if life or property is in danger.</div>',
        unsafe_allow_html=True,
    )
    st.dataframe(pd.DataFrame(EMERGENCY_CONTACTS), width="stretch", hide_index=True)

    emergency_question = st.text_input(
        "Emergency guidance question",
        placeholder="Example: What should I do during a fire emergency?",
    )
    if st.button("Get Emergency Guidance"):
        if emergency_question.strip():
            prompt = enrich_question_with_city(
                emergency_question
                + " Give short safety steps and tell the user to contact official emergency services first.",
                city,
            )
            try:
                answer, source = ask_assistant(prompt)
                render_answer_box(answer)
            except Exception as e:
                st.error(f"Gemini could not answer right now: {e}")


def render_maps(city):
    st.subheader("Interactive Maps")
    map_mode = st.radio(
        "Map mode",
        ["Real-life service map", "Google Maps city view", "Selected city smart zones", "Two city live location"],
        horizontal=True,
    )

    if map_mode == "Real-life service map":
        st.markdown(f'<div class="city-strip">Real-life city operations map: {escape(city)}</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="map-legend">
                <div class="legend-item"><span class="legend-dot" style="background:#12355b;"></span>Command</div>
                <div class="legend-item"><span class="legend-dot" style="background:#e84855;"></span>Emergency</div>
                <div class="legend-item"><span class="legend-dot" style="background:#2aa876;"></span>Hospital</div>
                <div class="legend-item"><span class="legend-dot" style="background:#ffb142;"></span>Traffic</div>
                <div class="legend-item"><span class="legend-dot" style="background:#7e57c2;"></span>AQI</div>
                <div class="legend-item"><span class="legend-dot" style="background:#0ea5e9;"></span>Civic</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        deck = make_real_life_service_map(city)
        if deck is None:
            st.warning("Could not find this city location. Check the city spelling and try again.")
            return
        st.pydeck_chart(deck, width="stretch")
        st.markdown(
            f"""
            <div class="map-actions">
                <a href="{google_maps_search_url(city)}" target="_blank">Open Google Maps</a>
                <a href="{google_maps_traffic_url(city)}" target="_blank">Open Live Traffic</a>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("This operational map combines generated service zones with live city lookup and dataset health indicators.")
        return

    if map_mode == "Google Maps city view":
        st.markdown(f'<div class="city-strip">Google Maps integration: {escape(city)}</div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="map-actions">
                <a href="{google_maps_search_url(city)}" target="_blank">Open Google Maps</a>
                <a href="{google_maps_traffic_url(city)}" target="_blank">Open Traffic Layer</a>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_google_map(city)
        return

    if map_mode == "Selected city smart zones":
        location = resolve_city_location(city)
        if location is None:
            st.warning("Could not find this city location. Check the city spelling and try again.")
            return

        if city in CITY_COORDINATES:
            st.pydeck_chart(make_city_map(city), width="stretch")
        else:
            st.pydeck_chart(
                make_two_city_map(
                    location,
                    {
                        "name": f"{location['name']} Smart Zone",
                        "display_name": "Generated nearby smart-service marker",
                        "lat": location["lat"] + 0.03,
                        "lon": location["lon"] + 0.03,
                    },
                ),
                width="stretch",
            )
        st.caption("Color markers show practical city service zones: hospital, traffic, AQI, ICT and city center.")
        return

    st.markdown("#### Live Two City Location")
    col1, col2 = st.columns(2)
    with col1:
        start_city = st.text_input("First city", value=city if city != "your city" else "Pune")
    with col2:
        end_city = st.text_input("Second city", value="Mumbai")

    if st.button("Show City Locations"):
        if not start_city.strip() or not end_city.strip():
            st.warning("Please enter both city names.")
            return

        with st.spinner("Finding live city locations..."):
            try:
                first = geocode_city(start_city)
                second = geocode_city(end_city)

                if first is None or second is None:
                    st.error("Could not find one of the cities. Please check the spelling.")
                    return

                st.pydeck_chart(make_two_city_map(first, second), width="stretch")
                km = distance_km(first, second)

                c1, c2, c3 = st.columns(3)
                c1.metric("First City", first["name"])
                c2.metric("Second City", second["name"])
                c3.metric("Approx. Distance", f"{km:.1f} km")

                st.markdown(
                    f"""
                    <div class="answer-box">
                        <b>Live location result:</b><br>
                        {first["name"]}: {first["display_name"]}<br>
                        {second["name"]}: {second["display_name"]}<br><br>
                        The straight-line distance between these two city locations is approximately
                        <b>{km:.1f} km</b>. Actual road or train distance may be different.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.caption("Location data is fetched live using OpenStreetMap Nominatim.")
            except Exception as e:
                st.error(f"Could not fetch live location data right now: {e}")


def render_dashboard():
    st.subheader("Smart City Dashboard")
    total_hospitals, total_beds, avg_aqi, avg_traffic, avg_ict = dashboard_data()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Hospitals", f"{total_hospitals}")
    c2.metric("Beds", f"{total_beds}")
    c3.metric("Average AQI", f"{avg_aqi:.1f}")
    c4.metric("Traffic Congestion", f"{avg_traffic:.1f}")
    c5.metric("4G Coverage", f"{avg_ict:.1f}%")

    chart_df = pd.DataFrame(
        {
            "Metric": ["Average AQI", "Traffic Congestion", "4G Coverage"],
            "Value": [
                0 if math.isnan(avg_aqi) else avg_aqi,
                0 if math.isnan(avg_traffic) else avg_traffic,
                0 if math.isnan(avg_ict) else avg_ict,
            ],
        }
    )
    st.bar_chart(chart_df, x="Metric", y="Value", width="stretch")
    st.markdown(
        """
        <div class="color-panel">
            <b>Dashboard Insight:</b> Use these indicators to compare smart-city health,
            mobility pressure, and digital coverage at a glance.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Air Quality Health Guide")
    st.dataframe(pd.DataFrame(AQI_HEALTH_GUIDE), width="stretch", hide_index=True)

    city = st.session_state.get("selected_city", "Mumbai")
    city_aqi = get_city_aqi_summary(city)
    if city_aqi:
        st.info(
            f"{city_aqi['area']} AQI is {city_aqi['aqi']} ({city_aqi['status']}). "
            f"Main pollutants: {city_aqi['pollutants']}."
        )


def render_voice_mobile(city):
    st.subheader("Voice Assistant and Mobile Application")

    st.markdown("#### Voice Assistant")
    st.write("This app is voice-ready. Type or paste a spoken transcript below.")
    voice_text = st.text_input(
        "Voice transcript / typed command",
        placeholder="Example: show hospitals",
    )
    if st.button("Ask From Voice Text"):
        if voice_text.strip():
            try:
                answer, source = ask_assistant(enrich_question_with_city(voice_text, city))
                render_answer_box(answer)
            except Exception as e:
                st.error(f"Could not answer right now: {e}")

    st.markdown("#### Mobile Application")
    st.write("This layout is mobile-friendly. Open it from a phone on the same network using your computer IP address.")
    st.code("python -m streamlit run streamlit_app.py --server.address 0.0.0.0", language="powershell")


def render_world_info():
    st.subheader("World Information")
    st.write(
        "Ask about any country, city, technology, history, travel, education, health awareness, "
        "environment, or current topic. This section uses Gemini and is not limited to the Smart City dataset."
    )

    world_question = st.text_input(
        "Ask anything from the world",
        placeholder="Example: Tell me about Tokyo, climate change, AI, or tourist places in Paris",
    )

    if st.button("Get World Answer"):
        if not world_question.strip():
            st.warning("Please enter a question.")
            return

        with st.spinner("Asking Gemini..."):
            try:
                answer, source = ask_assistant(world_question)
                st.info("This answer is given from Gemini/world knowledge.")
                render_answer_box(answer)
            except Exception as e:
                st.error(f"Gemini could not answer right now: {e}")
                st.warning(
                    "If this is a 429 RESOURCE_EXHAUSTED error, your Gemini quota is exhausted. "
                    "Try again later or use another API key/model."
                )


def render_civic_report(city):
    st.subheader("Citizen Report Tracker")
    st.write(
        "Create and track real-life city reports for road damage, garbage, street light failure, "
        "water leakage, traffic blockage, pollution, or unsafe public places."
    )

    left, right = st.columns([1, 1])
    with left:
        category = st.selectbox(
            "Issue category",
            [
                "Road damage",
                "Garbage collection",
                "Street light not working",
                "Water leakage",
                "Traffic blockage",
                "Air/noise pollution",
                "Public safety",
                "Other",
            ],
        )
        location = st.text_input("Exact location or landmark", placeholder="Example: Near Pune Station gate 2")
        priority = st.radio("Priority", ["Normal", "High", "Urgent"], horizontal=True)
    with right:
        description = st.text_area(
            "Issue details",
            placeholder="Write what happened, when it started, and how it affects people.",
            height=155,
        )

    if st.button("Create Report"):
        record = create_report_record(city, category, location, description, priority)
        st.session_state.civic_reports.insert(0, record)
        st.success(f"Report {record['id']} created and added to tracker.")
        render_answer_box(report_text_from_record(record))

    st.markdown("#### Live Report Tracker")
    if not st.session_state.civic_reports:
        st.info("No reports created yet. Create a report above to see the tracker timeline.")
        return

    report_options = [f"{item['id']} | {item['category']} | {item['location']}" for item in st.session_state.civic_reports]
    selected_label = st.selectbox("Select report to track", report_options)
    selected_index = report_options.index(selected_label)
    selected_report = st.session_state.civic_reports[selected_index]

    status_col, button_col = st.columns([2, 1])
    with status_col:
        next_status = st.selectbox(
            "Update status",
            REPORT_STATUS_STEPS,
            index=REPORT_STATUS_STEPS.index(selected_report["status"]) if selected_report["status"] in REPORT_STATUS_STEPS else 0,
        )
    with button_col:
        st.write("")
        st.write("")
        if st.button("Save Status", width="stretch"):
            st.session_state.civic_reports[selected_index]["status"] = next_status
            selected_report = st.session_state.civic_reports[selected_index]
            st.success(f"{selected_report['id']} moved to {next_status}.")

    render_report_tracker(selected_report)
    with st.expander("Report details"):
        render_answer_box(report_text_from_record(selected_report))

    st.markdown("#### Report History")
    history_df = pd.DataFrame(st.session_state.civic_reports)
    st.dataframe(
        history_df[["id", "city", "category", "location", "priority", "status", "created"]],
        width="stretch",
        hide_index=True,
    )


def main():
    inject_css()

    if "history" not in st.session_state:
        st.session_state.history = []
    if "civic_reports" not in st.session_state:
        st.session_state.civic_reports = []

    with st.sidebar:
        st.markdown("## City Control")
        city_options = list(CITY_COORDINATES.keys()) + ["Other"]
        city_choice = st.selectbox("Select city", city_options)
        custom_city = ""
        if city_choice == "Other":
            custom_city = st.text_input("Enter any city", placeholder="Example: Nashik")
        city = selected_city_from_inputs(city_choice, custom_city)
        st.session_state.selected_city = city

        st.markdown("## Features")
        st.write("Command Center")
        st.write("Smart City Health Score")
        st.write("Compare Cities")
        st.write("Dataset Chatbot")
        st.write("Live Weather and AQI")
        st.write("Live Traffic")
        st.write("Emergency Help")
        st.write("Google Maps and Distance")
        st.write("City Dashboard")
        st.write("Citizen Report Tracker")
        st.write("World Information")
        st.write("Voice-ready UI")

    st.markdown(
        """
        <div class="hero">
            <div class="hero-title">AI Smart City Assistant</div>
            <div class="hero-subtitle">
                Ask about city data, live weather, AQI, traffic, emergency help, Google Maps, civic issues,
                dashboard insights, and Gemini-powered world questions in one practical app.
            </div>
            <span class="feature-pill">Dataset Answers</span>
            <span class="feature-pill">Gemini</span>
            <span class="feature-pill">Weather</span>
            <span class="feature-pill">Live AQI</span>
            <span class="feature-pill">Traffic</span>
            <span class="feature-pill">Health Score</span>
            <span class="feature-pill">Compare Cities</span>
            <span class="feature-pill">Maps</span>
            <span class="feature-pill">Dashboard</span>
            <span class="feature-pill">Emergency</span>
            <span class="feature-pill">Report Tracker</span>
            <div class="hero-stats">
                <div class="hero-stat"><b>4</b>Core datasets</div>
                <div class="hero-stat"><b>Live</b>Weather + AQI</div>
                <div class="hero-stat"><b>Score</b>City health</div>
                <div class="hero-stat"><b>Compare</b>Two cities</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    card1, card2, card3, card4 = st.columns(4)
    with card1:
        st.markdown(
            '<div class="feature-card"><h4>Command Center</h4><p>One live view brings AQI, traffic, weather, hospitals and city score together.</p></div>',
            unsafe_allow_html=True,
        )
    with card2:
        st.markdown(
            '<div class="feature-card"><h4>Health Score</h4><p>A presentation-ready score combines environment, mobility, connectivity and services.</p></div>',
            unsafe_allow_html=True,
        )
    with card3:
        st.markdown(
            '<div class="feature-card"><h4>Compare Cities</h4><p>Pick two cities and see the stronger smart-city option with charts and decision notes.</p></div>',
            unsafe_allow_html=True,
        )
    with card4:
        st.markdown(
            '<div class="feature-card"><h4>Live City Tools</h4><p>Weather, AQI, Google Maps traffic and Gemini support real movement decisions.</p></div>',
            unsafe_allow_html=True,
        )
    st.write("")

    tab_command, tab_compare, tab_chat, tab_weather, tab_traffic, tab_emergency, tab_maps, tab_dashboard, tab_report, tab_world, tab_voice = st.tabs(
        [
            "Command Center",
            "Compare Cities",
            "Chat",
            "Weather + AQI",
            "Traffic",
            "Emergency",
            "Maps",
            "Dashboard",
            "Report Tracker",
            "World Info",
            "Voice & Mobile",
        ]
    )

    with tab_command:
        render_command_center(city)
    with tab_compare:
        render_city_compare(city)
    with tab_chat:
        render_chat(city)
    with tab_weather:
        render_weather(city)
    with tab_traffic:
        render_traffic(city)
    with tab_emergency:
        render_emergency(city)
    with tab_maps:
        render_maps(city)
    with tab_dashboard:
        render_dashboard()
    with tab_report:
        render_civic_report(city)
    with tab_world:
        render_world_info()
    with tab_voice:
        render_voice_mobile(city)

    st.markdown(
        '<div class="footer">AI Smart City Assistant | Command Center + Health Score + City Compare + Live AQI + Traffic</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

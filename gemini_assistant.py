import os
import re
import time

import certifi
import os
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.environ.setdefault("GRPC_DEFAULT_SSL_ROOTS_FILE_PATH", certifi.where())
os.environ.setdefault("REQUESTS_CA_BUNDLE", certifi.where())
import pandas as pd
from google import genai
from google.genai import types


# ==========================================================
# ENVIRONMENT AND GEMINI SETUP
# ==========================================================

def load_env_file(path="api.env"):
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip().strip("\"'")


def get_gemini_models(model=None):
    primary_model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    fallback_models = os.getenv(
        "GEMINI_FALLBACK_MODELS",
        "gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash"
    )
    models = [primary_model]

    for fallback_model in fallback_models.split(","):
        fallback_model = fallback_model.strip()
        if fallback_model and fallback_model not in models:
            models.append(fallback_model)

    return models


def generate_with_retry(prompt, model=None, retries=3, use_live_search=True):
    config = None
    live_search_enabled = os.getenv("GEMINI_LIVE_SEARCH", "true").lower() == "true"

    if use_live_search and live_search_enabled:
        try:
            config = types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )
        except AttributeError:
            config = None

    last_error = None

    for selected_model in get_gemini_models(model):
        wait_seconds = 2

        for attempt in range(1, retries + 1):
            try:
                return client.models.generate_content(
                    model=selected_model,
                    contents=prompt,
                    config=config
                )
            except Exception as e:
                last_error = e
                message = str(e)
                search_tool_error = (
                    config is not None
                    and (
                        "google_search" in message
                        or "GoogleSearch" in message
                        or "tools" in message.lower()
                    )
                )
                quota_error = (
                    "429" in message
                    or "RESOURCE_EXHAUSTED" in message
                    or "quota" in message.lower()
                    or "rate limit" in message.lower()
                )
                is_temporary = (
                    "503" in message
                    or "UNAVAILABLE" in message
                    or "high demand" in message.lower()
                )

                if search_tool_error:
                    print("\nLive search is not available. Retrying without live search...")
                    config = None
                    continue

                if quota_error:
                    print(f"\nQuota/rate limit reached for {selected_model}. Trying next model if available...")
                    break

                if not is_temporary or attempt == retries:
                    raise

                print(
                    f"\nGemini is busy right now on {selected_model}. Retrying in {wait_seconds} seconds "
                    f"({attempt}/{retries})..."
                )
                time.sleep(wait_seconds)
                wait_seconds *= 2

    raise last_error


load_env_file()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing. Add it to api.env.")

client = genai.Client(api_key=api_key)


# ==========================================================
# LOAD DATASETS
# ==========================================================

hospital = pd.read_csv("data/clean_hospital.csv")
aqi = pd.read_csv("data/clean_aqi.csv")
traffic = pd.read_csv("data/clean_traffic.csv")
ict = pd.read_csv("data/clean_ict.csv")


# ==========================================================
# CLEAN DATASETS
# ==========================================================

hospital["State / UT"] = hospital["State / UT"].astype(str).str.lower().str.strip()
aqi["area"] = aqi["area"].astype(str).str.lower().str.strip()
traffic["Area Name"] = traffic["Area Name"].astype(str).str.lower().str.strip()
ict["City"] = ict["City"].astype(str).str.lower().str.strip()


# ==========================================================
# QUESTION MATCHING HELPERS
# ==========================================================

def has_any_word(question, words):
    return any(word in question for word in words)


def phrase_in_question(question, phrase):
    phrase = str(phrase).lower().strip()
    if not phrase or phrase == "nan":
        return False

    pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"
    return re.search(pattern, question) is not None


def is_travel_route_question(question):
    travel_words = [
        "from",
        "to",
        "route",
        "routes",
        "direction",
        "directions",
        "travel",
        "go",
        "going",
        "distance",
        "train",
        "bus",
        "car",
        "taxi",
        "flight",
    ]
    return has_any_word(question, travel_words) and (
        " from " in f" {question} "
        or " to " in f" {question} "
        or has_any_word(question, ["route", "directions", "travel", "distance"])
    )


def find_dataset_context(question):
    contexts = []

    # Route/travel questions should be answered by Gemini, not by city datasets.
    if is_travel_route_question(question):
        return ""

    wants_hospital = has_any_word(
        question,
        ["hospital", "hospitals", "bed", "beds", "healthcare", "health care"]
    )
    wants_aqi = has_any_word(
        question,
        ["aqi", "air quality", "pollution", "pollutant", "pollutants"]
    )
    wants_traffic = has_any_word(
        question,
        ["traffic", "congestion", "speed", "vehicle", "vehicles", "road"]
    )
    wants_ict = has_any_word(
        question,
        ["ict", "internet", "broadband", "4g", "3g", "network", "digital"]
    )

    if wants_hospital:
        for _, row in hospital.iterrows():
            if phrase_in_question(question, row["State / UT"]):
                contexts.append(f"""
Dataset : Hospital
State : {row['State / UT'].title()}
Number of Hospitals : {row['Number of Hospitals']}
Number of Beds : {row['Number of Beds']}
""")
                break

    if wants_aqi:
        for _, row in aqi.iterrows():
            if phrase_in_question(question, row["area"]):
                contexts.append(f"""
Dataset : AQI
State : {row['state']}
Area : {row['area'].title()}
AQI Value : {row['aqi_value']}
Air Quality Status : {row['air_quality_status']}
""")
                break

    if wants_traffic:
        for _, row in traffic.iterrows():
            if phrase_in_question(question, row["Area Name"]):
                contexts.append(f"""
Dataset : Traffic
Area : {row['Area Name'].title()}
Traffic Volume : {row['Traffic Volume']}
Average Speed : {row['Average Speed']}
Congestion Level : {row['Congestion Level']}
""")
                break

    if wants_ict:
        matching_rows = ict[ict["City"].apply(lambda city: phrase_in_question(question, city))]
        if not matching_rows.empty:
            if "Year" in matching_rows.columns:
                row = matching_rows.sort_values("Year").iloc[-1]
            else:
                row = matching_rows.iloc[-1]

            contexts.append(f"""
Dataset : ICT
City : {row['City'].title()}
Year : {row['Year']}
Household Internet Access : {row['Household Internet Access (%)']}%
4G Coverage : {row['Wireless Broadband Coverage 4G (%)']}%
""")

    return "\n".join(contexts).strip()


def format_dataset_answer(context):
    lines = [line.strip() for line in context.splitlines() if line.strip()]
    data = {}

    for line in lines:
        if " : " in line:
            key, value = line.split(" : ", 1)
            data[key.strip()] = value.strip()

    dataset = data.get("Dataset", "")

    if dataset == "Hospital":
        state = data.get("State", "")
        hospitals = data.get("Number of Hospitals", "")
        beds = data.get("Number of Beds", "")
        return f"""Dataset : Hospital

State : {state}

Number of Hospitals : {hospitals}

Number of Beds : {beds}

According to the Smart City dataset, {state} has {hospitals} hospitals with {beds} beds available."""

    if dataset == "AQI":
        area = data.get("Area", "")
        aqi_value = data.get("AQI Value", "")
        status = data.get("Air Quality Status", "")
        return f"""{context}

According to the Smart City dataset, {area} has an AQI value of {aqi_value}, categorized as {status}."""

    if dataset == "Traffic":
        area = data.get("Area", "")
        volume = data.get("Traffic Volume", "")
        speed = data.get("Average Speed", "")
        congestion = data.get("Congestion Level", "")
        return f"""{context}

According to the Smart City dataset, {area} has traffic volume {volume}, average speed {speed}, and congestion level {congestion}."""

    if dataset == "ICT":
        city = data.get("City", "")
        internet = data.get("Household Internet Access", "")
        coverage = data.get("4G Coverage", "")
        return f"""{context}

According to the Smart City dataset, {city} has {internet} household internet access and {coverage} 4G coverage."""

    return context


def build_prompt(question, dataset_context):
    if dataset_context:
        return f"""
You are an AI Smart City Information Assistant.

The user's question correctly matches the local dataset context below.
Answer using ONLY this dataset context. Do not use outside knowledge.
Give a direct and simple answer.

Dataset context:
{dataset_context}

Question:
{question}
"""

    return f"""
You are an AI Smart City Information Assistant.

Answer the user's question directly using Gemini general knowledge and live
web/search information when useful.

Important rules:
- Do not mention local datasets.
- Do not say that information is missing from a dataset.
- Do not apologize because a dataset does not contain the answer.
- For travel, route, comparison, explanation, and general questions, answer
  normally with clear short points.
- If live/current data is used, mention that it is based on live search.

Question:
{question}
"""


# ==========================================================
# START CHATBOT
# ==========================================================

print("=" * 60)
print(" AI SMART CITY INFORMATION ASSISTANT ")
print("=" * 60)
print("Type 'exit' to stop.\n")

while True:
    question = input("Ask Question: ").strip()

    if question.lower() == "exit":
        print("Thank You!")
        break

    q = question.lower()
    dataset_context = find_dataset_context(q)

    if dataset_context != "":
        print("\nAnswer:\n")
        print(format_dataset_answer(dataset_context))
        print("\n" + "=" * 60)
        continue

    prompt = build_prompt(question, dataset_context)

    try:
        response = generate_with_retry(
            prompt,
            use_live_search=(dataset_context == "")
        )

        print("\nAnswer:\n")
        if dataset_context == "":
            print("This question is not in the dataset. The answer is given from Gemini.\n")
        print(response.text)

    except Exception as e:
        print("\nError:")
        print(e)

    print("\n" + "=" * 60) 

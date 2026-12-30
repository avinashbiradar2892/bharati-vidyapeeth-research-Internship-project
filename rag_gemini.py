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

try:
    import chromadb
except ModuleNotFoundError:
    chromadb = None


# ==========================================
# CONFIGURATION
# ==========================================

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


def phrase_in_question(question, phrase):
    phrase = str(phrase).lower().strip()
    if not phrase or phrase == "nan":
        return False

    pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"
    return re.search(pattern, question) is not None


def has_any_word(question, words):
    return any(word in question for word in words)


def get_gemini_models():
    primary_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    fallback_models = os.getenv(
        "GEMINI_FALLBACK_MODELS",
        "gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash"
    )
    models = [primary_model]

    for model in fallback_models.split(","):
        model = model.strip()
        if model and model not in models:
            models.append(model)

    return models


def generate_with_retry(prompt, retries=3, use_live_search=True):
    wait_seconds = 2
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

    for model in get_gemini_models():
        wait_seconds = 2

        for attempt in range(1, retries + 1):
            try:
                return client.models.generate_content(
                    model=model,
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
                    print(f"\nQuota/rate limit reached for {model}. Trying next model if available...")
                    break

                if not is_temporary or attempt == retries:
                    raise

                print(
                    f"\nGemini is busy right now on {model}. Retrying in {wait_seconds} seconds "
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


# ==========================================
# LOAD CSV DATASET FALLBACK
# ==========================================

hospital = pd.read_csv("data/clean_hospital.csv")
aqi = pd.read_csv("data/clean_aqi.csv")
traffic = pd.read_csv("data/clean_traffic.csv")
ict = pd.read_csv("data/clean_ict.csv")

hospital["State / UT"] = hospital["State / UT"].astype(str).str.lower().str.strip()
aqi["area"] = aqi["area"].astype(str).str.lower().str.strip()
traffic["Area Name"] = traffic["Area Name"].astype(str).str.lower().str.strip()
ict["City"] = ict["City"].astype(str).str.lower().str.strip()


def find_csv_context(question):
    contexts = []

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


def is_dataset_question(question):
    dataset_words = [
        "hospital",
        "hospitals",
        "bed",
        "beds",
        "healthcare",
        "health care",
        "aqi",
        "air quality",
        "pollution",
        "pollutant",
        "pollutants",
        "traffic",
        "congestion",
        "speed",
        "vehicle",
        "vehicles",
        "ict",
        "internet",
        "broadband",
        "4g",
        "3g",
        "network",
        "digital",
    ]
    travel_words = ["route", "directions", "travel", "go from", "going", "distance"]

    if has_any_word(question, travel_words):
        return False

    return has_any_word(question, dataset_words)


def build_dataset_prompt(question, context):
    return f"""
You are an AI Smart City Information Assistant.

Answer ONLY from the given context.
Format the answer in this style:
1. First print the dataset details exactly with labels from the context.
2. Then write one simple sentence starting with "According to the Smart City dataset,"

Example style:
Dataset : Hospital

State : Maharashtra

Number of Hospitals : 5

Number of Beds : 812

According to the Smart City dataset, Maharashtra has 5 hospitals with 812 beds available.

If the answer is not present in the context, say:
"I could not find the answer in the Smart City dataset."

======================
Context
======================

{context}

======================
Question
======================

{question}

======================
Answer
======================
"""


def build_gemini_prompt(question):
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


# ==========================================
# CONNECT TO CHROMADB
# ==========================================

collection = None

if chromadb is not None:
    db = chromadb.PersistentClient(path="vector_db")
    collection = db.get_collection("smart_city")


print("=" * 60)
print("      AI SMART CITY ASSISTANT (RAG + GEMINI)")
print("=" * 60)

while True:
    question = input("\nAsk Question: ").strip()

    if question.lower() == "exit":
        print("Thank You!")
        break

    q = question.lower()
    context = find_csv_context(q)
    csv_context = context
    dataset_question = is_dataset_question(q)

    if csv_context != "":
        print("\n" + "=" * 60)
        print("FINAL ANSWER")
        print("=" * 60)
        print(format_dataset_answer(csv_context))
        print("\n" + "=" * 60)
        continue

    # ==========================================
    # SEARCH CHROMADB IF CSV DOES NOT MATCH
    # ==========================================

    if context == "" and dataset_question and collection is not None:
        results = collection.query(
            query_texts=[question],
            n_results=5
        )

        documents = results["documents"][0]

        if len(documents) > 0:
            print("\nRetrieved Documents:\n")

            for i, doc in enumerate(documents, start=1):
                print("-" * 50)
                print(doc)
                context += f"\nDocument {i}:\n{doc}\n"

    # ==========================================
    # CREATE PROMPT
    # ==========================================

    if context != "":
        prompt = build_dataset_prompt(question, context)
    else:
        prompt = build_gemini_prompt(question)

    # ==========================================
    # GEMINI
    # ==========================================

    try:
        response = generate_with_retry(prompt, use_live_search=(context == ""))

        print("\n" + "=" * 60)
        print("FINAL ANSWER")
        print("=" * 60)
        if context == "":
            print("This question is not in the dataset. The answer is given from Gemini.\n")
        print(response.text)

    except Exception as e:
        if context != "":
            print("\nGemini Error:")
            print(e)
            print("\nShowing Retrieved Context Instead:\n")
            print(context)
        else:
            print("\nGemini Error:")
            print(e)
            print("\nThis question is not in the dataset, so the answer must be generated by Gemini.")
            print("Gemini could not answer right now because the API quota/rate limit is exhausted.")
            print("Please wait for the quota to reset, change to another available model/API key, or upgrade billing.")

    print("\n" + "=" * 60)

import os
import re
import time

import certifi
import os
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.environ.setdefault("GRPC_DEFAULT_SSL_ROOTS_FILE_PATH", certifi.where())
os.environ.setdefault("REQUESTS_CA_BUNDLE", certifi.where())
import httpx
import pandas as pd
from google import genai
from google.genai import types

try:
    import chromadb
except ModuleNotFoundError:
    chromadb = None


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


gemini_ssl_verification_enabled = False


def create_gemini_client(verify_ssl=True):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None

    verify_value = certifi.where() if verify_ssl else False
    http_options = types.HttpOptions(
        httpx_client=httpx.Client(verify=verify_value, timeout=60),
        httpx_async_client=httpx.AsyncClient(verify=verify_value, timeout=60),
    )
    return genai.Client(api_key=api_key, http_options=http_options)


def is_ssl_certificate_error(message):
    message = message.lower()
    return (
        "certificate_verify_failed" in message
        or "certificate verify failed" in message
        or "unable to get local issuer certificate" in message
    )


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
    global client
    global gemini_ssl_verification_enabled

    if client is None:
        raise ValueError("GEMINI_API_KEY is missing. Add it to api.env for Gemini answers.")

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
                ssl_error = is_ssl_certificate_error(message)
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

                if ssl_error and gemini_ssl_verification_enabled:
                    gemini_ssl_verification_enabled = False
                    client = create_gemini_client(verify_ssl=False)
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


# ==========================================================
# DATASET LOADING
# ==========================================================

def load_datasets():
    datasets = {
        "hospital": pd.read_csv("data/clean_hospital.csv"),
        "aqi": pd.read_csv("data/clean_aqi.csv"),
        "traffic": pd.read_csv("data/clean_traffic.csv"),
        "ict": pd.read_csv("data/clean_ict.csv"),
    }

    datasets["hospital"]["State / UT"] = (
        datasets["hospital"]["State / UT"].astype(str).str.lower().str.strip()
    )
    datasets["aqi"]["area"] = datasets["aqi"]["area"].astype(str).str.lower().str.strip()
    datasets["traffic"]["Area Name"] = (
        datasets["traffic"]["Area Name"].astype(str).str.lower().str.strip()
    )
    datasets["ict"]["City"] = datasets["ict"]["City"].astype(str).str.lower().str.strip()

    return datasets


def connect_chromadb():
    if chromadb is None:
        return None

    try:
        db = chromadb.PersistentClient(path="vector_db")
        return db.get_collection("smart_city")
    except Exception:
        return None


# ==========================================================
# MATCHING HELPERS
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


def is_dataset_question(question):
    if is_travel_route_question(question):
        return False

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
        "road",
        "ict",
        "internet",
        "broadband",
        "4g",
        "3g",
        "network",
        "digital",
    ]

    return has_any_word(question, dataset_words)


# ==========================================================
# CSV DATASET SEARCH
# ==========================================================

def find_csv_context(question, datasets):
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

    if is_travel_route_question(question):
        return ""

    if wants_hospital:
        for _, row in datasets["hospital"].iterrows():
            if phrase_in_question(question, row["State / UT"]):
                contexts.append(f"""
Dataset : Hospital
State : {row['State / UT'].title()}
Number of Hospitals : {row['Number of Hospitals']}
Number of Beds : {row['Number of Beds']}
""")
                break

    if wants_aqi:
        for _, row in datasets["aqi"].iterrows():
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
        for _, row in datasets["traffic"].iterrows():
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
        matching_rows = datasets["ict"][
            datasets["ict"]["City"].apply(lambda city: phrase_in_question(question, city))
        ]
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


# ==========================================================
# CHROMADB RAG SEARCH
# ==========================================================

def find_rag_context(question, collection, n_results=5):
    if collection is None:
        return ""

    try:
        results = collection.query(
            query_texts=[question],
            n_results=n_results
        )
    except Exception:
        return ""

    documents = results.get("documents", [[]])[0]
    if not documents:
        return ""

    context = ""
    for i, doc in enumerate(documents, start=1):
        context += f"\nDocument {i}:\n{doc}\n"

    return context.strip()


# ==========================================================
# PROMPTS
# ==========================================================

def build_rag_prompt(question, context):
    return f"""
You are an AI Smart City Information Assistant.

Answer ONLY from the given context.
If the answer is not present in the context, say:
"I could not find the answer in the Smart City dataset."

Context:
{context}

Question:
{question}

Answer:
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


# ==========================================================
# CHATBOT
# ==========================================================

def print_header():
    print("=" * 60)
    print("      FINAL SMART CITY ASSISTANT")
    print("=" * 60)
    print("Type 'exit' to stop.\n")


def answer_question(question, datasets, collection):
    q = question.lower().strip()

    csv_context = find_csv_context(q, datasets)
    if csv_context:
        return format_dataset_answer(csv_context), "dataset"

    rag_context = ""
    if is_dataset_question(q):
        rag_context = find_rag_context(question, collection)

    if rag_context:
        prompt = build_rag_prompt(question, rag_context)
        response = generate_with_retry(prompt, use_live_search=False)
        return response.text, "rag"

    prompt = build_gemini_prompt(question)
    response = generate_with_retry(prompt, use_live_search=True)
    return response.text, "gemini"


def main():
    print_header()

    while True:
        question = input("Ask Question: ").strip()

        if question.lower() == "exit":
            print("Thank You!")
            break

        try:
            answer, source = answer_question(question, datasets, collection)

            print("\n" + "=" * 60)
            print("FINAL ANSWER")
            print("=" * 60)

            if source == "gemini":
                print("This question is not in the dataset. The answer is given from Gemini.\n")

            print(answer)

        except Exception as e:
            print("\nError:")
            print(e)

            print("\nIf this is a 429 RESOURCE_EXHAUSTED error, Gemini quota is exhausted.")
            print("Dataset questions still work without Gemini. General questions need quota.")

        print("\n" + "=" * 60)


load_env_file()
gemini_ssl_verification_enabled = os.getenv("GEMINI_VERIFY_SSL", "false").lower() == "true"
client = create_gemini_client(verify_ssl=gemini_ssl_verification_enabled)
datasets = load_datasets()
collection = connect_chromadb()

if __name__ == "__main__":
    main()

import pandas as pd

# =========================
# LOAD DATASETS
# =========================
hospital = pd.read_csv("data/clean_hospital.csv")
aqi = pd.read_csv("data/clean_aqi.csv")
traffic = pd.read_csv("data/clean_traffic.csv")
ict = pd.read_csv("data/clean_ict.csv")

# =========================
# CLEAN TEXT FOR MATCHING
# =========================
hospital["State / UT"] = hospital["State / UT"].astype(str).str.strip().str.lower()
aqi["area"] = aqi["area"].astype(str).str.strip().str.lower()
traffic["Area Name"] = traffic["Area Name"].astype(str).str.strip().str.lower()
ict["City"] = ict["City"].astype(str).str.strip().str.lower()

# =========================
# ANSWER FUNCTION
# =========================
def get_answer(question):
    q = question.lower().strip()

    # =========================
    # HOSPITAL
    # =========================
    for _, row in hospital.iterrows():
        state = row["State / UT"]
        if state in q:
            return (
                f"{row['State / UT'].title()} has "
                f"{row['Number of Hospitals']} hospitals and "
                f"{row['Number of Beds']} beds."
            )

    # =========================
    # AQI
    # =========================
    for _, row in aqi.iterrows():
        area = row["area"]
        if area in q:
            return (
                f"AQI in {row['area'].title()} is "
                f"{row['aqi_value']} and the air quality status is "
                f"{row['air_quality_status']}."
            )

    # =========================
    # TRAFFIC
    # =========================
    for _, row in traffic.iterrows():
        area = row["Area Name"]
        if area in q:
            return (
                f"Traffic congestion in {row['Area Name'].title()} is "
                f"{row['Congestion Level']}%."
            )

    # =========================
    # ICT
    # =========================
    for _, row in ict.itererows():
        city = row["City"]
        if city in q:
            return (
                f"{row['City'].title()} has "
                f"{row['Household Internet Access (%)']}% household internet access "
                f"and {row['Wireless Broadband Coverage 4G (%)']}% 4G coverage."
            )

    return "Sorry, I could not find the answer in the Smart City datasets."

# =========================
# CHATBOT LOOP
# =========================
print("🤖 AI Smart City Information Assistant")
print("Type 'exit' to stop")

while True:
    question = input("\nYou: ")

    if question.lower() == "exit":
        print("Bot: Goodbye!")
        break

    answer = get_answer(question)
    print("\nBot:", answer)
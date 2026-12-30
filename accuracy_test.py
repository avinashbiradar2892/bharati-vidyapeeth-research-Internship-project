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
# PROJECT ANSWER FUNCTION
# =========================
def get_answer(question):
    q = question.lower().strip()

    # HOSPITAL
    for _, row in hospital.iterrows():
        state = row["State / UT"]
        if state in q:
            return f"{row['State / UT']} has {row['Number of Hospitals']} hospitals and {row['Number of Beds']} beds."

    # AQI
    for _, row in aqi.iterrows():
        area = row["area"]
        if area in q:
            return f"AQI in {row['area']} is {row['aqi_value']} ({row['air_quality_status']})"

    # TRAFFIC
    for _, row in traffic.iterrows():
        area = row["Area Name"]
        if area in q:
            return f"Traffic congestion in {row['Area Name']} is {row['Congestion Level']}%"

    # ICT
    for _, row in ict.iterrows():
        city = row["City"]
        if city in q:
            return f"{row['City']} has {row['Household Internet Access (%)']}% internet access."

    return "No answer found"

# =========================
# TEST QUESTIONS
# expected_keyword = word that must appear in answer
# =========================
test_data = [
    {
        "question": "How many hospitals are in Maharashtra?",
        "expected_keyword": "maharashtra"
    },
    {
        "question": "What is the AQI in Amravati?",
        "expected_keyword": "amravati"
    },
    {
        "question": "What is the traffic congestion in Indiranagar?",
        "expected_keyword": "indiranagar"
    },
    {
        "question": "What is the ICT status of Mumbai?",
        "expected_keyword": "mumbai"
    },
    {
        "question": "Tell me hospital information for Gujarat",
        "expected_keyword": "gujarat"
    },
    {
        "question": "Show AQI for Delhi",
        "expected_keyword": "delhi"
    },
    {
        "question": "Traffic details of Koramangala",
        "expected_keyword": "koramangala"
    },
    {
        "question": "Internet access in Pune",
        "expected_keyword": "pune"
    }
]

# =========================
# ACCURACY CALCULATION
# =========================
correct = 0
total = len(test_data)

print("===== TEST RESULTS =====\n")

for item in test_data:
    question = item["question"]
    expected = item["expected_keyword"]

    answer = get_answer(question)
    print("Question:", question)
    print("Answer  :", answer)

    if expected in answer.lower():
        print("Result  : Correct")
        correct += 1
    else:
        print("Result  : Wrong")

    print("-" * 60)

accuracy = (correct / total) * 100

print("\n===== FINAL ACCURACY =====")
print(f"Correct Answers : {correct}")
print(f"Total Questions : {total}")
print(f"Accuracy        : {accuracy:.2f}%")
import pandas as pd
import chromadb


# ==========================
# LOAD DATASETS
# ==========================

hospital = pd.read_csv("data/clean_hospital.csv")
aqi = pd.read_csv("data/clean_aqi.csv")
traffic = pd.read_csv("data/clean_traffic.csv")
ict = pd.read_csv("data/clean_ict.csv")

documents = []
ids = []

# ==========================
# HOSPITAL
# ==========================

for i, row in hospital.iterrows():

    documents.append(
        f"Hospital Dataset : {row.to_dict()}"
    )

    ids.append(f"hospital_{i}")

# ==========================
# AQI
# ==========================

for i, row in aqi.iterrows():

    documents.append(
        f"AQI Dataset : {row.to_dict()}"
    )

    ids.append(f"aqi_{i}")

# ==========================
# TRAFFIC
# ==========================

for i, row in traffic.iterrows():

    documents.append(
        f"Traffic Dataset : {row.to_dict()}"
    )

    ids.append(f"traffic_{i}")

# ==========================
# ICT
# ==========================

for i, row in ict.iterrows():

    documents.append(
        f"ICT Dataset : {row.to_dict()}"
    )

    ids.append(f"ict_{i}")

print("\n===== DATASET SUMMARY =====")

print("Hospital Records :", len(hospital))
print("AQI Records      :", len(aqi))
print("Traffic Records  :", len(traffic))
print("ICT Records      :", len(ict))

print("\nTotal Documents :", len(documents))

# ==========================
# CHROMADB
# ==========================

client = chromadb.PersistentClient(
    path="vector_db"
)

try:
    client.delete_collection("smart_city")
except:
    pass

collection = client.get_or_create_collection(
    name="smart_city"
)

collection.add(
    documents=documents,
    ids=ids
)

print("\nDocuments Stored Successfully")

# ==========================
# QUERY
# ==========================

while True:

    query = input("\nAsk Question (exit to stop): ")

    if query.lower() == "exit":
        break

    results = collection.query(
        query_texts=[query],
        n_results=5
    )

    print("\n===== RETRIEVED RESULTS =====")

    for doc in results["documents"][0]:

        print("-" * 50)
        print(doc)

        
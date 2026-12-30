import pandas as pd
import chromadb

# Load datasets
hospital = pd.read_csv("data/clean_hospital.csv")
aqi = pd.read_csv("data/clean_aqi.csv")
traffic = pd.read_csv("data/clean_traffic.csv")
ict = pd.read_csv("data/clean_ict.csv")

documents = []
ids = []

# Hospital
for i, row in hospital.iterrows():
    documents.append(
        f"Hospital Dataset State {row['State / UT']} Hospitals {row['Number of Hospitals']} Beds {row['Number of Beds']}"
    )
    ids.append(f"hospital_{i}")

# AQI
for i, row in aqi.iterrows():
    documents.append(
        f"AQI Dataset Area {row['area']} State {row['state']} AQI {row['aqi_value']} Status {row['air_quality_status']}"
    )
    ids.append(f"aqi_{i}")

# Traffic
for i, row in traffic.iterrows():
    documents.append(
        f"Traffic Dataset Area {row['Area Name']} Congestion {row['Congestion Level']} AverageSpeed {row['Average Speed']}"
    )
    ids.append(f"traffic_{i}")

# ICT
for i, row in ict.iterrows():
    documents.append(
        f"ICT Dataset City {row['City']} InternetAccess {row['Household Internet Access (%)']} Coverage4G {row['Wireless Broadband Coverage 4G (%)']}"
    )
    ids.append(f"ict_{i}")

print("Total Documents:", len(documents))

client = chromadb.PersistentClient(path="vector_db")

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

print("Documents Stored Successfully")

# Verify
data = collection.get()

print("Stored Documents:", len(data["documents"]))
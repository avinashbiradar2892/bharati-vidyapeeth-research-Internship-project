import pandas as pd
import os

# ==========================
# 1. AYUSH HOSPITAL DATASET
# ==========================

hospital = pd.read_csv("data/AYUSHHospitals.csv")

hospital = hospital.iloc[2:]
hospital = hospital.drop_duplicates()
hospital = hospital.dropna(how="all")
hospital = hospital.fillna(0)

hospital.columns = hospital.columns.str.strip()

hospital = hospital.reset_index(drop=True)

hospital.to_csv(
    "data/clean_hospital.csv",
    index=False
)

print("Hospital Dataset Cleaned")
print(hospital.shape)

# ==========================
# 2. AQI DATASET
# ==========================

aqi = pd.read_csv("data/aqi.csv")

aqi = aqi.drop_duplicates()
aqi = aqi.dropna(how="all")
aqi = aqi.fillna(0)

aqi.columns = aqi.columns.str.strip()

aqi = aqi.reset_index(drop=True)

aqi.to_csv(
    "data/clean_aqi.csv",
    index=False
)

print("AQI Dataset Cleaned")
print(aqi.shape)

# ==========================
# 3. TRAFFIC DATASET
# ==========================

traffic = pd.read_csv(
    "data/Banglore_traffic_Dataset.csv"
)

traffic = traffic.drop_duplicates()
traffic = traffic.dropna(how="all")
traffic = traffic.fillna(0)

traffic.columns = traffic.columns.str.strip()

traffic = traffic.reset_index(drop=True)

traffic.to_csv(
    "data/clean_traffic.csv",
    index=False
)

print("Traffic Dataset Cleaned")
print(traffic.shape)

# ==========================
# 4. ICT DATASET
# ==========================

print("\nFiles in Data Folder:")
print(os.listdir("data"))

ict_file = None

for file in os.listdir("data"):
    if "ICT" in file or "ict" in file:
        ict_file = file
        break

if ict_file:

    print("\nICT File Found:", ict_file)

    ict = pd.read_csv(
        f"data/{ict_file}"
    )

    ict = ict.drop_duplicates()
    ict = ict.dropna(how="all")
    ict = ict.fillna(0)

    ict.columns = ict.columns.str.strip()

    ict = ict.reset_index(drop=True)

    ict.to_csv(
        "data/clean_ict.csv",
        index=False
    )

    print("ICT Dataset Cleaned")
    print(ict.shape)

else:

    print("\nICT Dataset Not Found")

# ==========================
# SUMMARY
# ==========================

print("\nAll Available Datasets Cleaned Successfully")
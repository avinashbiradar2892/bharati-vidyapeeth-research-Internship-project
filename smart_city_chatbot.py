import pandas as pd

# ==========================
# LOAD DATASETS
# ==========================

hospital = pd.read_csv("data/clean_hospital.csv")
aqi = pd.read_csv("data/clean_aqi.csv")
traffic = pd.read_csv("data/clean_traffic.csv")
ict = pd.read_csv("data/clean_ict.csv")

print("Smart City Assistant Started")
print("Type exit to stop")

while True:

    question = input("\nAsk Question: ").lower()

    if question == "exit":
        break

    # ==========================
    # HOSPITAL
    # ==========================

    if "maharashtra" in question and "hospital" in question:

        result = hospital[
            hospital["State / UT"]
            .astype(str)
            .str.contains("Maharashtra", case=False)
        ]

        if not result.empty:

            row = result.iloc[0]

            print(
                f"\nMaharashtra has "
                f"{row['Number of Hospitals']} hospitals "
                f"and {row['Number of Beds']} beds."
            )

    # ==========================
    # AQI
    # ==========================

    elif "aqi" in question or "air quality" in question:

        city = input("Enter City Name: ")

        result = aqi[
            aqi["area"]
            .astype(str)
            .str.contains(city, case=False)
        ]

        if not result.empty:

            row = result.iloc[0]

            print(
                f"\nAQI in {row['area']} is "
                f"{row['aqi_value']} "
                f"({row['air_quality_status']})"
            )

        else:

            print("City not found")

    # ==========================
    # TRAFFIC
    # ==========================

    elif "traffic" in question or "congestion" in question:

        area = input("Enter Area Name: ")

        result = traffic[
            traffic["Area Name"]
            .astype(str)
            .str.contains(area, case=False)
        ]

        if not result.empty:

            row = result.iloc[0]

            print(
                f"\nTraffic congestion in "
                f"{row['Area Name']} is "
                f"{row['Congestion Level']}%"
            )

        else:

            print("Area not found")

    # ==========================
    # ICT
    # ==========================

    elif "ict" in question or "internet" in question:

        city = input("Enter City Name: ")

        result = ict[
            ict["City"]
            .astype(str)
            .str.contains(city, case=False)
        ]

        if not result.empty:

            row = result.iloc[0]

            print(
                f"\n{row['City']} has "
                f"{row['Household Internet Access (%)']}% "
                f"internet access and "
                f"{row['Wireless Broadband Coverage 4G (%)']}% "
                f"4G coverage."
            )

        else:

            print("City not found")

    else:

        print(
            "Please ask about Hospital, AQI, Traffic, or ICT."
        )
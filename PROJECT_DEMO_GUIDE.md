# AI Smart City Assistant Demo Guide

## One-minute explanation

This project is an AI Smart City Assistant built with Streamlit. It combines local smart-city datasets, live city APIs, map visualization, and Gemini fallback. The main idea is simple: if a question matches our smart-city datasets, the app answers from local data first. If the question is general or outside the dataset, it can use Gemini.

The app works like a city command center. It shows live weather, live AQI, traffic links, Google Maps, a smart city health score, city comparison, emergency help, and a citizen report tracker.

## Best demo flow

1. Open the app and select a city from the sidebar.
2. Show the Command Center tab.
3. Explain the Smart City Health Score.
4. Compare two cities in the Compare Cities tab.
5. Ask a dataset question in Chat, such as `show AQI in Mumbai`.
6. Show Weather + AQI for live data.
7. Open Maps and select Real-life service map.
8. Create a citizen report and move it through the tracker timeline.

## Strong demo questions

- `show AQI in Mumbai`
- `show traffic in Bengaluru`
- `show hospitals in Maharashtra`
- `internet coverage in Pune`
- `weather in Delhi`
- `compare Mumbai and Pune`
- `best places to visit in Mumbai`

## Key features to explain

- Dataset-first answering saves Gemini quota and gives reliable smart-city answers.
- Gemini fallback handles general questions that are not in the dataset.
- Live AQI and weather make the app feel real-time.
- Real-life service map visualizes city operations like traffic, AQI, hospitals, emergency, civic issues, and transit.
- Citizen Report Tracker shows how a civic issue moves from Submitted to Resolved.
- Smart City Health Score combines environment, mobility, connectivity, and service capacity into one simple score.

## Backup explanation

If Gemini quota or network fails, the project still works because dataset answers, dashboard, weather, AQI, maps, traffic links, emergency mode, city score, comparison, and report tracker do not depend on Gemini.

## Final test status

- Python compile check passed.
- Streamlit app responded successfully at `http://localhost:8501`.
- Dataset question routing returned dataset source.
- Live weather endpoint responded.
- Live AQI endpoint responded.
- Citizen report creation worked.
- Real-life map deck created successfully.

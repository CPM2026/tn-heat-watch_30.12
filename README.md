# 🌡️ TN-HEAT WATCH | தமிழ்நாடு வெப்ப அலை கண்காணிப்பு

**Open-Source Heat-Related Illness (HRI) Early Warning & Surveillance Platform for Tamil Nadu's 38 Districts**

TN-HEAT WATCH combines hyper-local meteorological risk (Steadman Heat Index + Coastal Humidity + Warm Night penalties), Tamil & English media scraping, and community sentinel reporting into an interactive GIS early warning dashboard aligned with the **Tamil Nadu Heat Action Plan (TN HAP)**.

---

## 🏗️ Two-Stage Hybrid Architecture

```mermaid
flowchart TD
    subgraph Stage1["Stage 1: Open-Source MVP (Public Domain)"]
        W["Open-Meteo / IMD Weather API\n(Max Temp, RH%, Warm Nights)"] --> HI["Steadman Heat Index\n& Coastal Risk Engine"]
        M["Tamil & English News RSS\n(Hindu, OneIndia, News18)"] --> NLP["Keyword & District\nSignal Scorer"]
        S["Volunteer / Factory Nurse\nSentinel Form"] --> FUSION["Multi-Engine Risk Fusion\n(Green / Yellow / Orange / Red)"]
        HI --> FUSION
        NLP --> FUSION
    end

    subgraph Stage2["Stage 2: Government Integration (LGD-Indexed)"]
        IHIP["TN DPH / IHIP\nOutpatient Heat Logs"] -.-> FUSION
        EMS["108 Ambulance (EMRI)\nSyncope & Dehydration Calls"] -.-> FUSION
    end

    FUSION --> GIS["Streamlit + Folium 38-District\nPolygon GIS Dashboard"]
    GIS --> ACT["TN HAP Action Triggers\n(ORS Kiosks, PHC Cooling Beds, Work Advisories)"]
```

---

## 📁 Repository Structure

| File | Purpose |
| :--- | :--- |
| `app.py` | Main Streamlit dashboard, Folium GIS map, sentinel reporting UI, and CSV export |
| `districts_data.py` | Master metadata for all 38 Tamil Nadu districts (LGD codes, Tamil names, coastal flags) |
| `engines.py` | Batch weather fetcher, Steadman Heat Index calculator, and Tamil RSS news scraper |
| `geojson_loader.py` | Fetches 38-district polygon boundaries and binds live risk scores for choropleth shading |
| `database/tn_heat_watch_schema.sql` | PostgreSQL + PostGIS schema aligned with Government of India LGD codes |
| `.github/workflows/ci.yml` | GitHub Actions CI pipeline for automated syntax and build verification |

---

## 🚀 1-Click Deployment on Streamlit Community Cloud

1. Fork or push this repository to your GitHub account.
2. Go to [share.streamlit.io](https://streamlit.io) and sign in with GitHub.
3. Click **New app**, select this repository and branch (`main`).
4. Set **Main file path** to `app.py` and click **Deploy**.

---

## 💻 Local Development

```bash
git clone https://github.com<your-username>/tn-heat-watch.git
cd tn-heat-watch
pip install -r requirements.txt
streamlit run app.py
```

---

## ⚠️ Disclaimer
For public health planning, academic research, and situational awareness only. Clinical diagnosis and emergency medical decisions must be made by qualified healthcare professionals.

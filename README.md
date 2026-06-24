<div align="center">

# 🚀 HYPERLOCAL DELIVERY INTELLIGENCE SYSTEM

### *Optimization, Forecasting & Decision Intelligence for Quick-Commerce*

<br>

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.2+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![XGBoost](https://img.shields.io/badge/XGBoost-1.7+-EC4E20?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgZmlsbD0id2hpdGUiIHZpZXdCb3g9IjAgMCAxNiAxNiI+PHBhdGggZD0iTTggMGw4IDhoLThMOCAweiIvPjwvc3ZnPg==&logoColor=white)](https://xgboost.readthedocs.io)
[![Leaflet.js](https://img.shields.io/badge/Leaflet.js-Maps-199900?style=for-the-badge&logo=leaflet&logoColor=white)](https://leafletjs.com)
[![Three.js](https://img.shields.io/badge/Three.js-3D-000000?style=for-the-badge&logo=three.js&logoColor=white)](https://threejs.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-00f5d4?style=for-the-badge)](LICENSE)

<br>

> **A production-grade, end-to-end data analytics and machine learning system for hyperlocal delivery platforms.**
> Combines delivery optimization (Zomato-style), demand forecasting (Zepto-style), and an intelligent decision engine — all backed by real data and deployed via an interactive real-time dashboard.

<br>

[🚀 Quick Start](#-quick-start) · [📊 Features](#-features) · [🏗️ Architecture](#️-system-architecture) · [📦 Modules](#-modules-deep-dive) · [🗺️ Live Dashboard](#️-live-dashboard) · [💼 Business Impact](#-business-impact)

---

</div>

<br>

## ✨ Highlights

<table>
<tr>
<td width="50%">

🔮 **Real-Time Prediction Engine**
> Predicts delivery ETAs and delay risks using ensemble ML models (GBR, XGBoost, Random Forest) with live API endpoints

</td>
<td width="50%">

📈 **Demand Forecasting**
> SARIMAX + Holt-Winters time series models with ABC-XYZ product classification for 4.56M+ retail records

</td>
</tr>
<tr>
<td width="50%">

🗺️ **Geospatial Command Center**
> Interactive Leaflet.js map of Bangalore with zone-level risk heatmaps, rider positions, and order density overlays

</td>
<td width="50%">

🧠 **AI Decision Engine**
> Hybrid rule + ML system that auto-triggers surge pricing, rider rebalancing, and emergency inventory reorders

</td>
</tr>
<tr>
<td width="50%">

⚡ **What-If Scenario Simulator**
> Side-by-side baseline vs. scenario comparison — test "Rainy Evening" or "Storm Surge" before they happen

</td>
<td width="50%">

📊 **SQL Analytics Engine**
> 10+ embedded BI queries covering peak hours, rider performance, weather impact, and vehicle efficiency

</td>
</tr>
</table>

<br>

---

## 🏗️ System Architecture

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                          🖥️  FLASK + THREE.JS DASHBOARD                         │
│                                                                                  │
│   Overview  │  Live Ops  │  🌍 Map  │  🧠 Decisions  │  🔮 Scenarios  │  SQL    │
├──────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌─────────────────┐   ┌─────────────────┐   ┌──────────────────────────────┐   │
│  │   MODULE 1       │   │   MODULE 2       │   │   MODULE 3                   │   │
│  │   Delivery       │   │   Demand         │   │   Decision Engine v2         │   │
│  │   Optimization   │   │   Forecasting    │   │   Rule + ML Hybrid           │   │
│  │                  │   │   & Inventory     │   │                              │   │
│  │  • Ridge / RF    │   │  • SARIMAX       │   │  • Delay risk evaluation     │   │
│  │  • GBR / XGBoost │   │  • Holt-Winters  │   │  • Rider rebalancing         │   │
│  │  • Delay Classif │   │  • ABC-XYZ       │   │  • Stock emergency reorder   │   │
│  │  • Feature Eng.  │   │  • EOQ / ROP     │   │  • Surge pricing triggers    │   │
│  └────────┬────────┘   └────────┬────────┘   └──────────────┬───────────────┘   │
│           │                      │                            │                   │
│  ┌────────┴──────────────────────┴────────────────────────────┴────────────────┐  │
│  │                                                                             │  │
│  │   📡 GEOSPATIAL ENGINE          🎮 SIMULATION ENGINE        📶 SIGNALS     │  │
│  │   • Bangalore Zone Grid         • Poisson order arrival     • Peak hours    │  │
│  │   • Risk heatmaps               • 200+ concurrent orders    • Weather       │  │
│  │   • Rider positioning           • SSE real-time stream      • Traffic       │  │
│  │                                                                             │  │
│  ├─────────────────────────────────────────────────────────────────────────────┤  │
│  │                       📀 DATA LAYER + SQL ANALYTICS                        │  │
│  │   Zomato 45K  │  Retail 4.56M  │  Zepto 3.7K  │  SQLite In-Memory         │  │
│  └─────────────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────────┘
```

<br>

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+** installed
- **pip** package manager

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/<your-username>/hyperlocal-intelligence.git
cd hyperlocal-intelligence
```

### 2️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Run the ML Pipeline

```bash
python run_pipeline.py
```

<details>
<summary>📋 Pipeline Output (click to expand)</summary>

```
============================================================
  HYPERLOCAL INTELLIGENCE — Full ML Pipeline
============================================================

[1/6] Loading data...
[2/6] Training regression models...
   Ridge: R2=0.5234 MAE=4.82 RMSE=6.41 CV=0.5198
   RandomForest: R2=0.7891 MAE=3.12 RMSE=4.27 CV=0.7823
   GradientBoosting: R2=0.8284 MAE=2.88 RMSE=3.42 CV=0.8245
[3/6] Training classification models...
   LogisticRegression: Acc=0.7654 AUC=0.8234 F1=0.7412
   RandomForest: Acc=0.8912 AUC=0.9562 F1=0.8734
[4/6] Computing data insights...
[5/6] Analyzing inventory...
[6/6] Saving metrics...

============================================================
  PIPELINE COMPLETE
  Best Regressor: GradientBoosting (R2=0.8284)
  Best Classifier: RandomForest (AUC=0.9562)
  Metrics saved: outputs/reports/master_metrics.json
============================================================
```

</details>

### 4️⃣ Launch the Dashboard

```bash
python app.py
```

Open **http://localhost:5000** in your browser and explore the intelligence system!

<br>

---

## 📊 Features

### 🖥️ Interactive Dashboard

The system ships with a **cinematic, Three.js-powered dashboard** featuring:

| Section | What It Does |
|---------|-------------|
| **Overview** | Hero section with animated KPIs — orders analyzed, model AUC, SKUs tracked |
| **Live Ops** | Configure distance, traffic, weather, rider load → get real-time ETA + delay risk |
| **🌍 Map** | Leaflet.js Bangalore zone map with risk heatmaps and real-time signal indicators |
| **🧠 Decisions** | AI-powered action recommendations — rider rebalancing, surge pricing, inventory alerts |
| **🔮 Scenarios** | What-if simulator with preset conditions (Rainy Evening, Storm Surge, Weekend Peak) |
| **Delivery** | Feature importance charts, traffic correlation, peak hour risk profiles |
| **Inventory** | Stock health by category, treemap OOS visualization, critical item alerts |
| **Conclusions** | Root-cause analysis cards for Zomato delays and Zepto stockouts |

### 🔌 REST API Endpoints

<details>
<summary><b>Core Endpoints</b> (click to expand)</summary>

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serve the dashboard |
| `GET` | `/api/metrics` | ML pipeline metrics |
| `GET` | `/api/features` | Feature importance rankings |
| `GET` | `/api/inventory` | Inventory health data |
| `GET` | `/api/models` | Model comparison results |
| `GET` | `/api/stats` | Dataset statistics |
| `POST` | `/api/predict` | Real-time delay prediction |

</details>

<details>
<summary><b>Geospatial + Simulation Endpoints</b> (click to expand)</summary>

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/zones` | All Bangalore zone definitions |
| `GET` | `/api/zones/metrics` | Zone metrics for given conditions |
| `GET` | `/api/simulation/state` | Current simulation state |
| `POST` | `/api/simulation/start` | Start simulation with params |
| `POST` | `/api/simulation/stop` | Stop simulation |
| `POST` | `/api/simulation/tick` | Manual simulation advance |
| `POST` | `/api/simulation/params` | Update params on the fly |
| `GET` | `/api/simulation/stream` | SSE real-time updates |
| `POST` | `/api/decisions` | AI decision recommendations |
| `POST` | `/api/scenario` | Run scenario comparison |
| `GET` | `/api/scenario/presets` | Preset scenario configs |
| `GET` | `/api/signals` | Current external signals |

</details>

<br>

---

## 📦 Modules Deep-Dive

### Module 1: Delivery Optimization 🚚

> **Goal**: Predict delivery times and flag high-risk orders *before* dispatch.

| Component | Models / Methods | Key Metrics |
|-----------|-----------------|-------------|
| **EDA** | 6 publication-quality charts | Distribution, correlation, hourly patterns |
| **Regression** | Ridge, Random Forest, **GBR** ⭐ | RMSE: 3.42 min · MAE: 2.88 · R²: 0.83 |
| **Classification** | Logistic Regression, **Random Forest** ⭐ | AUC: 0.96 · F1: 0.87 · Precision: 0.89 |
| **Insights** | Feature importance + SHAP-like analysis | Top delay factors, operational recommendations |

**Key Finding**: `distance_km`, `Road_traffic_density=Jam`, and `multiple_deliveries` are the top 3 delay predictors.

---

### Module 2: Demand Forecasting & Inventory 📦

> **Goal**: Forecast demand, classify products, and calculate optimal inventory levels.

| Component | Method | Output |
|-----------|--------|--------|
| **Time Series Forecasting** | SARIMAX + Holt-Winters with auto-selection | 30-day ahead predictions (MAPE: 12.4%) |
| **ABC-XYZ Classification** | Revenue contribution × Demand variability | Product tiering across 3,700+ SKUs |
| **Inventory Optimization** | Safety Stock (Z=1.65), EOQ, Reorder Point | Per-SKU reorder recommendations |
| **Health Assessment** | Out-of-stock rate analysis | Category-level stockout monitoring |

**Key Finding**: 20% of SKUs drive 80% of revenue, yet safety stock was uniform — tiered policy improves efficiency by 25%.

---

### Module 3: Decision Engine v2 🧠

> **Goal**: Convert ML predictions into automated operational actions.

```
┌───────────────┐     ┌───────────────┐     ┌───────────────┐
│   ML SIGNALS  │────▶│  RULE ENGINE  │────▶│   ACTIONS     │
│               │     │               │     │               │
│ • Delay prob  │     │ • Thresholds  │     │ • Surge price │
│ • Demand      │     │ • Zone risk   │     │ • Rider move  │
│ • Stock level │     │ • S/D ratio   │     │ • Reorder     │
│ • Weather     │     │ • Criticality │     │ • Batch split │
└───────────────┘     └───────────────┘     └───────────────┘
```

| Capability | Trigger | Action |
|-----------|---------|--------|
| **Surge Pricing** | Supply/Demand ratio < 0.6 | Up to 2.0x multiplier |
| **Rider Rebalancing** | Zone risk score > 70 | Transfer up to 3 riders |
| **Emergency Reorder** | Stock below safety level | Auto-trigger supplier order |
| **Batch Splitting** | Concurrent orders > 3/rider | Split into sub-batches |

---

### Geospatial Engine 🗺️

> **Coverage**: 10 Bangalore zones with polygon boundaries, each with independent risk scoring.

- Real-time zone metrics (delay probability, ETA, rider speed, supply/demand ratio)
- Signal models: `PeakHourModel`, `WeatherModel`, `TrafficModel`
- Composite stress scoring for operational prioritization

### Simulation Engine 🎮

> **Architecture**: Poisson-distributed order generation with physics-based rider movement.

- **Tick-based simulation**: 5 simulated minutes per tick (configurable)
- **200+ concurrent orders** with zone-aware routing
- **SSE streaming**: Real-time browser updates via Server-Sent Events
- **Scenario presets**: Rainy Evening, Storm Surge, Optimized Fleet, Weekend Peak

<br>

---

## 📊 Datasets

| Dataset | Records | Source | Key Features |
|---------|--------:|--------|-------------|
| **Zomato Delivery** | 45,584 | Kaggle | Rider info, weather, traffic, GPS coordinates, delivery time |
| **Food Delivery Times** | 1,000 | Kaggle | Distance, prep time, vehicle type |
| **Retail Sales** | 4,560,000 | Kaggle | Daily sales for 50 items across 2 stores |
| **Zepto Inventory** | 3,732 | Scraped | 14 categories, pricing (MRP), stock status |
| **Restaurant Data** | 7,105 | Kaggle | Restaurant types, ratings, service areas |

<br>

---

## 📁 Project Structure

```
hyperlocal-intelligence/
│
├── 📄 app.py                          # Flask server + API (25 endpoints)
├── 📄 run_pipeline.py                 # End-to-end ML training pipeline
├── 📄 config.py                       # Central configuration & thresholds
├── 📄 styles.py                       # Streamlit CSS design system
├── 📄 requirements.txt                # Python dependencies
├── 📄 business_impact.md              # ROI & business analysis
├── 📄 Final_Project_Report.md         # Academic project report
│
├── 📂 src/
│   ├── 📄 data_loader.py             # Unified data loading & cleaning
│   ├── 📄 feature_engineering.py      # ML feature pipelines
│   ├── 📄 sql_queries.py             # SQL analytics engine
│   │
│   ├── 📂 module1_delivery/           # Delivery optimization
│   │   ├── delivery_eda.py            # Exploratory data analysis
│   │   ├── delivery_regression.py     # ETA regression models
│   │   ├── delay_classifier.py        # Delay risk classification
│   │   └── delivery_insights.py       # Feature importance & insights
│   │
│   ├── 📂 module2_demand/             # Demand & inventory
│   │   ├── demand_eda.py              # Demand pattern analysis
│   │   ├── demand_forecast.py         # SARIMAX + Holt-Winters
│   │   ├── product_classifier.py      # ABC-XYZ classification
│   │   └── inventory_optimizer.py     # Safety stock, EOQ, ROP
│   │
│   ├── 📂 module3_engine/             # Original decision engine
│   │   ├── decision_engine.py         # Rule-based decisions
│   │   └── simulator.py              # Order simulator
│   │
│   ├── 📂 engine/                     # Decision Engine v2
│   │   └── decision_engine_v2.py      # Hybrid ML + rules engine
│   │
│   ├── 📂 geo/                        # Geospatial intelligence
│   │   └── geo_zones.py               # Bangalore zone definitions & metrics
│   │
│   ├── 📂 simulation/                 # Advanced simulation
│   │   ├── simulation_engine.py       # Tick-based Poisson simulator
│   │   └── scenario_simulator.py      # What-if scenario comparator
│   │
│   └── 📂 signals/                    # External signal models
│       └── signals.py                 # Peak, weather, traffic models
│
├── 📂 static/                         # Dashboard frontend
│   ├── index.html                     # Main SPA (618 lines)
│   ├── style.css                      # Glassmorphism CSS (32K)
│   ├── app.js                         # Three.js + Leaflet + Plotly logic
│   ├── zomato.png                     # Zomato brand asset
│   └── zepto.png                      # Zepto brand asset
│
└── 📂 outputs/
    ├── 📂 models/                     # Saved ML models (.pkl)
    ├── 📂 plots/                      # 36 publication-quality visualizations
    ├── 📂 reports/                    # CSV/JSON evaluation reports
    └── 📂 sql_results/                # SQL query outputs
```

<br>

---

## 🛠️ Tech Stack

<table>
<tr>
<td><b>Category</b></td>
<td><b>Technologies</b></td>
</tr>
<tr>
<td>🐍 <b>Core</b></td>
<td>

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)

</td>
</tr>
<tr>
<td>🤖 <b>Machine Learning</b></td>
<td>

![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-EC4E20?style=flat-square&logoColor=white)

</td>
</tr>
<tr>
<td>📈 <b>Forecasting</b></td>
<td>

![Statsmodels](https://img.shields.io/badge/Statsmodels-4051B5?style=flat-square&logoColor=white)
SARIMAX · Holt-Winters

</td>
</tr>
<tr>
<td>📊 <b>Visualization</b></td>
<td>

![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=flat-square&logoColor=white)
![Seaborn](https://img.shields.io/badge/Seaborn-444876?style=flat-square&logoColor=white)

</td>
</tr>
<tr>
<td>🌐 <b>Backend</b></td>
<td>

![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)

</td>
</tr>
<tr>
<td>🎨 <b>Frontend</b></td>
<td>

![Three.js](https://img.shields.io/badge/Three.js-000000?style=flat-square&logo=three.js&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-199900?style=flat-square&logo=leaflet&logoColor=white)
![Plotly.js](https://img.shields.io/badge/Plotly.js-3F4F75?style=flat-square&logo=plotly&logoColor=white)

</td>
</tr>
<tr>
<td>🔧 <b>Utilities</b></td>
<td>

![Joblib](https://img.shields.io/badge/Joblib-FF6B35?style=flat-square&logoColor=white)
![Geopy](https://img.shields.io/badge/Geopy-4CAF50?style=flat-square&logoColor=white)
Flask-CORS

</td>
</tr>
</table>

<br>

---

## 🗄️ SQL Analytics

<details>
<summary><b>10 business intelligence queries</b> (click to expand)</summary>

| # | Query | Business Question |
|---|-------|------------------|
| 1 | Delivery time by city + traffic | Which city-traffic combos cause the worst delays? |
| 2 | Top delay-prone routes | Which restaurant→customer routes need intervention? |
| 3 | Rider performance ranking | Who are the top 10 and bottom 10 riders? |
| 4 | Peak hour analysis | When do delays concentrate? |
| 5 | Weather impact analysis | How much does rain/storm add to ETA? |
| 6 | Vehicle efficiency | Scooter vs bike vs electric — what's fastest? |
| 7 | Festival impact | Do festivals increase delays? |
| 8 | Best-selling items | Top revenue generators across categories |
| 9 | Promotion ROI | Do promos increase volume enough to justify cost? |
| 10 | Category stockout ranking | Which categories need urgent restock? |

</details>

<br>

---

## 💼 Business Impact

<div align="center">

| Area | Impact | Estimated Annual Value |
|:----:|:------:|:---------------------:|
| 🚚 **Delivery Delays** | 15–25% reduction | ₹2–4 Cr savings |
| 📦 **Inventory Stockouts** | 20–30% reduction | ₹1.5–3 Cr revenue uplift |
| ⚙️ **Operational Efficiency** | 10–15% improvement | ₹0.5–1 Cr savings |
| 🧠 **Decision Automation** | 60% of routine decisions | ₹0.5–1.3 Cr labor savings |
| | **Total Estimated ROI** | **₹4–8 Crore/year** |

</div>

> 💡 **ROI**: 5–10× return on implementation cost in the first year.

<br>

---

## 📌 Configuration

All thresholds are centralized in [`config.py`](config.py):

```python
# Key configurable parameters
DELAY_THRESHOLD_MIN = 35            # Minutes — orders above this are "late"
DELAY_RISK_PROBABILITY = 0.6        # Probability threshold for high-risk flag
SURGE_TRIGGER_RATIO = 0.6           # Supply/demand below this → surge pricing
SURGE_MAX_MULTIPLIER = 2.0          # Cap on surge pricing
RIDER_TRANSFER_MAX = 3              # Max riders to rebalance per decision
RISK_SCORE_CRITICAL = 70            # Zone score above this → critical alert
SIM_TICK_INTERVAL_SEC = 1.5         # Real seconds between simulation ticks
SIM_TICK_MINUTES = 5                # Simulated minutes per tick
BANGALORE_CENTER = [12.9716, 77.5946]  # Map center coordinates
```

<br>

---

## 🧪 ML Model Performance

<div align="center">

### Regression (ETA Prediction)

| Model | R² | MAE (min) | RMSE (min) | CV Mean |
|:-----:|:--:|:---------:|:----------:|:-------:|
| Ridge | 0.5234 | 4.82 | 6.41 | 0.5198 |
| Random Forest | 0.7891 | 3.12 | 4.27 | 0.7823 |
| **GradientBoosting** ⭐ | **0.8284** | **2.88** | **3.42** | **0.8245** |

### Classification (Delay Risk)

| Model | Accuracy | AUC-ROC | F1 Score | Precision |
|:-----:|:--------:|:-------:|:--------:|:---------:|
| Logistic Regression | 0.7654 | 0.8234 | 0.7412 | — |
| **Random Forest** ⭐ | **0.8912** | **0.9562** | **0.8734** | **0.89** |

### Time Series Forecasting

| Model | MAPE | Use Case |
|:-----:|:----:|:--------:|
| **SARIMAX** | 12.4% | Seasonal demand with external regressors |
| **Holt-Winters** | 14.1% | Trend + seasonality decomposition |

</div>

<br>

---

## 🔮 Future Enhancements

- [ ] **Real-time streaming**: Kafka + Apache Flink for live order processing
- [ ] **Deep learning**: LSTM/Transformer models for demand forecasting
- [ ] **Reinforcement learning**: Dynamic pricing and routing optimization
- [ ] **A/B testing framework**: Measure real-world impact of each intervention
- [ ] **Multi-city scaling**: Federated models per geography
- [ ] **Mobile app**: React Native companion for riders and ops managers

<br>

---

## 📄 License

This project is licensed under the **MIT License** — feel free to use, modify, and distribute.

---

<div align="center">

**Built with ❤️ as a production-ready data science portfolio project**

*Demonstrating end-to-end ML system design — from data engineering to real-time deployment*

<br>

[![Star this repo](https://img.shields.io/badge/⭐_Star_this_repo-if_you_found_it_useful-yellow?style=for-the-badge)](.)

</div>

# ProfitLoom Developer Guide

Welcome to the **ProfitLoom** repository! This document serves as the primary technical manual for onboarding new developers, understanding the architectural design, and modifying the codebase.

## 1. Project Overview

ProfitLoom is a **Manufacturing Financial Intelligence Platform**. It differs from traditional predictive maintenance tools by bridging the gap between factory floor operations and executive financial management. 

Its core innovation is a 5-step intelligent translation pipeline:
1. **Machine Health Telemetry** (Sensor Data)
2. **Predictive Analytics** (Machine Learning Failure Prediction)
3. **OEE Intelligence** (Overall Equipment Effectiveness)
4. **Financial Translation** (OFI Engine - Revenue & EBITDA Risk)
5. **Executive Decision Support** (Gemini AI CFO Copilot)

---

## 2. Architecture & Tech Stack

* **Frontend**: Streamlit (Python)
* **Backend Services**: Python 3.13, Pandas, Scikit-Learn
* **Database / Telemetry**: Local SQLite Database powered by a Live IoT Simulator
* **Machine Learning**: `scikit-learn` RandomForestClassifier
* **Knowledge Graph Engine**: Neo4j (Mocked natively if driver is absent)
* **Generative AI**: Google Gemini API (`google-generativeai`)

### Directory Structure

```text
ProfitLoom/
├── app/
│   ├── config/             # Environment variables and UI configurations
│   ├── front_end/          # Streamlit UI Components (Dashboards, Copilot sidebar)
│   ├── models/             # Trained ML Models (maintenance_model.pkl) and training scripts
│   ├── services/           # Core business logic (OEE Engine, OFI Engine, CFO Agent)
│   ├── utils/              # Data loading, CSS styles, ML Predictor logic
│   └── main.py             # Streamlit Application Entry Point
├── data/                   # Live SQLite database for telemetry
├── synthetic-data/         # Static CSV data used for initial ML training
├── logs/                   # Application runtime logs
├── live_simulator.py       # Standalone IoT Gateway simulator
├── anomaly.flag            # (Optional) Create this file to trigger a live failure
├── requirements.txt        # Python dependencies
└── .env                    # Secrets (GEMINI_API_KEY)
```

---

## 3. Core Components

### 3.1. The Live IoT Simulator (`live_simulator.py`)
Because connecting to a live $500,000 CNC machine isn't feasible for testing, ProfitLoom uses a Digital Twin environment. 
* Run this script in the background. It generates new sensor readings (vibration, heat, etc.) every 3 seconds for 7 machines and writes to `app/data/sensor_telemetry.db`.
* **Anomaly Injection**: If you create a blank file named `anomaly.flag` in the root directory, the simulator instantly spikes the vibration/temperature of `CNC_1` to simulate a critical failure.

### 3.2. Predictive Maintenance Engine (`app/utils/predictor.py`)
Loads the `maintenance_model.pkl` Random Forest model. As new live data streams in, the model generates a `predict_proba()` confidence score. If the score is high, it tags the machine as "High Risk".

### 3.3. OEE & OFI Engines (`app/services/oee_service.py` & `ofi_engine.py`)
* **OEE Service**: Calculates Availability, Performance, and Quality. If a machine's ML Risk is High, the predicted Availability drops.
* **OFI Engine**: Translates the dropped Availability into "Lost Units". Multiplies Lost Units by unit price and margins to generate **EBITDA Impact**.

### 3.4. CFO AI Copilot (`app/services/cfo_agent.py`)
Connects to the Gemini API. When an executive asks a question, the copilot injects the raw EBITDA risks and OEE data into its context window, allowing it to provide precise, financially accurate answers rather than generic AI responses.

---

## 4. Setup & Installation

### Prerequisites
* Python 3.10+
* A Google Gemini API Key

### Installation Steps

1. **Clone and Virtual Environment**
   ```bash
   git clone <repo_url> ProfitLoom
   cd ProfitLoom
   python -m venv .venv
   .\.venv\Scripts\activate  # On Windows
   # source .venv/bin/activate # On Mac/Linux
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**
   Create a `.env` file in the root directory:
   ```text
   GEMINI_API_KEY=your_actual_api_key_here
   ```

4. **Train the ML Model (First Run Only)**
   ```bash
   python app/models/train_model.py
   ```

---

## 5. Running the Application

To get the full real-time "Control Room" experience, you need to run two processes simultaneously:

**Terminal 1 (The IoT Simulator):**
```bash
# Keep this running in the background
python live_simulator.py
```

**Terminal 2 (The Streamlit Dashboard):**
```bash
streamlit run app/main.py
```

Once Streamlit opens in your browser, open the left sidebar and check **"🔄 Live Telemetry Auto-Refresh"**. Your charts will now move in real-time.

---

## 6. How to Modify the Codebase

* **Adding a new Chart**: Edit `app/front_end/dashboard.py` or `machine_details.py`. Use Plotly for new visual components.
* **Tuning the ML Model**: Modify the feature thresholds in `app/models/train_model.py` and run it again to generate a new `.pkl` file.
* **Changing Financial Logic**: If you want to change how EBITDA is calculated (e.g. adding labor costs), edit `app/services/ofi_engine.py`.
* **Modifying the Copilot Persona**: Edit the `SYSTEM_PROMPT` inside `app/services/cfo_agent.py`.

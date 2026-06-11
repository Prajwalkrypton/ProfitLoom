# 🏭 ProfitLoom

**ProfitLoom** is a Manufacturing Financial Intelligence Platform designed as an advanced academic capstone project. 

It bridges the gap between factory floor operations and executive financial management by utilizing a 5-step intelligent translation pipeline:

1. **Machine Health Telemetry** (Sensor Data via Live Simulator)
2. **Predictive Analytics** (Machine Learning Failure Prediction)
3. **OEE Intelligence** (Overall Equipment Effectiveness)
4. **Financial Translation** (OFI Engine - Revenue & EBITDA Risk)
5. **Executive Decision Support** (Gemini AI CFO Copilot)

[![Python](https://img.shields.io/badge/Python-3.11+-green)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.43+-red)](https://streamlit.io/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.0+-blue)](https://scikit-learn.org/)

---

## 🚀 Key Features

* **Digital Twin Simulator:** Automatically generates live sensor telemetry (vibration, heat, pressure) into an SQLite database to simulate a live factory floor.
* **Predictive Maintenance:** Uses a trained `RandomForestClassifier` to detect equipment anomalies and predict remaining useful life.
* **OFI (Operational-to-Financial Intelligence) Engine:** Translates predicted downtime directly into EBITDA risk, Lost Units, and Margin impact.
* **CFO Dashboard:** An enterprise-grade view summarizing the Top 5 Financial Loss Drivers across all machines.
* **Gemini AI Copilot:** A persistent, context-aware Generative AI assistant that explains complex manufacturing data in plain English for executives.

---

## 🛠️ Quick Start

### 1. Setup Environment
```bash
git clone https://github.com/Prajwalkrypton/ProfitLoom.git
cd ProfitLoom
python -m venv .venv
.\.venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

### 2. Configure Credentials
Create a `.env` file in the root directory:
```text
GEMINI_API_KEY=your_gemini_api_key
```

### 3. Run the Control Room

To experience the live "Control Room", open two terminals:

**Terminal 1 (IoT Simulator):**
```bash
python live_simulator.py
```

**Terminal 2 (Dashboard):**
```bash
streamlit run app/main.py
```
*Enable the `[🔄 Live Telemetry Auto-Refresh]` toggle in the sidebar to see the charts move in real-time.*

### 4. Trigger an Anomaly (Demo Mode)
While the simulator is running, create an empty file named `anomaly.flag` in the root folder. The simulator will instantly spike the vibration and temperature of `CNC_1`, allowing you to watch the entire financial and causal pipeline react in real-time!

---

## 📚 Developer Guide

For detailed instructions on modifying the codebase, training the ML model, and understanding the architecture, please read the [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md).

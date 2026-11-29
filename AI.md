# 🧠 GridSync-EV · AI & Machine Learning Architecture (AI.md)

This document specifies the artificial intelligence, predictive machine learning models, optimization engines, and agentic LLM workflows powering **GridSync-EV (TX-ELE-03)**.

---

## 1. AI System Overview

GridSync-EV deploys a **hybrid 3-tier intelligence stack**:
1. **Tier 1 (Predictive ML):** Tabular regression model forecasting building baseline load (6:00 PM – 10:00 PM) before EV plug-ins occur.
2. **Tier 2 (Deterministic Optimization Engine):** Urgency-Indexed Earliest Deadline First (UI-EDF) solver with constrained water-filling current allocation.
3. **Tier 3 (Agentic LLM Dispatcher):** Automated facility incident triage agent (powered by Gemini / local Gemma 3) that converts electrical alerts into actionable mitigation directives and DISCOM reports.

```
       ┌────────────────────────┐
       │ Weather & History Data │
       └───────────┬────────────┘
                   │
                   ▼
       ┌────────────────────────┐         ┌────────────────────────┐
       │ Tier 1: Baseline Load  │         │ Active EV Sessions     │
       │ Predictor (TabPFN/GBR) │         │ (SoC, Deadline, kWh)   │
       └───────────┬────────────┘         └───────────┬────────────┘
                   │                                  │
                   ▼                                  ▼
       ┌───────────────────────────────────────────────────────────┐
       │ Tier 2: Real-Time Dynamic Load Optimizer (UI-EDF Solver)  │
       │ Allocates Currents [6A - 32A] per Phase under Headroom    │
       └───────────────────────────┬───────────────────────────────┘
                                   │
                                   ▼
                   ┌───────────────────────────────┐
                   │ Telemetry & Warning Triggers  │
                   └───────────────┬───────────────┘
                                   │
                                   ▼
       ┌───────────────────────────────────────────────────────────┐
       │ Tier 3: Agentic Grid Dispatcher & Facility Copilot (LLM)  │
       │ Diagnoses Overloads, Drafts Alerts & Utility Work Orders  │
       └───────────────────────────────────────────────────────────┘
```

---

## 2. Tier 1: Baseline Building Load Forecaster

### 2.1 Problem
Before allocating charging currents, the coordinator must anticipate the evening residential/campus baseline curve $P_{\text{base}}(t)$ so it doesn't overcommit transformer headroom.

### 2.2 Model Architecture & Features
* **Model Choices:** 
  * Primary: TabPFN-v2 (Prior Labs) / LightGBM Regressor.
  * Fallback: Scikit-Learn Random Forest.
* **Input Feature Vector ($X$):**
  * `hour_of_day` (float: 0.0 – 23.99)
  * `day_of_week` (int: 0 – 6)
  * `ambient_temp_celsius` (Bhubaneswar summer/monsoon temperature)
  * `occupancy_ratio` (estimated resident return percentage)
  * `lag_1h_power_kw`, `lag_24h_power_kw`
* **Target ($y$):**
  * `predicted_base_load_kw` (non-EV consumption for the next 4 hours).

### 2.3 Evaluation Metrics
* **Mean Absolute Error (MAE):** $< 8.5\text{ kW}$
* **Root Mean Squared Error (RMSE):** $< 12.0\text{ kW}$
* **Peak Prediction Accuracy:** $> 94\%$ accuracy on maximum peak hour load.

---

## 3. Tier 2: Dynamic Load Management (DLM) Optimizer

### 3.1 Objective Function
Minimize total peak demand while maximizing total satisfied energy before vehicle departure deadlines:

$$\min \sum_{t=1}^{T} \left( P_{\text{base}}(t) + \sum_{i=1}^{N} P_i(t) \right)^2 - \lambda \sum_{i=1}^{N} \text{EnergyDelivered}_i$$

Subject to strict physical constraints:
1. **Transformer Thermal Headroom:**
   $$P_{\text{base}}(t) + \sum_{i=1}^{N} P_i(t) \le P_{\text{safe}} \quad \forall t$$
2. **Current Limits (IEC 61851 / OCPP):**
   $$I_i(t) \in \{0\} \cup [6, 32]\text{ Amperes}$$
3. **Phase Imbalance Limit:**
   $$\max_{p, q \in \{R,Y,B\}} |I_p(t) - I_q(t)| \le 0.20 \times I_{\text{rated}}$$

### 3.2 Urgency Index Calculation
For each session $i$:
$$U_i(t) = \frac{(\text{SoC}_i^{\text{target}} - \text{SoC}_i(t)) \cdot C_i}{\eta_{\text{chg}} \cdot (T_i^{\text{dep}} - t) \cdot P_{\text{max}}}$$

* **$U_i \ge 1.0$ (Critical):** Immediate full power (32A).
* **$0.4 \le U_i < 1.0$ (Normal):** Water-filling proportional allocation (10A–24A).
* **$U_i < 0.4$ (Deferred):** Shifted to off-peak tariff window (10:00 PM – 6:00 AM).

---

## 4. Tier 3: Agentic Grid Dispatcher & Facility Copilot

### 4.1 Role & Trigger Conditions
The Agent acts as an autonomous power engineer for the apartment or IT park campus. It triggers when:
1. Transformer load exceeds **88%** of rated capacity.
2. Phase imbalance crosses **15%**.
3. A resident requests an emergency charge override.
4. Breaker trip or anomalous drop in voltage is detected.

### 4.2 System Prompt Specification
```markdown
You are GridSync-Agent, an autonomous electrical systems engineer monitoring the distribution substation at a Bhubaneswar apartment campus.

Your objectives:
1. Analyze real-time 3-phase telemetry, transformer thermal index, and active EV charging sessions.
2. Triage overload risks before protective relays trip.
3. Generate concise, actionable recommendations for building facility managers.
4. If an overload occurs or a transformer hotspot is detected, auto-draft an official DISCOM (TPCODL) maintenance notice with specific technical metrics.
```

### 4.3 Agent Function Tools
The Agent has access to the following tools:
* `get_substation_telemetry()`: Returns 3-phase currents, voltages, power factor, and headrooms.
* `throttle_charger_session(charger_id, target_current)`: Dispatches OCPP current limit adjustments.
* `override_emergency_priority(vehicle_id)`: Temporarily assigns critical tier to a requested EV.
* `draft_discom_work_order(incident_details)`: Generates formal dispatch tickets.

---

## 5. Technology & Dependency Matrix

```
AI/ML Layer:
├── tabpfn >= 2.0.0          # Tabular baseline load forecasting
├── scikit-learn >= 1.4.0    # Feature engineering & regression baselines
├── scipy >= 1.12.0          # Constrained optimization solvers
├── numpy >= 1.26.0          # Vectorized telemetry calculations
└── @google/genai OR ollama  # Agentic LLM dispatch copilot
```

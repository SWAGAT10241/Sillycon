# ⚡ GridSync-EV: EV Charging Load Coordination System
## Engineering Specification, Mathematical Modeling & System Architecture
**Project Code:** TX-ELE-03  
**Target Domain:** Smart Grid Infrastructure & Residential / IT Park Microgrids (Bhubaneswar Urban Clusters)  
**Disciplines:** Electrical Engineering, Data Science & Optimization, Full-Stack Software Engineering  

[![CI Pipeline](https://github.com/SWAGAT10241/Sillycon/actions/workflows/ci.yml/badge.svg)](https://github.com/SWAGAT10241/Sillycon/actions/workflows/ci.yml)
[![Security Scan](https://github.com/SWAGAT10241/Sillycon/actions/workflows/security.yml/badge.svg)](https://github.com/SWAGAT10241/Sillycon/actions/workflows/security.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Next.js 16](https://img.shields.io/badge/Next.js-16.4.3-black?logo=next.js)](https://nextjs.org)
[![React 19](https://img.shields.io/badge/React-19.3.0-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![Tailwind CSS v4](https://img.shields.io/badge/Tailwind-v4.0-38B2AC?logo=tailwind-css&logoColor=white)](https://tailwindcss.com)

---

## 📚 Repository Quick Links & Documentation

* 🧠 **[AI Architecture (AI.md)](AI.md)**: Tabular load forecaster, Dynamic Load Management (DLM) formulation, and Agentic Dispatcher.
* 🤖 **[Universal Multi-Agent Guide (AGENTS.md)](AGENTS.md)**: Supervisor, Telemetry, Optimizer, and Dispatcher roles with strict electrical guardrails.
* 💬 **[Claude Code Config (CLAUDE.md)](CLAUDE.md)**: Anthropic Claude Code specific setup, dev commands, and boundary tests.
* ⚡ **[OpenAI / Codex Rules (CODEX.md)](CODEX.md)**: GPT-4o / o3-mini execution rules.
* 🎯 **[Cursor Rules (.cursorrules)](.cursorrules)**: Cursor IDE configuration.
* 🤝 **[Contributing Guidelines (CONTRIBUTING.md)](CONTRIBUTING.md)**: Developer workflow and PR verification.
* 🛡️ **[Security Policy (SECURITY.md)](SECURITY.md)**: Vulnerability disclosure and telemetry protections.
* 🗺️ **[System Architecture (docs/architecture.dot)](docs/architecture.dot)**: Graphviz system topology.

---

## 🚀 Quickstart Guide

### 1. Python Optimization Core & Simulator
```bash
# Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run unit tests
python3 -m unittest discover tests
```

### 2. Next.js 16 Presentation Dashboard
```bash
# Install dependencies
npm install

# Start development server
npm run dev
# Open http://localhost:3000
```

---

## 1. Executive Summary & Problem Formulation

### 1.1 Context: Urban Electrification in Bhubaneswar
With the rapid increase in Electric Vehicle (EV) adoption across residential apartment clusters (e.g., Patia, Chandrasekharpur, Sundarpada) and IT corridors (Infocity, Infovalley) in Bhubaneswar, local distribution networks face critical operational stress.

Most multi-dwelling residential buildings (MDUs) and IT park sub-campuses are fed by dedicated step-down distribution transformers (typically **250 kVA, 400 kVA, or 500 kVA**, 11 kV / 415 V, 3-phase, 50 Hz) operated under utility regulations (TP Central Odisha Distribution Limited - TPCODL). 

```
                                11 kV Feeder (TPCODL)
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │  11 kV / 415 V Substation│
                            │  Transformer (e.g. 500kVA)
                            └───────────┬────────────┘
                                        │
                         415V Main LT Bus (MCCB Protected)
                                        │
           ┌────────────────────────────┼───────────────────────────┐
           ▼                            ▼                           ▼
    Domestic / IT Base Load      HVAC & Water Pumps         EV Charging Bank
    (Lighting, Fans, TVs, PCs)    (Compressors, Lifts)       (15 - 40 x 7.4 kW / 22 kW)
     Peak: 6:00 PM - 10:00 PM     Inductive Baselines       Uncoordinated Evening Spike
```

### 1.2 The Failure Mechanism (The 6:00 PM – 10:00 PM Window)
1. **Coincident Peak Demand:** Between 6:00 PM and 10:00 PM, domestic base loads naturally reach peak consumption due to air conditioning, kitchen appliances, water heaters, and lighting, consuming **65% to 80%** of rated transformer headroom.
2. **Uncoordinated EV Plug-in:** EV commuters return home and plug into Level 2 AC chargers (typically **7.4 kW / 32A single-phase** or **11–22 kW three-phase**).
3. **Threshold Exceedance:** If 20 vehicles plug in simultaneously at 7.4 kW each, they demand an additional **148 kW (~165 kVA at 0.90 PF)**. Added to a 380 kVA baseline on a 500 kVA transformer, the total demand hits **545 kVA (109% of capacity)**.
4. **Catastrophic Outcomes:**
   - Overcurrent and thermal relay trips causing complete building blackouts.
   - Accelerated transformer insulation degradation (Arrhenius thermal aging of oil and cellulose).
   - Phase imbalance causing excessive neutral currents and voltage sag below the statutory $\pm 6\%$ limit.

---

## 2. Mathematical Modeling & Electrical Formulations

### 2.1 Transformer Power Capacity & Safe Operating Envelope
For a three-phase transformer rated at $S_{\text{rated}}$ (kVA) with rated secondary phase-to-phase voltage $V_{LL} = 415\text{ V}$:

$$\text{Maximum Secondary Line Current: } I_{\text{max}} = \frac{S_{\text{rated}} \times 10^3}{\sqrt{3} \times V_{LL}}$$

* For a **500 kVA** unit:
  $$I_{\text{max}} = \frac{500,000}{1.732 \times 415} \approx 695.6\text{ A per phase}$$
* With an engineering safety headroom margin $\alpha = 0.90$ (90% maximum continuous utilization to protect transformer service life):
  $$P_{\text{safe}}(t) = \alpha \cdot S_{\text{rated}} \cdot \cos\phi_{\text{avg}}$$

### 2.2 Instantaneous Available EV Headroom
At any discrete control epoch $t$ (e.g., every 30 seconds), the net power budget available for allocation to the EV charging cluster is:

$$P_{\text{EV\_budget}}(t) = \max\left(0, \; P_{\text{safe}} - P_{\text{base}}(t) - P_{\text{reserve}}\right)$$

Where:
* $P_{\text{base}}(t) = \sum_{p \in \{R,Y,B\}} V_p(t) \cdot I_{p,\text{base}}(t) \cdot \cos\phi_p(t)$ is real-time building consumption from smart meter telemetry.
* $P_{\text{reserve}}$ is dynamic spinning reserve for transient motor starting (e.g., elevator or pump motor inrush).

### 2.3 Individual Charger Dynamic Power Modulation
Under international standard **IEC 61851-1** and the **OCPP 1.6J / 2.0.1 ChargingProfiles**, AC charging current per vehicle $i$ cannot be adjusted continuously to zero; it operates under a bounded constraint:

$$I_i(t) \in \{0\} \cup [I_{\text{min}}, \; I_{\text{max}}] \quad \text{where } I_{\text{min}} = 6\text{ A}, \; I_{\text{max}} = 32\text{ A}$$

Single-phase charging active power:
$$P_i(t) = V_{\text{phase}}(t) \cdot I_i(t) \cdot \cos\phi_i$$

---

## 3. Dynamic Load Coordination & Optimization Algorithms

The system uses a hierarchical two-stage optimization approach: **Urgency-Indexed Earliest Deadline First (UI-EDF)** coupled with **Constrained Water-Filling Allocation**.

```mermaid
flowchart TD
    A["Telemetry Input: Transformer Load P_base(t), Active EV Sessions"] --> B["Compute Available Headroom P_EV_budget(t)"]
    B --> C{"Is P_EV_budget(t) < Total Requested Power?"}
    C -- No --> D["Allocate Maximum Current (32A) to All Connected EVs"]
    C -- Yes --> E["Compute Urgency Factor (U_i) for each EV"]
    E --> F["Sort EVs into Priority Tiers: Critical, Normal, Deferred"]
    F --> G["Execute Phase-Balanced Water-Filling Current Optimization"]
    G --> H["Dispatch SetChargingProfile Directives via OCPP / WebSockets"]
    H --> I["Update Local UI & Telemetry Logs (30s Cycle)"]
```

### 3.1 Session Urgency Metric ($U_i$)
When an EV driver plugs in, the session parameters are registered:
* Current State of Charge: $\text{SoC}_i(t) \in [0, 1]$
* Target State of Charge: $\text{SoC}_i^{\text{target}} \in (0, 1]$ (default: $0.85$ or $1.0$)
* Battery Usable Capacity: $C_i$ (kWh)
* Expected Departure Time: $T_i^{\text{dep}}$
* Remaining Duration: $\Delta t_i(t) = T_i^{\text{dep}} - t$ (Hours)

The minimum required continuous power to meet departure deadline is:

$$P_i^{\text{required}}(t) = \frac{(\text{SoC}_i^{\text{target}} - \text{SoC}_i(t)) \cdot C_i}{\eta_{\text{chg}} \cdot \Delta t_i(t)}$$

*(where $\eta_{\text{chg}} \approx 0.92$ is onboard charger conversion efficiency).*

The dimensionless **Urgency Index ($U_i$)** is defined as:

$$U_i(t) = \frac{P_i^{\text{required}}(t)}{P_i^{\text{nameplate}}}$$

| Urgency Score | Classification | Action Taken by Coordinator |
| :--- | :--- | :--- |
| **$U_i \ge 1.0$** | **CRITICAL** | Cannot meet deadline without maximum current. Fixed at 32A ($7.4\text{ kW}$). |
| **$0.4 \le U_i < 1.0$** | **NORMAL** | Dynamically throttled between $10\text{A} - 24\text{A}$ proportional to available headroom. |
| **$U_i < 0.4$** | **DEFERRED** | Ample dwell time (e.g., parked until 8:00 AM). Throttled to $6\text{A}$ or paused; shifted to post-10:00 PM off-peak window. |

### 3.2 Phase Balancing Constraint
Because most residential EV chargers are single-phase ($230\text{ V}$ Line-to-Neutral) connected across phases $R$, $Y$, or $B$, uncoordinated charging causes severe neutral shift and voltage distortion.

The optimizer enforces:
$$\max_{p, q \in \{R,Y,B\}} \left| I_p(t) - I_q(t) \right| \le \Delta I_{\text{imbalance\_max}} \quad (\text{typically } \le 20\%)$$

---

## 4. System Architecture & Components

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           PRESENTATION LAYER                            │
│  Next.js 16 (App Router) + React 19 + Tailwind v4 + shadcn/ui + Recharts│
│                                                                         │
│  ┌──────────────────────────────┐    ┌───────────────────────────────┐  │
│  │ Facility Commander Dashboard │    │  Resident Mobile EV Portal    │  │
│  │ - 3-Phase Realtime Gauges    │    │  - Target SoC Slider          │  │
│  │ - Transformer Thermal Headroom│   │  - Departure Time Picker      │  │
│  │ - Interactive Disaster Toggle│    │  - Realtime Cost & Savings    │  │
│  └──────────────┬───────────────┘    └───────────────┬───────────────┘  │
└─────────────────┼────────────────────────────────────┼──────────────────┘
                  │       WebSockets / REST API        │
┌─────────────────▼────────────────────────────────────▼──────────────────┐
│                           COORDINATION ENGINE                           │
│                 Node.js (Express 5) / Python Core Service               │
│                                                                         │
│  ┌─────────────────────────┐  ┌──────────────────────────────────────┐  │
│  │ Session Registry        │  │ Dynamic Load Management (DLM) Core   │  │
│  │ Active Vehicle States   │  │ - Headroom Estimator                 │  │
│  │ Prioritization Queue    │  │ - Constrained Water-Filling Solver   │  │
│  └───────────┬─────────────┘  └──────────────────┬───────────────────┘  │
└──────────────┼───────────────────────────────────┼──────────────────────┘
               │                                   │
┌──────────────▼───────────────────────────────────▼──────────────────────┐
│                    TELEMETRY & SIMULATION ENGINE                        │
│                                                                         │
│  ┌──────────────────────────────┐    ┌───────────────────────────────┐  │
│  │ Building Smart Meter Sim     │    │ Virtual EV Charger Fleet      │  │
│  │ - Bhubaneswar Evening Profile│    │ - 20-50 Simulated Chargers    │  │
│  │ - 6 PM - 10 PM Spike Curve   │    │ - OCPP 1.6J Smart Profile Bus │  │
│  └──────────────────────────────┘    └───────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Data Models & API Specifications

### 5.1 EV Charging Session Object
```typescript
export interface EVChargingSession {
  sessionId: string;
  chargerId: string;
  phase: 'R' | 'Y' | 'B';          // Grid electrical phase connection
  evModel: string;                 // e.g. "Tata Nexon EV", "MG ZS EV"
  batteryCapacityKWh: number;      // e.g. 40.5
  currentSoC: number;              // 0.0 - 1.0 (e.g. 0.28)
  targetSoC: number;               // 0.0 - 1.0 (e.g. 0.90)
  pluginTime: string;              // ISO Timestamp
  departureTime: string;           // ISO Timestamp
  priorityTier: 'VIP_EMERGENCY' | 'STANDARD' | 'ECONOMY';
  
  // Real-time calculated properties
  allocatedCurrentAmps: number;    // 0 or 6 to 32
  activePowerKW: number;           // Calculated real-time draw
  urgencyIndex: number;            // U_i
}
```

### 5.2 Transformer Telemetry Frame (Dispatched every 1s–5s via WebSocket)
```typescript
export interface TransformerTelemetry {
  timestamp: string;
  substationId: string;
  ratedCapacityKVA: number;        // e.g. 500
  safetyLimitKW: number;           // e.g. 405 (90% threshold at 0.9 PF)
  
  phaseMetrics: {
    phaseR: { voltageV: number; currentA: number; powerKW: number };
    phaseY: { voltageV: number; currentA: number; powerKW: number };
    phaseB: { voltageV: number; currentA: number; powerKW: number };
  };
  
  totalBaseLoadKW: number;         // Apartment/Campus baseline non-EV load
  totalEVLoadKW: number;           // Aggregate demand from all active chargers
  totalLoadKW: number;             // Base + EV
  utilizationPercentage: number;   // (totalLoadKW / safetyLimitKW) * 100
  isRelayTripped: boolean;         // True if uncoordinated overload occurred
  activeVehiclesCount: number;
}
```

---

## 6. Demonstration Scenarios & Evaluation Metrics

To showcase the system in a competition or live evaluation:

### Scenario 1: The Uncoordinated Disaster (Baseline Demo)
* **Time:** 19:15 HRS (7:15 PM peak).
* **Setup:** Building baseline load is $360\text{ kW}$ on a $500\text{ kVA}$ transformer ($450\text{ kW}$ limit).
* **Event:** 20 EVs arrive and demand $7.4\text{ kW}$ ($32\text{A}$) without coordination ($+148\text{ kW}$).
* **Result:** Total demand hits $508\text{ kW}$ (**112.8% of capacity**).
* **UI Behavior:** Visual gauge turns flashing red, overcurrent alarm sounds, breaker disconnects simulated building load.

### Scenario 2: The GridSync-EV Coordinated Response (Your System)
* **Event:** Same baseline ($360\text{ kW}$) and same 20 EVs arrive.
* **Result:** System detects available headroom: $450\text{ kW} - 360\text{ kW} = 90\text{ kW}$.
* **Action:**
  - Identifies 4 critical vehicles (low battery, leaving at 8:30 PM): allocated full $32\text{A}$ ($29.6\text{ kW}$).
  - Remaining $60.4\text{ kW}$ is distributed among the other 16 vehicles at $10\text{A} - 16\text{A}$.
  - Peak load stays capped at **$435\text{ kW}$ (96.6% of safe limit)**.
  - Zero breaker trips; 100% of vehicles meet their target morning SoC.

### Scenario 3: Economic Time-of-Day (ToD) Tariff Optimization
Using TPCODL / OERC tariff schedules:
* **Peak Hours (6 PM – 10 PM):** Higher tariff rate (₹8.50 / kWh).
* **Off-Peak Hours (10 PM – 6 AM):** Discounted rate (₹4.80 / kWh).
* The dashboard tracks and displays **rupees saved** for the apartment society by shifting non-critical energy blocks into off-peak hours.

---

## 7. Implementation Roadmap

```
Week 1: Mathematical Engine & Fleet Simulation
  ├── Implement core Python/TypeScript DLM algorithm (UI-EDF solver).
  ├── Create mock EV fleet generator (randomized SoC, deadlines, vehicle specs).
  └── Build building baseline load curve generator for Bhubaneswar evening profile.

Week 2: Backend Architecture & WebSocket Pipeline
  ├── Build Node.js / Express 5 real-time server with WebSocket broadcaster.
  ├── Wire session state manager and dynamic throttling loop (10s resolution).
  └── Implement fault-injection switches (Overload, Emergency VIP charge, Phase trip).

Week 3: Next.js 16 Command Center Frontend
  ├── Design primary dashboard (Transformer Dial Gauge, 3-Phase load curves).
  ├── Build Charger Grid matrix with live current modulation indicators (6A - 32A).
  └── Implement "Disaster Mode" toggle for immediate side-by-side comparison.

Week 4: Polish, Analytics & Presentation Artifacts
  ├── Add OERC / TPCODL cost savings calculator widget.
  ├── Package self-contained runnable demo with preset evaluation scenarios.
  └── Finalize project report and presentation deck.
```

---

## 8. Team Roles, Skill Matrix & AI Stack Integration

### 8.1 Required Role Set & Responsibilities

| Role | Key Focus Areas | Deliverables Owned |
| :--- | :--- | :--- |
| **Full-Stack UI/UX Lead** | Next.js 16, React 19, Tailwind v4, Recharts, WebSocket clients | Facility Commander Dashboard, Resident EV Portal, Disaster Mode visualizer, 3-Phase gauge components. |
| **Optimization & Backend Lead** | Node.js (Express 5) / Python, WebSockets, OCPP 1.6J/2.0.1 modeling | Real-time coordination engine, constrained water-filling solver, urgency-indexed EDF scheduler, session state manager. |
| **Power Systems & Data Science Lead** | Electrical grid modeling, tabular forecasting, Scikit-Learn / PyTorch | Transformer thermal loss model, building peak baseline predictor (6 PM–10 PM), TPCODL Time-of-Day (ToD) tariff optimization engine. |

### 8.2 Team Skill Set & Tooling Matrix

* **Frontend & Presentation:** React 19, Next.js 16 (App Router), Tailwind CSS v4, Lucide Icons, Recharts, xyflow node graphs.
* **Backend & Real-Time Bus:** Node.js, Express 5, TypeScript, WebSockets (`ws`), REST APIs.
* **AI & Optimization Stack:**
  * **Load Forecasting:** TabPFN-v2 / Scikit-Learn Gradient Boosting / PyTorch regression for predicting non-EV baseline peaks from ambient temperature and historical occupancy.
  * **Dynamic Dispatch Agent:** Local LLM / Agentic dispatcher (Gemini API or local Ollama/Gemma) to interpret grid warning flags and auto-compose dispatch notifications for building facility teams.
  * **Mathematical Optimization:** SciPy Optimize / NumPy / custom constrained water-filling heuristic for 6A–32A modulation.
* **Domain Standards & Hardware Simulation:** IEC 61851-1 signaling emulation, OCPP 1.6J Smart Charging profiles, IEEE 3-phase unbalance standards.


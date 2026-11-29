# CLAUDE.md — Anthropic Claude Code & Agent Guidance

This file provides dedicated project conventions, commands, and architecture rules for Claude Code and Anthropic models operating on **GridSync-EV (Sillycon)**.

---

## 🛠️ Build & Dev Commands

```bash
# Python Backend / Simulation / ML Engine
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m unittest discover tests/

# Node.js / Next.js Web Application
npm install
npm run dev          # Start local dev server (http://localhost:3000)
npm run build        # Production build
npm test             # Run test suite
```

---

## ⚡ Core Domain Rules (Never Violate)

1. **Current Modulation Bounds:** All charging current commands must be either `0A` (OFF/paused) or within `[6A, 32A]` (in 1A increments) per IEC 61851-1. Never command values between 1A and 5A.
2. **Transformer Safety Ceiling:** Aggregate 3-phase load must never exceed 90% continuous rating of the distribution transformer (typically 500 kVA / 450 kW).
3. **Phase Imbalance Limit:** Neutral unbalance $|I_R - I_Y|, |I_Y - I_B|, |I_B - I_R|$ must remain $\le 20\%$.
4. **Deterministic Testing:** Always use fixed seeds (`seed=42`) when generating synthetic EV arrivals or building load curves.

---

## 🧠 Multi-Model & Tooling Architecture

Claude models should interface with the system using standard tool calls defined in `AI.md`:
* `get_substation_telemetry()`
* `throttle_charger_session(charger_id, target_current)`
* `override_emergency_priority(vehicle_id)`
* `draft_discom_work_order(incident_details)`

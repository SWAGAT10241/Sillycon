# CODEX.md — OpenAI Codex & ChatGPT Instructions

This file instructs OpenAI Codex, ChatGPT, and related GPT/o-series coding agents on conventions and strict safety boundaries for **GridSync-EV (Sillycon)**.

---

## Project Purpose
GridSync-EV (TX-ELE-03) is a real-time EV charging load coordinator designed for residential apartments and IT park campuses in Bhubaneswar, India. It prevents evening peak overloads (6 PM – 10 PM) on 250 kVA – 500 kVA distribution transformers.

## Domain Constraints (Strict & Mandatory)
1. **Current Setpoints:** Only 0A (OFF/Suspended) OR integer values between 6A and 32A (IEC 61851-1 / OCPP 1.6J/2.0.1 standard). Never output current values between 1A and 5A.
2. **Transformer Limit:** Continuous total load must never exceed 90% of rated kVA capacity.
3. **Phase Imbalance Limit:** $|I_R - I_Y|, |I_Y - I_B|, |I_B - I_R| \le 20\%$ to protect neutral conductors from burning.
4. **Hardware Sovereignty:** Software cannot override physical circuit breakers or trip protective relays.

## Multi-Agent Architecture
- **Supervisor Agent:** Orchestrates telemetry ingestion, optimization loop, and UI events.
- **Telemetry Agent:** Streams 3-phase voltages, currents, power factors, and baseline domestic consumption.
- **Optimization Agent:** Runs Urgency-Indexed Earliest Deadline First (UI-EDF) constrained water-filling current allocation.
- **Facility Dispatcher:** Drafts operator alerts and auto-generates TPCODL DISCOM work orders.

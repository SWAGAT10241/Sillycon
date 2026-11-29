# 🤖 AGENTS.md — Agent System Architecture, Capabilities & Safety Boundaries

This document defines the roles, operational capabilities, functional scopes, and strict safety boundaries for all AI agents operating within the **GridSync-EV (Sillycon)** ecosystem.

---

## 1. Multi-Agent System Roles

GridSync-EV uses a coordinated multi-agent model to manage grid health, scheduling, and utility communication:

```
                                  ┌────────────────────────┐
                                  │   Supervisor Agent     │
                                  │   (System Arbiter)     │
                                  └───────────┬────────────┘
                                              │
                 ┌────────────────────────────┼───────────────────────────┐
                 ▼                            ▼                           ▼
      ┌──────────────────────┐   ┌─────────────────────────┐  ┌────────────────────────┐
      │   Telemetry Agent    │   │   Optimization Agent    │  │   Facility Dispatcher  │
      │   (Sensor Ingestion) │   │   (DLM & Phase Balancer)│  │   (Alerts & Work Orders)   │
      └──────────────────────┘   └─────────────────────────┘  └────────────────────────┘
```

| Agent Name | Primary Responsibility | Authorized Toolcalls |
| :--- | :--- | :--- |
| **Supervisor Agent** | Overall workflow arbitration, health watchdog, state validation. | `get_system_state`, `set_operational_mode`, `halt_simulation` |
| **Telemetry Agent** | Substation meter & charger stream monitoring, noise filtering, anomaly detection. | `ingest_telemetry`, `detect_transients`, `flag_overcurrent` |
| **Optimization Agent** | Solves dynamic current allocations (6A–32A) and phase balancing under headroom constraints. | `solve_waterfilling`, `update_charging_profiles`, `rebalance_phases` |
| **Facility Dispatcher** | Synthesizes plain-language operator notifications and generates TPCODL DISCOM work orders. | `dispatch_facility_alert`, `draft_discom_ticket`, `notify_resident` |

---

## 2. Capabilities (What Agents Can Do)

1. **Autonomous Current Modulation:**
   * Compute dynamic continuous/discrete current setpoints for all active OCPP chargers every 10–30 seconds.
   * Modulate charging speeds between $6\text{A}$ and $32\text{A}$ to prevent building transformer overloads during peak hours (6 PM – 10 PM).
2. **Urgency & Deadline Prioritization:**
   * Evaluate vehicle state of charge (SoC) and departure deadlines to prevent morning stranded-vehicle complaints.
   * Auto-promote critical sessions into emergency fast-charge slots when mathematically validated against available capacity.
3. **Phase Imbalance Redistribution:**
   * Actively balance aggregate charging load across $R$, $Y$, and $B$ phases by selectively throttling single-phase 2W/4W chargers.
4. **Automated Incident Triage:**
   * Detect impending thermal overloads and generate standard IEEE/DISCOM incident tickets with technical metrics (current, PF, ambient temperature, historical utilization).

---

## 3. Strict Limitations & Guardrails (What Agents CANNOT Do)

To ensure electrical safety and system reliability, agents must enforce non-negotiable boundaries:

```
                                ⛔ CRITICAL BOUNDARIES ⛔
  ┌───────────────────────────────────────────────────────────────────────────────────┐
  │ 1. Current Window: NEVER command current below 6A (except 0A/OFF) or above 32A.    │
  │ 2. Transformer Hard Cap: Total aggregate load must NEVER exceed 95% of kVA rating.│
  │ 3. Phase Imbalance: Maximum phase-to-phase current delta must NOT exceed 20%.      │
  │ 4. No Physical Breaker Override: Agents cannot override hardware protection trips. │
  │ 5. Privacy: Driver travel logs and GPS history must remain strictly on-device.     │
  └───────────────────────────────────────────────────────────────────────────────────┘
```

### Detailed Safety Constraints:
* **Current Boundary:** IEC 61851-1 specifies that J1772 / Type-2 AC charging control pilot PWM duty cycle only supports 6A to 32A (or 0A to suspend). Any agent command specifying $1\text{A} - 5\text{A}$ or $> 32\text{A}$ is invalid and rejected by the validator.
* **Transformer Protection:** Under no circumstance may the optimization agent relax the transformer safety threshold $\alpha \cdot S_{\text{rated}}$ to satisfy charging deadlines. If headroom is zero, chargers must be queued or suspended.
* **Neutral Current Ceiling:** Single-phase charging must never cause neutral conductor current to exceed $1.2 \times I_{\text{phase\_rated}}$.
* **Hardware Sovereign Protection:** Hardware protective relays (MCCBs, earth-leakage relays) take absolute precedence over software directives. Agents must not attempt software reclosure without manual operator acknowledgment.

---

## 4. Coding Agent Instructions & Repository Conventions

When writing code in this repository:
1. **Zero Hallucinated Standards:** All grid calculations must strictly align with 3-phase AC power formulas ($P = \sqrt{3} V_{LL} I_L \cos\phi$).
2. **TypeScript & Python Type-Safety:** All data payloads (telemetry frames, charging profiles, incident logs) must implement strict schemas without `any` types.
3. **Simulation Replayability:** All test suites and synthetic fleet generators must use deterministic seeds to reproduce grid overload scenarios cleanly.

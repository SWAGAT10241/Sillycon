# GitHub Copilot Instructions for GridSync-EV (Sillycon)

GridSync-EV is a smart-grid EV charging load coordination system targeting residential apartments and IT park campuses in Bhubaneswar.

## Architecture Guidelines
- **Frontend:** Next.js 16 (App Router), React 19, Tailwind CSS v4, Lucide Icons, Recharts.
- **Backend & Core:** Node.js Express 5 / Python FastAPI, WebSockets (`ws`), JSON schemas for telemetry.
- **Optimization:** Constrained Water-Filling algorithm, Urgency Factor $U_i = \frac{\text{Required Energy}}{\text{Remaining Time} \times P_{\text{max}}}$.

## Critical Electrical Constraints
- Never emit EV charging currents between 1A and 5A. Valid currents are either 0A or 6A–32A (IEC 61851-1).
- Total simulated substation load must remain $\le 0.90 \times S_{\text{rated}}$ (e.g. 450 kW on 500 kVA).
- Always enforce 3-phase balancing across Phase R, Phase Y, and Phase B.

"""
GridSync-EV Core Optimization Engine (DLM Solver)
Project Code: TX-ELE-03
Implements Urgency-Indexed Earliest Deadline First (UI-EDF) with constrained water-filling current allocation.
"""

from dataclasses import dataclass
from typing import List, Dict, Literal
import math

Phase = Literal['R', 'Y', 'B']

@dataclass
class EVSession:
    session_id: str
    charger_id: str
    phase: Phase
    battery_capacity_kwh: float
    current_soc: float       # 0.0 to 1.0
    target_soc: float        # e.g. 0.85 to 1.0
    remaining_hours: float   # Hours until departure
    max_current_amps: float = 32.0
    min_current_amps: float = 6.0
    efficiency: float = 0.92
    voltage_v: float = 230.0 # Single phase Line-to-Neutral

    @property
    def needed_energy_kwh(self) -> float:
        return max(0.0, (self.target_soc - self.current_soc) * self.battery_capacity_kwh)

    @property
    def max_power_kw(self) -> float:
        return (self.voltage_v * self.max_current_amps) / 1000.0

    @property
    def urgency_index(self) -> float:
        if self.remaining_hours <= 0:
            return 999.0
        required_power_kw = self.needed_energy_kwh / (self.efficiency * self.remaining_hours)
        return required_power_kw / self.max_power_kw


class DynamicLoadManager:
    def __init__(self, transformer_rated_kva: float = 500.0, safety_factor: float = 0.90, power_factor: float = 0.90):
        self.transformer_rated_kva = transformer_rated_kva
        self.safety_factor = safety_factor
        self.power_factor = power_factor
        self.safe_limit_kw = self.transformer_rated_kva * self.safety_factor * self.power_factor

    def compute_headroom_kw(self, base_load_kw: float) -> float:
        """Returns active headroom available for EV charging."""
        return max(0.0, self.safe_limit_kw - base_load_kw)

    def allocate_currents(self, sessions: List[EVSession], base_load_kw: float) -> Dict[str, float]:
        """
        Solves discrete/continuous current setpoints [6A - 32A] per vehicle under transformer headroom.
        """
        available_headroom_kw = self.compute_headroom_kw(base_load_kw)
        allocations: Dict[str, float] = {s.session_id: 0.0 for s in sessions}

        if not sessions or available_headroom_kw <= 0:
            return allocations

        # Sort sessions by descending urgency
        sorted_sessions = sorted(sessions, key=lambda s: s.urgency_index, reverse=True)

        # Stage 1: Try allocating minimum current (6A) to urgent sessions
        remaining_budget_kw = available_headroom_kw

        eligible_sessions: List[EVSession] = []
        for s in sorted_sessions:
            if s.needed_energy_kwh <= 0.01:
                continue
            min_power_kw = (s.voltage_v * s.min_current_amps) / 1000.0
            if remaining_budget_kw >= min_power_kw:
                allocations[s.session_id] = s.min_current_amps
                remaining_budget_kw -= min_power_kw
                eligible_sessions.append(s)

        # Stage 2: Distribute remaining headroom proportionally by urgency up to 32A
        if eligible_sessions and remaining_budget_kw > 0:
            for s in eligible_sessions:
                current_power = (s.voltage_v * allocations[s.session_id]) / 1000.0
                max_additional_amps = s.max_current_amps - allocations[s.session_id]
                max_additional_kw = (s.voltage_v * max_additional_amps) / 1000.0

                alloc_kw = min(remaining_budget_kw, max_additional_kw)
                additional_amps = (alloc_kw * 1000.0) / s.voltage_v
                allocations[s.session_id] = round(allocations[s.session_id] + additional_amps, 1)
                remaining_budget_kw -= alloc_kw

                if remaining_budget_kw <= 0.05:
                    break

        return allocations

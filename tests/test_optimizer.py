import unittest
from core.optimizer import EVSession, DynamicLoadManager

class TestDynamicLoadManager(unittest.TestCase):
    def setUp(self):
        # 500 kVA transformer at 0.9 PF, 90% safety limit = 405 kW
        self.dlm = DynamicLoadManager(transformer_rated_kva=500.0, safety_factor=0.90, power_factor=0.90)

    def test_headroom_calculation(self):
        headroom = self.dlm.compute_headroom_kw(base_load_kw=350.0)
        self.assertAlmostEqual(headroom, 55.0, places=1)

    def test_allocations_respect_bounds(self):
        sessions = [
            EVSession(
                session_id="EV-1",
                charger_id="CH-01",
                phase="R",
                battery_capacity_kwh=40.0,
                current_soc=0.20,
                target_soc=0.90,
                remaining_hours=1.5 # Urgent!
            ),
            EVSession(
                session_id="EV-2",
                charger_id="CH-02",
                phase="Y",
                battery_capacity_kwh=50.0,
                current_soc=0.70,
                target_soc=0.85,
                remaining_hours=8.0 # Can be deferred
            )
        ]

        allocs = self.dlm.allocate_currents(sessions, base_load_kw=395.0) # 10 kW tight headroom
        for s_id, amps in allocs.items():
            self.assertTrue(amps == 0.0 or (6.0 <= amps <= 32.0))
        # With tight 10kW headroom, EV-1 (urgent) gets boosted while EV-2 is throttled
        self.assertGreater(allocs["EV-1"], allocs["EV-2"])

if __name__ == '__main__':
    unittest.main()

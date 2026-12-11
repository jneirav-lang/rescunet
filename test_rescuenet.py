import unittest
from rescue_core import RoadNetwork, EmergencySystem, benchmark


class RescueNetTests(unittest.TestCase):
    def setUp(self):
        self.network = RoadNetwork()
        for node in ["Base", "A", "B", "Hospital"]:
            self.network.add_node(node)
        self.network.add_edge("Base", "A", 2)
        self.network.add_edge("A", "B", 3)
        self.network.add_edge("B", "Hospital", 4)
        self.network.add_edge("Base", "Hospital", 20)

    def test_bfs_returns_all_reachable_nodes(self):
        order, levels = self.network.bfs("Base")
        self.assertEqual(levels["Hospital"], 1)
        self.assertEqual(set(order), {"Base", "A", "Hospital", "B"})

    def test_dfs_finds_all_nodes(self):
        self.assertEqual(set(self.network.dfs("Base")),
                         {"Base", "A", "B", "Hospital"})

    def test_dijkstra_uses_minimum_weight_route(self):
        distance, path = self.network.dijkstra("Base", "Hospital")
        self.assertEqual(distance, 9)
        self.assertEqual(path, ["Base", "A", "B", "Hospital"])

    def test_greedy_selects_nearest_available_unit(self):
        system = EmergencySystem(self.network)
        system.add_unit("Lejana", "Hospital", ["UCI"], True)
        system.add_unit("Cercana", "Base", ["UCI"], True)
        system.add_unit("Ocupada", "A", ["UCI"], False)
        choice = system.greedy_assign_unit("B", ["UCI"])
        self.assertIsNotNone(choice)
        self.assertEqual(choice[1], "Lejana")
        self.assertEqual(choice[0], 4)

    def test_benchmark_has_three_sizes(self):
        results = benchmark((20, 40, 80), 2)
        self.assertEqual([row["nodes"] for row in results], [20, 40, 80])

    def test_removing_blocked_edge_forces_alternative_route(self):
        self.network.remove_edge("Base", "A")
        distance, path = self.network.dijkstra("Base", "B")
        self.assertEqual(distance, 24)
        self.assertEqual(path, ["Base", "Hospital", "B"])

    def test_dynamic_programming_assigns_patients_with_capacity_limits(self):
        system = EmergencySystem(self.network)
        system.add_hospital("Hospital", "Hospital", 1, ["UCI"])
        system.add_hospital("Alternative", "A", 1, ["UCI"])
        patients = [
            {"id": "P1", "location": "Base", "severity": "Rojo", "specialty": "UCI"},
            {"id": "P2", "location": "B", "severity": "Amarillo", "specialty": "UCI"},
        ]
        assignments = system.allocate_patients_dp(patients)
        self.assertEqual(len(assignments), 2)
        self.assertEqual(
            {assignment["hospital"]["id"] for assignment in assignments},
            {"Hospital", "Alternative"},
        )

    def test_hospital_selection_returns_none_without_required_specialty(self):
        system = EmergencySystem(self.network)
        system.add_hospital("Hospital", "Hospital", 1, ["Trauma"])
        self.assertIsNone(system.select_hospital_dp("Base", "Rojo", "UCI"))


if __name__ == "__main__":
    unittest.main()

import unittest
from generator.shared.schema import empty_case, row
from validator import reference as ref


class ReferenceTests(unittest.TestCase):
    def test_overlap_occurrences(self):
        self.assertEqual(ref.occurrences("AAAA", "AA"), 3)

    def test_non_tight_edit_bound(self):
        self.assertTrue(ref.edit_bound_valid("AB", "AC", 3))
        self.assertFalse(ref.edit_bound_valid("AB", "AC", 0))

    def test_touching_is_compatible(self):
        windows = [row("windows", 1, 0, 5, 2), row("windows", 2, 5, 10, 3)]
        self.assertEqual(ref.interval_opt(windows, False), 2)
        self.assertEqual(ref.window_stats(windows), (0, 1))

    def test_all_shortest_hop_routes(self):
        case = empty_case("test")
        case["locations"] = [row("locations", i, "D" if i == 0 else "J", 0) for i in range(4)]
        case["roads"] = [row("roads", i, a, b, cost, 1) for i, (a, b, cost) in enumerate([(0, 1, 50), (0, 2, 1), (1, 3, 50), (2, 3, 1)])]
        distance, fewest, levels = ref.route_costs(case)
        self.assertEqual((distance[3], fewest[3], levels[3]), (2, 2, 2))

    def test_ratio_id_tie(self):
        crates = [row("crates", 2, 0, 4, 20, 0, 10000002), row("crates", 1, 0, 2, 10, 0, 10000001)]
        self.assertEqual(ref.greedy_cargo(crates, 4), 10)

    def test_cover_optimum_not_planted_count(self):
        edges = [row("sensor_edges", 0, 1), row("sensor_edges", 0, 2)]
        self.assertEqual(ref.cover_opt(edges, 3), 1)


if __name__ == "__main__":
    unittest.main()

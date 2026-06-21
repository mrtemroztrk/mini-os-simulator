"""
Test - SSD vs HDD Analysis (Module 16)
"""

import unittest
from disk.ssd_hdd_analysis import HDDSimulator, SSDSimulator, compare_hdd_ssd


class TestHDDSimulator(unittest.TestCase):

    def test_seek_time_proportional_to_distance(self):
        hdd = HDDSimulator(avg_seek_factor=0.05, rotation_delay=0, max_track=200)
        res_near = hdd.access(10)   # distance=10
        hdd.current_position = 0
        res_far = hdd.access(100)   # distance=100
        self.assertGreater(res_far["seek_time"], res_near["seek_time"])

    def test_total_includes_all_components(self):
        hdd = HDDSimulator()
        res = hdd.access(50)
        self.assertGreater(res["total"], 0)
        self.assertIn("seek_time", res)
        self.assertIn("rotational_delay", res)

    def test_process_requests_returns_stats(self):
        hdd = HDDSimulator()
        stats = hdd.process_requests([10, 50, 100])
        self.assertEqual(stats["request_count"], 3)
        self.assertGreater(stats["total_time"], 0)
        self.assertGreater(stats["avg_time"], 0)


class TestSSDSimulator(unittest.TestCase):

    def test_access_time_is_low_and_consistent(self):
        ssd = SSDSimulator(access_latency=0.1)
        res1 = ssd.access(10)
        res2 = ssd.access(190)
        # SSD'de konum fark etmez, her iki erişim de düşük olmalı
        self.assertLess(res1["total"], 1.0)
        self.assertLess(res2["total"], 1.0)

    def test_no_seek_time(self):
        ssd = SSDSimulator()
        res = ssd.access(100)
        self.assertNotIn("seek_time", res)

    def test_process_requests(self):
        ssd = SSDSimulator()
        stats = ssd.process_requests([10, 50, 100, 150])
        self.assertEqual(stats["request_count"], 4)


class TestComparison(unittest.TestCase):

    def test_ssd_faster_than_hdd(self):
        requests = [98, 183, 37, 122, 14, 124, 65, 67]
        result = compare_hdd_ssd(requests)
        self.assertGreater(result["hdd"]["total_time"],
                           result["ssd"]["total_time"])
        self.assertGreater(result["speedup"], 1.0)

    def test_speedup_increases_with_random_access(self):
        import random
        random.seed(42)
        random_reqs = [random.randint(0, 200) for _ in range(50)]
        result = compare_hdd_ssd(random_reqs)
        # Random erişimde SSD avantajı daha belirgin olmalı
        self.assertGreater(result["speedup"], 5.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

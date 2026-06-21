"""
Test - Disk Scheduling ve RAID (Modul 12-13)
"""

import unittest
from disk.fcfs_disk import fcfs_disk_schedule
from disk.sstf import sstf_disk_schedule
from disk.raid import (raid0_write, raid0_read_all,
                       raid1_write, raid1_read)


class TestFCFSDisk(unittest.TestCase):

    def test_order_follows_request_sequence(self):
        requests = [98, 183, 37, 122, 14, 124, 65, 67]
        order, _ = fcfs_disk_schedule(requests, start_position=53)
        self.assertEqual(order, [53] + requests)

    def test_total_head_movement_known_value(self):
        requests = [98, 183, 37, 122, 14, 124, 65, 67]
        _, total = fcfs_disk_schedule(requests, start_position=53)
        self.assertEqual(total, 640)

    def test_empty_requests(self):
        order, total = fcfs_disk_schedule([], start_position=53)
        self.assertEqual(total, 0)
        self.assertEqual(order, [53])


class TestSSTFDisk(unittest.TestCase):

    def test_sstf_total_less_than_or_equal_fcfs(self):
        requests = [98, 183, 37, 122, 14, 124, 65, 67]
        _, fcfs_total = fcfs_disk_schedule(requests, start_position=53)
        _, sstf_total = sstf_disk_schedule(requests, start_position=53)
        self.assertLessEqual(sstf_total, fcfs_total)

    def test_sstf_selects_nearest_first(self):
        order, _ = sstf_disk_schedule([40, 100], start_position=50)
        self.assertEqual(order[1], 40)

    def test_all_requests_served(self):
        requests = [98, 183, 37, 122, 14, 124, 65, 67]
        order, _ = sstf_disk_schedule(requests, start_position=53)
        for r in requests:
            self.assertIn(r, order)


class TestRAID0(unittest.TestCase):

    def test_striping_round_robin(self):
        data = ["B0", "B1", "B2", "B3", "B4", "B5"]
        disks = raid0_write(data, num_disks=3)
        self.assertEqual(disks[0].blocks, ["B0", "B3"])
        self.assertEqual(disks[1].blocks, ["B1", "B4"])
        self.assertEqual(disks[2].blocks, ["B2", "B5"])

    def test_data_loss_on_disk_failure(self):
        data = ["B0", "B1", "B2", "B3", "B4", "B5"]
        disks = raid0_write(data, num_disks=3)
        disks[1].fail()
        result = raid0_read_all(disks)
        self.assertIn(None, result)


class TestRAID1(unittest.TestCase):

    def test_mirroring_copies_to_all_disks(self):
        data = ["B0", "B1", "B2"]
        disks = raid1_write(data, num_disks=2)
        self.assertEqual(disks[0].blocks, data)
        self.assertEqual(disks[1].blocks, data)

    def test_fault_tolerance_one_disk_fails(self):
        data = ["B0", "B1", "B2"]
        disks = raid1_write(data, num_disks=2)
        disks[0].fail()
        result = raid1_read(disks)
        self.assertEqual(result, data)

    def test_all_disks_fail_raises(self):
        data = ["B0", "B1"]
        disks = raid1_write(data, num_disks=2)
        disks[0].fail()
        disks[1].fail()
        with self.assertRaises(IOError):
            raid1_read(disks)

    def test_storage_overhead(self):
        data = ["B0", "B1", "B2"]
        disks = raid1_write(data, num_disks=3)
        total_blocks = sum(len(d.blocks) for d in disks)
        self.assertEqual(total_blocks, len(data) * 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)

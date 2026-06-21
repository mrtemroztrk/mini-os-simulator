"""
Test - CPU Scheduling
------------------------
Senaryolar:
  1. FCFS: process'ler arrival sırasına göre mi çalışıyor?
  2. FCFS: waiting/turnaround time elle hesapladığımız değerle eşleşiyor mu?
  3. Round Robin: hiçbir process'in remaining_time'ı negatife düşmüyor mu,
     hepsi sonunda TERMINATED oluyor mu?
  4. MLFQ: tüm process'ler sonunda bitiyor mu (hiçbiri sonsuz döngüde kalmıyor mu)?
"""

import unittest
from process.pcb import PCB, TERMINATED
from scheduling.fcfs import fcfs_schedule
from scheduling.round_robin import round_robin_schedule
from scheduling.mlfq import MLFQ
from scheduling.metrics import calculate_waiting_time, calculate_turnaround_time


class TestFCFS(unittest.TestCase):

    def test_simple_fcfs_known_values(self):
        # Elle hesaplanmış basit bir örnek: tek process, arrival=0, burst=5
        # -> completion=5, turnaround=5, waiting=0.
        p = PCB(pid=1, arrival_time=0, burst_time=5)
        fcfs_schedule([p])
        self.assertEqual(p.completion_time, 5)
        self.assertEqual(calculate_turnaround_time(p), 5)
        self.assertEqual(calculate_waiting_time(p), 0)

    def test_fcfs_order_follows_arrival(self):
        # arrival sırası: p2(arrival=1) p1'den (arrival=0) sonra gelir
        # ama p1 listede ikinci sırada olsa da FCFS arrival'a göre
        # SIRALAMALI -> p1 önce çalışmalı.
        p1 = PCB(pid=1, arrival_time=0, burst_time=2)
        p2 = PCB(pid=2, arrival_time=1, burst_time=2)
        log = fcfs_schedule([p2, p1])  # bilerek ters sırada veriyoruz
        first_pid_running = log[0][0]
        self.assertEqual(first_pid_running, 1)

    def test_all_processes_terminated(self):
        procs = [PCB(pid=i, arrival_time=i, burst_time=3) for i in range(1, 4)]
        fcfs_schedule(procs)
        for p in procs:
            self.assertEqual(p.state, TERMINATED)
            self.assertEqual(p.remaining_time, 0)


class TestRoundRobin(unittest.TestCase):

    def test_no_negative_remaining_time(self):
        procs = [
            PCB(pid=1, arrival_time=0, burst_time=5),
            PCB(pid=2, arrival_time=1, burst_time=7),
        ]
        round_robin_schedule(procs, time_quantum=3)
        for p in procs:
            self.assertGreaterEqual(p.remaining_time, 0)

    def test_all_processes_eventually_terminate(self):
        procs = [
            PCB(pid=1, arrival_time=0, burst_time=5),
            PCB(pid=2, arrival_time=1, burst_time=3),
            PCB(pid=3, arrival_time=2, burst_time=8),
        ]
        round_robin_schedule(procs, time_quantum=2)
        for p in procs:
            self.assertEqual(p.state, TERMINATED)

    def test_total_execution_time_equals_total_burst(self):
        # Round Robin'de toplam ÇALIŞMA süresi (execution_log'daki tüm
        # dilimlerin toplamı), idle zamanları hariç, toplam burst'e eşit
        # olmalı (CPU başka bir şeyle "kaybolmuyor").
        procs = [
            PCB(pid=1, arrival_time=0, burst_time=5),
            PCB(pid=2, arrival_time=0, burst_time=3),
        ]
        log = round_robin_schedule(procs, time_quantum=2)
        total_run = sum(end - start for _, start, end in log)
        self.assertEqual(total_run, 8)  # 5 + 3


class TestMLFQ(unittest.TestCase):

    def test_all_processes_terminate(self):
        procs = [
            PCB(pid=1, arrival_time=0, burst_time=10),
            PCB(pid=2, arrival_time=1, burst_time=4),
            PCB(pid=3, arrival_time=2, burst_time=20),
        ]
        mlfq = MLFQ(quantums=(4, 8, 16))
        mlfq.run(procs)
        for p in procs:
            self.assertEqual(p.state, TERMINATED)
            self.assertEqual(p.remaining_time, 0)

    def test_short_job_finishes_before_long_job(self):
        # MLFQ'nun amacı kısa işlere öncelik vermek - kısa iş (burst=4)
        # uzun işten (burst=20) ÖNCE bitmeli.
        short = PCB(pid=1, arrival_time=0, burst_time=4)
        long = PCB(pid=2, arrival_time=0, burst_time=20)
        mlfq = MLFQ(quantums=(4, 8, 16))
        mlfq.run([short, long])
        self.assertLess(short.completion_time, long.completion_time)


if __name__ == "__main__":
    unittest.main(verbosity=2)
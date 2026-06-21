"""
Test - Process Management
----------------------------
Hocanın görmek isteyeceği senaryolar:
  1. Process yaratma -> başlangıç state'i NEW mı?
  2. Tüm state geçişleri sırasıyla doğru çalışıyor mu?
  3. Geçersiz bir state geçişi (örn. TERMINATED'i tekrar dispatch etmek)
     gerçekten hata fırlatıyor mu?
  4. Process terminate edilince completion_time doluyor mu?
"""

import unittest
from process.process_manager import ProcessManager, InvalidStateTransition
from process.pcb import NEW, READY, RUNNING, WAITING, TERMINATED


class TestProcessManagement(unittest.TestCase):

    def setUp(self):
        # Her test METODUNDAN ÖNCE çağrılır - testler birbirini
        # etkilemesin diye her testte TEMİZ bir ProcessManager kullanıyoruz.
        self.pm = ProcessManager()

    def test_create_process_starts_as_new(self):
        p = self.pm.create_process(burst_time=5)
        self.assertEqual(p.state, NEW)
        self.assertEqual(p.burst_time, 5)
        self.assertEqual(p.remaining_time, 5)

    def test_full_lifecycle_transitions(self):
        p = self.pm.create_process(burst_time=5)
        self.pm.admit(p.pid)
        self.assertEqual(p.state, READY)

        self.pm.dispatch(p.pid)
        self.assertEqual(p.state, RUNNING)

        self.pm.block(p.pid)
        self.assertEqual(p.state, WAITING)

        self.pm.wakeup(p.pid)
        self.assertEqual(p.state, READY)

        self.pm.dispatch(p.pid)
        self.pm.terminate(p.pid)
        self.assertEqual(p.state, TERMINATED)
        self.assertIsNotNone(p.completion_time)

    def test_invalid_transition_raises(self):
        p = self.pm.create_process(burst_time=5)
        # NEW durumundaki bir process direkt dispatch edilemez
        # (önce admit edilmeli) -> hata bekleniyor.
        with self.assertRaises(InvalidStateTransition):
            self.pm.dispatch(p.pid)

    def test_terminated_process_cannot_be_reused(self):
        p = self.pm.create_process(burst_time=5)
        self.pm.admit(p.pid)
        self.pm.dispatch(p.pid)
        self.pm.terminate(p.pid)
        with self.assertRaises(InvalidStateTransition):
            self.pm.dispatch(p.pid)
        with self.assertRaises(InvalidStateTransition):
            self.pm.terminate(p.pid)

    def test_multiple_processes_independent(self):
        p1 = self.pm.create_process(burst_time=5)
        p2 = self.pm.create_process(burst_time=3)
        self.pm.admit(p1.pid)
        # p2 hâlâ NEW olmalı, p1'i admit etmek p2'yi etkilememeli.
        self.assertEqual(p2.state, NEW)
        self.assertEqual(p1.state, READY)


if __name__ == "__main__":
    unittest.main(verbosity=2)
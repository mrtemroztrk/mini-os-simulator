"""
Test - Page Replacement (Modül 7: FIFO ve LRU)
---------------------------------------------------
Senaryolar:
  1. FIFO: sayfa zaten frame'deyse HIT, değilse FAULT
  2. FIFO: frame dolunca en ESKİ sayfa çıkarılıyor mu?
  3. LRU: en son kullanılmayan sayfa çıkarılıyor mu?
  4. Karşılaştırma: aynı referans dizisinde FIFO vs LRU page fault sayıları
  5. Belady's anomaly kontrolü: FIFO'da daha fazla frame -> daha fazla fault
     olabilir (3 frame vs 4 frame karşılaştırması, klasik referans dizisi)
"""

import unittest
from replacement.fifo import FIFOReplacement, run_reference_string as run_fifo
from replacement.lru import LRUReplacement, run_reference_string as run_lru


class TestFIFOReplacement(unittest.TestCase):

    def test_hit_when_page_in_frames(self):
        """Sayfa zaten frame'deyse -> HIT olmalı."""
        sim = FIFOReplacement(num_frames=3)
        sim.access(1)  # FAULT (1 yeni ekleniyor)
        event = sim.access(1)  # HIT (zaten var)
        self.assertEqual(event, "HIT")

    def test_fault_when_page_not_in_frames(self):
        """Sayfa frame'de yoksa -> FAULT olmalı."""
        sim = FIFOReplacement(num_frames=3)
        event = sim.access(1)
        self.assertEqual(event, "FAULT")

    def test_fifo_evicts_oldest(self):
        """Frame'ler dolunca en ESKİ eklenen çıkarılmalı."""
        sim = FIFOReplacement(num_frames=3)
        sim.access(1)  # frames: [1]
        sim.access(2)  # frames: [1, 2]
        sim.access(3)  # frames: [1, 2, 3] -- dolu
        sim.access(4)  # FAULT -> 1 çıkar, frames: [2, 3, 4]
        # 1 artık yok -> erişim FAULT vermeli
        event = sim.access(1)  # FAULT -> 2 çıkar, frames: [3, 4, 1]
        self.assertEqual(event, "FAULT")
        # 3 hâlâ orada olmalı
        event = sim.access(3)
        self.assertEqual(event, "HIT")

    def test_page_fault_count(self):
        """Klasik referans dizisi ile page fault sayısı kontrolü."""
        ref = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        sim = run_fifo(ref, num_frames=3)
        # 3 frame'lik FIFO ile bu dizide 9 page fault olur (klasik sonuç)
        self.assertEqual(sim.page_faults, 9)

    def test_total_hits_plus_faults_equals_accesses(self):
        """Toplam hit + fault = toplam erişim sayısı."""
        ref = [1, 2, 3, 1, 2, 3]
        sim = run_fifo(ref, num_frames=3)
        self.assertEqual(sim.hits + sim.page_faults, len(ref))


class TestLRUReplacement(unittest.TestCase):

    def test_hit_moves_page_to_recent(self):
        """HIT olan sayfa 'en güncel' konuma taşınmalı, yani LRU
        sırasında en sona gitmeli."""
        sim = LRUReplacement(num_frames=3)
        sim.access(1)
        sim.access(2)
        sim.access(3)
        # Şimdi 1'e tekrar eriş -> HIT, 1 en güncel olacak.
        sim.access(1)  # HIT
        # Şimdi yeni sayfa 4 gelirse, en LRU olan 2 çıkmalı (1 değil).
        sim.access(4)  # FAULT -> 2 çıkar
        event = sim.access(2)  # 2 artık yok -> FAULT
        self.assertEqual(event, "FAULT")
        event = sim.access(1)  # 1 hâlâ var -> HIT
        self.assertEqual(event, "HIT")

    def test_page_fault_count(self):
        """Klasik referans dizisi ile LRU page fault sayısı."""
        ref = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        sim = run_lru(ref, num_frames=3)
        # 3 frame'lik LRU ile bu dizide 10 page fault olur
        self.assertEqual(sim.page_faults, 10)

    def test_lru_vs_fifo_same_reference_string(self):
        """Aynı referans dizisini iki algoritma ile çalıştırıp
        page fault sayılarının beklenen değerlerle eşleştiğini doğrula."""
        ref = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        fifo_sim = run_fifo(ref, num_frames=3)
        lru_sim = run_lru(ref, num_frames=3)
        # Bu özel dizide FIFO (9) < LRU (10) -- Belady's anomaly benzeri
        # durum değil ama FIFO her zaman daha iyi sonuç vermez.
        self.assertEqual(fifo_sim.page_faults, 9)
        self.assertEqual(lru_sim.page_faults, 10)


class TestBeladyAnomaly(unittest.TestCase):
    """Belady's Anomaly: FIFO'da DAHA FAZLA frame -> DAHA FAZLA page fault
    olabilen paradoks. Klasik OS dersi örneği."""

    def test_belady_anomaly_with_fifo(self):
        ref = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        sim_3 = run_fifo(ref, num_frames=3)
        sim_4 = run_fifo(ref, num_frames=4)
        # 3 frame -> 9 fault, 4 frame -> 10 fault
        # Normalde daha fazla frame = daha az fault beklenir ama
        # FIFO'da TAM TERSİ olabiliyor -- Belady's Anomaly!
        self.assertEqual(sim_3.page_faults, 9)
        self.assertEqual(sim_4.page_faults, 10)
        # Daha fazla frame'le daha FAZLA fault -> anomaly!
        self.assertGreater(sim_4.page_faults, sim_3.page_faults)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""
Test - Memory Management (Modül 3-6)
----------------------------------------
Senaryolar:
  1. Address translation: doğru formül uygulanıyor mu, limit aşımı
     gerçekten hata veriyor mu?
  2. Segmentation: birden fazla segment doğru çevriliyor mu?
  3. Paging: VA -> (page, offset) ayrımı doğru mu, page fault çalışıyor mu?
  4. TLB: ilk erişim MISS, tekrar erişim HIT olmalı; hit ratio doğru
     hesaplanıyor mu?
"""

import unittest
from memory.address_translation import translate, SegmentationFault
from memory.segmentation import SegmentTable
from memory.paging import PageTable, PageFault
from memory.tlb import TLB, translate_with_tlb


class TestAddressTranslation(unittest.TestCase):

    def test_correct_formula(self):
        pa = translate(50, base_register=1000, limit=200)
        self.assertEqual(pa, 1050)

    def test_limit_exceeded_raises(self):
        with self.assertRaises(SegmentationFault):
            translate(250, base_register=1000, limit=200)

    def test_negative_address_raises(self):
        with self.assertRaises(SegmentationFault):
            translate(-1, base_register=1000, limit=200)


class TestSegmentation(unittest.TestCase):

    def setUp(self):
        self.table = SegmentTable()
        self.table.add_segment("code", base=0, limit=500)
        self.table.add_segment("data", base=500, limit=300)

    def test_multiple_segments_translate_independently(self):
        self.assertEqual(self.table.translate("code", 120), 120)
        self.assertEqual(self.table.translate("data", 50), 550)

    def test_offset_exceeding_limit_raises(self):
        with self.assertRaises(SegmentationFault):
            self.table.translate("data", 350)

    def test_unknown_segment_raises(self):
        with self.assertRaises(SegmentationFault):
            self.table.translate("stack", 10)


class TestPaging(unittest.TestCase):

    def setUp(self):
        self.pt = PageTable(page_size=16)
        self.pt.map_page(0, 5)
        self.pt.map_page(1, 2)

    def test_page_and_offset_split(self):
        # VA=20 -> page=1 (20//16=1), offset=4 (20%16=4)
        # frame=2 -> PA = 2*16+4 = 36
        pa = self.pt.translate(20)
        self.assertEqual(pa, 36)

    def test_page_fault_on_unmapped_page(self):
        with self.assertRaises(PageFault):
            self.pt.translate(50)  # page 3, map edilmemiş


class TestTLB(unittest.TestCase):

    def setUp(self):
        self.pt = PageTable(page_size=16)
        self.pt.map_page(0, 5)
        self.pt.map_page(1, 2)
        self.tlb = TLB(capacity=4)

    def test_first_access_is_miss_second_is_hit(self):
        before_miss = self.tlb.miss_count
        translate_with_tlb(0, self.tlb, self.pt)   # ilk erişim -> MISS
        self.assertEqual(self.tlb.miss_count, before_miss + 1)

        before_hit = self.tlb.hit_count
        translate_with_tlb(0, self.tlb, self.pt)   # aynı sayfa -> HIT
        self.assertEqual(self.tlb.hit_count, before_hit + 1)

    def test_hit_ratio_calculation(self):
        translate_with_tlb(0, self.tlb, self.pt)   # MISS
        translate_with_tlb(0, self.tlb, self.pt)   # HIT
        translate_with_tlb(0, self.tlb, self.pt)   # HIT
        # 2 hit, 1 miss -> hit_ratio = 2/3
        self.assertAlmostEqual(self.tlb.hit_ratio(), 2 / 3)

    def test_capacity_eviction_fifo(self):
        small_tlb = TLB(capacity=1)
        translate_with_tlb(0, small_tlb, self.pt)   # page0 eklenir
        translate_with_tlb(20, small_tlb, self.pt)  # page1 eklenir, page0 atılır
        # page0 artık TLB'de olmamalı -> tekrar erişim MISS vermeli.
        before_miss = small_tlb.miss_count
        translate_with_tlb(0, small_tlb, self.pt)
        self.assertEqual(small_tlb.miss_count, before_miss + 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
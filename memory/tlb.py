"""
TLB - Translation Lookaside Buffer
-------------------------------------
Page table RAM'de durur, ona her erişim bir bellek erişimi demektir
(yavaş). TLB, son kullanılan page->frame eşlemelerini CPU'ya çok yakın,
çok hızlı bir cache'te tutar.

Akış (gerçek donanımın yaptığı şey):
  1. Önce TLB'ye bak.
     - Sayfa TLB'de varsa -> TLB HIT, frame'i direkt al (hızlı).
     - Sayfa TLB'de yoksa -> TLB MISS, page table'a bak (yavaş),
       sonucu TLB'ye ekle (gelecekte HIT olsun diye).
  2. Bu yüzden aynı sayfaya TEKRAR TEKRAR erişim genelde hızlanır
     (zamansal yerellik / temporal locality).

Bizim TLB'miz basit bir sabit boyutlu cache: dolunca FIFO mantığıyla
en eski girdiyi atıyoruz (gerçek donanımlarda farklı politikalar da var
ama FIFO en anlaşılır olanı).
"""

from collections import OrderedDict


class TLB:
    def __init__(self, capacity=4):
        self.capacity = capacity
        # OrderedDict kullanıyoruz çünkü "en eski eklenen" bilgisini
        # sırayla tutmak için ideal - FIFO çıkarma kolaylaşıyor.
        self.entries = OrderedDict()
        self.hit_count = 0
        self.miss_count = 0

    def lookup(self, page_number):
        if page_number in self.entries:
            self.hit_count += 1
            return self.entries[page_number]
        self.miss_count += 1
        return None

    def insert(self, page_number, frame_number):
        if page_number in self.entries:
            return  # zaten var, tekrar eklemeye gerek yok
        if len(self.entries) >= self.capacity:
            # Kapasite dolu -> en eski (ilk eklenen) girdiyi at (FIFO).
            oldest_page, _ = self.entries.popitem(last=False)
            print(f"    (TLB dolu, en eski girdi atıldı: page {oldest_page})")
        self.entries[page_number] = frame_number

    def hit_ratio(self):
        total = self.hit_count + self.miss_count
        if total == 0:
            return 0.0
        return self.hit_count / total


def translate_with_tlb(virtual_address, tlb, page_table):
    """Page table çevirisini TLB üzerinden yapar.
    Önce TLB'ye bakar, MISS olursa page_table'a düşer."""
    page_number = virtual_address // page_table.page_size
    offset = virtual_address % page_table.page_size

    frame_number = tlb.lookup(page_number)
    if frame_number is not None:
        print(f"  VA={virtual_address} -> page={page_number} : TLB HIT (frame={frame_number})")
    else:
        print(f"  VA={virtual_address} -> page={page_number} : TLB MISS, page table'a bakılıyor...")
        frame_number = page_table.table[page_number]  # burada gerçek PageFault da olabilir
        tlb.insert(page_number, frame_number)
        print(f"    Page table'dan bulundu (frame={frame_number}), TLB'ye eklendi.")

    physical_address = frame_number * page_table.page_size + offset
    print(f"  -> PA = {physical_address}")
    return physical_address


if __name__ == "__main__":
    from memory.paging import PageTable

    pt = PageTable(page_size=16)
    pt.map_page(0, 5)
    pt.map_page(1, 2)
    pt.map_page(2, 9)

    tlb = TLB(capacity=2)

    # Aynı sayfalara tekrar tekrar erişim simülasyonu:
    # page 0, page 1, page 0 (tekrar - HIT bekleniyor), page 2, page 0 (tekrar)
    accesses = [0, 20, 5, 35, 2]  # VA'lar: page0,page1,page0,page2,page0

    for va in accesses:
        translate_with_tlb(va, tlb, pt)

    print(f"\nTLB Hit Ratio: {tlb.hit_ratio():.2%} "
          f"(hit={tlb.hit_count}, miss={tlb.miss_count})")
"""
Segmentation
------------
address_translation.py'daki "base + limit" mantığının ÇOĞALTILMIŞ hali.
Tek bir process artık tek bir base/limit'e değil, birden fazla MANTIKSAL
parçaya (segment) sahip: code, data, stack gibi. Her segmentin kendi
base ve limit'i vardır.

Mantıksal adres artık iki parçadan oluşur: (segment_id, offset).
Gerçek donanımda bu genelde adresin yüksek bitleri segment numarasını,
düşük bitleri offset'i tutar - biz basitleştirip ayrı ayrı parametre
olarak alıyoruz.
"""

from memory.address_translation import SegmentationFault


class Segment:
    def __init__(self, segment_id, base, limit):
        self.segment_id = segment_id
        self.base = base
        self.limit = limit

    def __repr__(self):
        return f"Segment({self.segment_id}, base={self.base}, limit={self.limit})"


class SegmentTable:
    def __init__(self):
        self.segments = {}  # segment_id -> Segment

    def add_segment(self, segment_id, base, limit):
        self.segments[segment_id] = Segment(segment_id, base, limit)

    def translate(self, segment_id, offset):
        if segment_id not in self.segments:
            raise SegmentationFault(f"segment_id={segment_id} tanımlı değil")

        seg = self.segments[segment_id]
        print(f"  Segment[{segment_id}] (base={seg.base}, limit={seg.limit}), "
              f"offset={offset}")

        if offset < 0 or offset >= seg.limit:
            print(f"  -> HATA: offset={offset}, limit={seg.limit} dışında")
            raise SegmentationFault(
                f"offset={offset}, segment limit={seg.limit}")

        physical_address = seg.base + offset
        print(f"  -> PA = base({seg.base}) + offset({offset}) = {physical_address}")
        return physical_address


if __name__ == "__main__":
    table = SegmentTable()
    table.add_segment("code", base=0, limit=500)
    table.add_segment("data", base=500, limit=300)
    table.add_segment("stack", base=800, limit=200)

    print("Code segment, offset=120:")
    table.translate("code", 120)

    print("\nData segment, offset=50:")
    table.translate("data", 50)

    print("\nStack segment, limit aşımı denemesi (offset=250):")
    try:
        table.translate("stack", 250)
    except SegmentationFault as e:
        print("  Hata yakalandı (doğru davranış):", e)
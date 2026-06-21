"""
Address Translation
---------------------
İşletim sistemi her process'e kendi sanal adres alanını (virtual
address space) verir. Process'in ürettiği adresler (VA) gerçek RAM
adresleri (PA) değildir; MMU (Memory Management Unit) bunları çevirir.

En basit model: "base + limit" (taban-sınır) modeli.
  - base_register: bu process'in fiziksel bellekte nereden başladığı.
  - limit: process'e ayrılan alanın büyüklüğü (kaç byte/adres kullanabilir).

Çeviri formülü:
  physical_address = base_register + virtual_address
  (virtual_address >= limit ise process kendi alanının dışına taşmış
   demektir -> "segmentation fault" / erişim hatası.)
"""


class SegmentationFault(Exception):
    """Process kendi adres alanının dışına çıkmaya çalışırsa fırlatılır."""
    pass


def translate(virtual_address, base_register, limit):
    """Tek bir VA'yı PA'ya çevirir, adım adım print eder."""
    print(f"  VA={virtual_address}  (base={base_register}, limit={limit})")

    if virtual_address < 0 or virtual_address >= limit:
        print(f"  -> HATA: VA={virtual_address}, limit={limit} dışında "
              f"(0 <= VA < limit olmalı)")
        raise SegmentationFault(
            f"virtual_address={virtual_address}, limit={limit}")

    physical_address = base_register + virtual_address
    print(f"  -> PA = base({base_register}) + VA({virtual_address}) "
          f"= {physical_address}")
    return physical_address


if __name__ == "__main__":
    print("Process A için base=1000, limit=200")
    for va in [0, 50, 199]:
        translate(va, base_register=1000, limit=200)

    print("\nLimit aşımı denemesi:")
    try:
        translate(250, base_register=1000, limit=200)
    except SegmentationFault as e:
        print("  Hata yakalandı (doğru davranış):", e)
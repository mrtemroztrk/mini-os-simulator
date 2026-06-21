"""
RAID 0 ve RAID 1
------------------
RAID, birden fazla diski tek bir mantıksal birim gibi kullanma
yöntemidir. Biz iki temel türü simüle ediyoruz:

RAID 0 (Striping / Şeritleme):
  - Veri, disklere SIRAYLA dağıtılır (round-robin).
  - Avantaj: paralel okuma/yazma sayesinde HIZ artar.
  - Dezavantaj: FAULT TOLERANCE yoktur. Disklerden biri bozulursa,
    o diske dağıtılmış TÜM bloklar kaybolur -> veri kurtarılamaz.

RAID 1 (Mirroring / Aynalama):
  - Veri, TÜM disklere AYNI şekilde kopyalanır.
  - Avantaj: bir disk bozulsa bile diğerinden okunabilir
    (FAULT TOLERANCE vardır).
  - Dezavantaj: depolama maliyeti N kat artar (N=disk sayısı), kullanılan
    ham depolamanın yarısı (2 disklik mirror'da) "boşa" gider.
"""


class Disk:
    def __init__(self, disk_id):
        self.disk_id = disk_id
        self.blocks = []      # bu diske yazılmış veri blokları
        self.is_failed = False

    def write(self, block):
        self.blocks.append(block)

    def read(self):
        if self.is_failed:
            raise IOError(f"Disk {self.disk_id} arızalı - okunamaz!")
        return self.blocks

    def fail(self):
        self.is_failed = True


def raid0_write(data_blocks, num_disks):
    """Striping: veriyi disklere round-robin dağıtır."""
    disks = [Disk(i) for i in range(num_disks)]
    for i, block in enumerate(data_blocks):
        disk_index = i % num_disks
        disks[disk_index].write(block)
    return disks


def raid0_read_all(disks):
    """Tüm disklerden veriyi sırayla birleştirip okur.
    Bir disk arızalıysa o diske ait TÜM bloklar kaybolur."""
    num_disks = len(disks)
    # En uzun diskin uzunluğuna göre kaç "round" olduğunu buluyoruz.
    max_len = max(len(d.blocks) for d in disks) if disks else 0
    result = []
    for round_i in range(max_len):
        for disk in disks:
            if disk.is_failed:
                result.append(None)  # bu blok kayıp
                continue
            if round_i < len(disk.blocks):
                result.append(disk.blocks[round_i])
    return result


def raid1_write(data_blocks, num_disks=2):
    """Mirroring: aynı veri TÜM disklere kopyalanır."""
    disks = [Disk(i) for i in range(num_disks)]
    for block in data_blocks:
        for disk in disks:
            disk.write(block)
    return disks


def raid1_read(disks):
    """Çalışan (arızalı olmayan) İLK diskten okur - mirror'ın amacı bu:
    bir disk arızalansa bile diğerinden aynı veri okunabilir."""
    for disk in disks:
        if not disk.is_failed:
            return disk.read()
    raise IOError("Tüm diskler arızalı - veri kurtarılamaz!")


if __name__ == "__main__":
    data = ["B0", "B1", "B2", "B3", "B4", "B5"]

    print("=== RAID 0 (Striping) ===")
    raid0_disks = raid0_write(data, num_disks=3)
    for d in raid0_disks:
        print(f"  Disk {d.disk_id}: {d.blocks}")
    print(f"  Tüm veri okunabiliyor: {raid0_read_all(raid0_disks)}")

    print("\n  Disk 1 arızalandı, tekrar okuma deneniyor:")
    raid0_disks[1].fail()
    result = raid0_read_all(raid0_disks)
    print(f"  Okunan veri: {result}")
    print(f"  -> Disk 1'e dağıtılmış bloklar KAYBOLDU (None görünenler).")
    print(f"  -> SONUÇ: RAID 0'da fault tolerance YOKTUR.")

    print("\n=== RAID 1 (Mirroring) ===")
    raid1_disks = raid1_write(data, num_disks=2)
    for d in raid1_disks:
        print(f"  Disk {d.disk_id}: {d.blocks} "
              f"(depolama kullanımı: {len(d.blocks)} blok)")

    print(f"\n  Disk 0 arızalandı, Disk 1'den okuma deneniyor:")
    raid1_disks[0].fail()
    result = raid1_read(raid1_disks)
    print(f"  Okunan veri: {result}")
    print(f"  -> SONUÇ: RAID 1'de fault tolerance VARDIR, "
          f"ama {len(raid1_disks)}x depolama maliyeti var.")

    print("\n=== KARŞILAŞTIRMA TABLOSU ===")
    total_data = len(data)
    print(f"{'':<25}{'RAID 0':<15}{'RAID 1':<15}")
    print(f"{'Kullanılan toplam blok':<25}"
          f"{total_data:<15}{total_data * 2:<15}")
    print(f"{'Fault tolerance':<25}{'YOK':<15}{'VAR':<15}")
    print(f"{'Hız (paralellik)':<25}{'YÜKSEK':<15}{'ORTA':<15}")
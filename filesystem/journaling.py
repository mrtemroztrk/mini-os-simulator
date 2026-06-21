"""
Crash Consistency - Journaling
---------------------------------
Problem: dosya sistemi üzerinde bir işlem (örn. dosya oluşturma) BİRDEN
FAZLA adımda yapılıyorsa (metadata güncelle + veri yaz + dizin güncelle),
işlem YARIDA kesilirse (elektrik kesilmesi, çökme) dosya sistemi
TUTARSIZ bir halde kalabilir.

Çözüm - Journaling (Write-Ahead Logging mantığı):
  1. İşlemi yapmadan ÖNCE, "ne yapacağımı" bir journal'a (log) yazarım
     ve durumunu PENDING (beklemede) olarak işaretlerim.
  2. İşlemi gerçekten uygularım (dosya sistemine yazarım).
  3. İşlem TAMAMLANINCA journal kaydını COMMITTED yaparım (veya silerim).

  Eğer adım 2 sırasında sistem çökerse: journal'da PENDING kalan bir
  kayıt görürüz. Sistem yeniden açıldığında (recover() çağrıldığında),
  bu PENDING kayıtları bulup YA TAMAMLARIZ YA DA GERİ ALIRIZ (rollback).
  Böylece dosya sistemi her zaman TUTARLI bir duruma döner.

Biz burada basitlik için "rollback" stratejisini uyguluyoruz: PENDING
kalan işlem, tamamlanmamış sayılır ve etkisi geri alınır/iptal edilir.
"""

import copy


class JournalEntry:
    def __init__(self, entry_id, operation, details):
        self.entry_id = entry_id
        self.operation = operation      # örn. "CREATE_FILE"
        self.details = details          # örn. {"path": "...", "content": "..."}
        self.status = "PENDING"         # PENDING -> COMMITTED

    def __repr__(self):
        return f"JournalEntry(#{self.entry_id}, {self.operation}, {self.status})"


class Journal:
    def __init__(self):
        self.log = []
        self._next_id = 1

    def begin(self, operation, details):
        """İşlemi yapmadan ÖNCE journal'a PENDING olarak kaydeder."""
        entry = JournalEntry(self._next_id, operation, details)
        self._next_id += 1
        self.log.append(entry)
        print(f"  [JOURNAL] BEGIN  -> {entry}")
        return entry

    def commit(self, entry):
        """İşlem TAMAMLANINCA journal kaydını COMMITTED yapar."""
        entry.status = "COMMITTED"
        print(f"  [JOURNAL] COMMIT -> {entry}")

    def pending_entries(self):
        return [e for e in self.log if e.status == "PENDING"]


class JournaledFileSystem:
    """fs_core.FileSystem'i journaling ile sarmalayan (wrap eden) katman.
    Her yazma işlemi önce journal'a düşer, sonra gerçek dosya sistemine
    uygulanır."""

    def __init__(self, filesystem):
        self.fs = filesystem
        self.journal = Journal()

    def create_file_journaled(self, path, content="", simulate_crash=False):
        entry = self.journal.begin("CREATE_FILE", {"path": path, "content": content})

        if simulate_crash:
            # Sistem işlemi gerçek dosya sistemine uygulamadan ÖNCE
            # "çöküyor" - journal'da bu kayıt PENDING kalır.
            print("  [CRASH SİMÜLASYONU] Sistem işlemi tamamlamadan çöktü! "
                  "(commit çağrılmadı)")
            return entry

        # Gerçek işlem uygulanır.
        self.fs.create_file(path, content=content)
        self.journal.commit(entry)
        return entry

    def recover(self):
        """Sistem yeniden başladığında çağrılır. PENDING kalan işlemleri
        bulur ve GERİ ALIR (rollback) - çünkü tamamlandığından emin
        olamayız, güvenli taraf rollback'tir."""
        pending = self.journal.pending_entries()

        if not pending:
            print("  [RECOVERY] Tutarsız işlem bulunamadı, dosya sistemi temiz.")
            return []

        print(f"  [RECOVERY] {len(pending)} adet tamamlanmamış işlem bulundu:")
        rolled_back = []
        for entry in pending:
            print(f"    -> Geri alınıyor: {entry}")
            if entry.operation == "CREATE_FILE":
                path = entry.details["path"]
                try:
                    # Dosya gerçekten oluşmuş mu kontrol et - eğer crash
                    # gerçek yazmadan ÖNCE olduysa, dosya hiç yok demektir,
                    # silmeye çalışmaya gerek yok ama emin olmak için deniyoruz.
                    self.fs.delete(path)
                    print(f"       '{path}' dosya sisteminden temizlendi.")
                except Exception:
                    print(f"       '{path}' zaten dosya sisteminde yoktu "
                          f"(crash, gerçek yazmadan önce olmuş).")
            entry.status = "ROLLED_BACK"
            rolled_back.append(entry)

        print("  [RECOVERY] Dosya sistemi tutarlı duruma getirildi.")
        return rolled_back


if __name__ == "__main__":
    from filesystem.fs_core import FileSystem

    fs = FileSystem()
    fs.create_directory("/data")

    jfs = JournaledFileSystem(fs)

    print("=== Normal (başarılı) işlem ===")
    jfs.create_file_journaled("/data/report.txt", content="rapor içeriği")
    print("\nDosya sistemi durumu:")
    fs.print_tree()

    print("\n=== Çökme simülasyonu (işlem yarıda kesiliyor) ===")
    jfs.create_file_journaled("/data/incomplete.txt", content="bitmemis veri",
                               simulate_crash=True)

    print("\nÇökme ANINDA journal durumu:")
    for entry in jfs.journal.log:
        print(" ", entry)

    print("\n=== Sistem yeniden başlatılıyor, recover() çağrılıyor ===")
    jfs.recover()

    print("\nRecovery SONRASI journal durumu:")
    for entry in jfs.journal.log:
        print(" ", entry)

    print("\nRecovery sonrası dosya sistemi (incomplete.txt OLMAMALI):")
    fs.print_tree()
"""
Memory Visualizer
--------------------
Bu dosya başlı başına yeni bir algoritma DEĞİL - Module 3,5,6,7'de
yazdığımız (address translation, paging, TLB, page replacement)
parçaları BİR ARADA, fiziksel belleği bir IZGARA (grid) gibi ekrana
çizerek göstermek için yazıldı. Amaç: hocaya "bellek yönetimi arka
planda böyle dönüyor" derken elle tutulur bir görsel sunmak.

Senaryo:
  - Fiziksel bellekte sabit sayıda FRAME var (örn. 8 frame).
  - Birden fazla process'in sanal adresleri sırayla erişilir.
  - Her erişimde: TLB'ye bakılır, yoksa page table'a bakılır, sayfa
    bellekte yoksa (page fault) FIFO replacement ile bir sayfa
    çıkarılıp yeni sayfa yüklenir.
  - Her adımda bellek durumunu satır satır ekrana basıyoruz, böylece
    "şu an hangi frame'de hangi process'in hangi sayfası var" görünüyor.
"""

import time
from collections import deque
from memory.tlb import TLB


class PhysicalMemory:
    """Fiziksel belleği frame'ler halinde tutan ve ekrana çizen sınıf."""

    def __init__(self, num_frames):
        self.num_frames = num_frames
        # frame_number -> (pid, page_number) ya da None (boş frame)
        self.frames = [None] * num_frames
        # FIFO replacement için: hangi frame ne zaman dolduruldu sırası.
        self.fill_order = deque()

    def find_free_frame(self):
        for i, content in enumerate(self.frames):
            if content is None:
                return i
        return None

    def load(self, pid, page_number):
        """Bir (pid, page) çiftini belleğe yükler. Bellek doluysa
        FIFO mantığıyla en eski yüklenen frame'i boşaltıp onun yerine
        koyar. Döner: kullanılan frame_number ve (varsa) çıkarılan
        (pid, page) bilgisi."""
        free = self.find_free_frame()
        if free is not None:
            self.frames[free] = (pid, page_number)
            self.fill_order.append(free)
            return free, None

        # Bellek dolu -> en eski yüklenen frame'i çıkar (FIFO).
        victim_frame = self.fill_order.popleft()
        evicted = self.frames[victim_frame]
        self.frames[victim_frame] = (pid, page_number)
        self.fill_order.append(victim_frame)
        return victim_frame, evicted

    def find_frame_of(self, pid, page_number):
        for i, content in enumerate(self.frames):
            if content == (pid, page_number):
                return i
        return None

    def render(self):
        """Belleği bir ızgara (grid) olarak ekrana basar."""
        lines = []
        lines.append("  +" + "--------+" * self.num_frames)
        header = "  |"
        content_line = "  |"
        for i, content in enumerate(self.frames):
            header += f" F{i:<6}|"
            if content is None:
                content_line += f" {'.':<7}|"
            else:
                pid, page = content
                content_line += f" P{pid}-pg{page:<2}|"
        lines.append(header)
        lines.append(content_line)
        lines.append("  +" + "--------+" * self.num_frames)
        return "\n".join(lines)


def run_memory_simulation(access_sequence, num_frames=4, tlb_capacity=2, delay=0.0):
    """access_sequence: [(pid, page_number), ...] - hangi process'in
    hangi sayfaya hangi sırayla eriştiği.

    Her adımda: TLB kontrolü -> page table kontrolü -> gerekirse
    fiziksel belleğe yükleme (FIFO replacement ile) -> ekrana çizim.
    """
    physical_memory = PhysicalMemory(num_frames)
    # Her process'in kendi TLB'si OLABİLİR ama basitlik için TÜM
    # process'ler arasında PAYLAŞILAN tek bir TLB kullanıyoruz - bu,
    # gerçek donanımdaki "TLB context switch'te temizlenir" detayını
    # basitleştiriyor (raporunda bu basitleştirmeyi not edebilirsin).
    tlb = TLB(capacity=tlb_capacity)

    page_faults = 0
    tlb_hits = 0

    print(f"Fiziksel bellek: {num_frames} frame, TLB kapasitesi: {tlb_capacity}\n")

    for step, (pid, page) in enumerate(access_sequence, start=1):
        print(f"--- Adım {step}: Process {pid}, sayfa {page} erişimi ---")

        # 1) TLB kontrolü - key olarak (pid, page) kullanıyoruz ki
        # farklı process'lerin aynı numaralı sayfaları karışmasın.
        tlb_key = f"{pid}:{page}"
        frame = tlb.lookup(tlb_key)

        if frame is not None and physical_memory.frames[frame] == (pid, page):
            print(f"  TLB HIT -> frame {frame}")
            tlb_hits += 1
        else:
            # TLB miss - belleği tara (gerçek OS'te page table'a bakılır,
            # biz page table'ı physical_memory üzerinden simüle ediyoruz).
            print("  TLB MISS -> bellek (page table) kontrol ediliyor")
            existing_frame = physical_memory.find_frame_of(pid, page)

            if existing_frame is not None:
                print(f"  Sayfa zaten bellekte -> frame {existing_frame}")
                frame = existing_frame
            else:
                print("  PAGE FAULT! Sayfa bellekte yok, yükleniyor...")
                page_faults += 1
                frame, evicted = physical_memory.load(pid, page)
                if evicted:
                    ev_pid, ev_page = evicted
                    print(f"  Bellek doluydu -> P{ev_pid}-sayfa{ev_page} "
                          f"çıkarıldı (FIFO), yerine P{pid}-sayfa{page} geldi "
                          f"(frame {frame})")
                else:
                    print(f"  Boş frame bulundu -> frame {frame}")

            tlb.insert(tlb_key, frame)

        print(physical_memory.render())
        print()
        if delay:
            time.sleep(delay)

    print("=== SİMÜLASYON ÖZETİ ===")
    print(f"Toplam erişim     : {len(access_sequence)}")
    print(f"TLB hit           : {tlb_hits}")
    print(f"Page fault        : {page_faults}")
    print(f"TLB hit ratio     : {tlb_hits/len(access_sequence):.2%}")
    return {"tlb_hits": tlb_hits, "page_faults": page_faults}


if __name__ == "__main__":
    # Senaryo: 2 process var. P1 sayfa 0,1,2'ye; P2 sayfa 0,1'e erişiyor.
    # 4 frame'lik küçük bir bellek olduğu için replacement görülecek.
    access_sequence = [
        (1, 0), (1, 0),    # aynı sayfaya HEMEN tekrar erişim -> TLB HIT bekleniyor
        (1, 1), (2, 0), (1, 2),
        (2, 1), (1, 0),
        (2, 2), (1, 1),
    ]

    run_memory_simulation(access_sequence, num_frames=4, tlb_capacity=2)
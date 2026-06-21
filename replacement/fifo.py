"""
FIFO Page Replacement
-----------------------
Bellekte sabit sayıda frame var (örn. 3). Bir process bu frame
sayısından daha fazla sayfaya erişmeye çalışırsa, bir sayfa çıkarılıp
yerine yeni sayfa getirilmelidir (page replacement).

FIFO mantığı: hangi sayfa frame'lere EN ÖNCE girdiyse, frame doluyken
yeni bir sayfa gerektiğinde ÇIKARILACAK olan odur ("ilk giren ilk çıkar").
Bu sayfa son zamanda kullanılmış olsa bile önemi yok - sadece "ne zaman
girdi" önemli.
"""

from collections import deque


class FIFOReplacement:
    def __init__(self, num_frames):
        self.num_frames = num_frames
        self.frames = deque()  # en eski en başta (soldan girer, soldan çıkar)
        self.frame_set = set()  # O(1) "sayfa frame'de var mı" kontrolü için
        self.page_faults = 0
        self.hits = 0
        self.history = []  # her adımda frame durumunun kopyası (gösterim için)

    def access(self, page_number):
        if page_number in self.frame_set:
            self.hits += 1
            event = "HIT"
        else:
            self.page_faults += 1
            event = "FAULT"
            if len(self.frames) >= self.num_frames:
                # Frame'ler dolu -> en eskisini (FIFO'nun başını) çıkar.
                evicted = self.frames.popleft()
                self.frame_set.remove(evicted)
            self.frames.append(page_number)
            self.frame_set.add(page_number)

        self.history.append((page_number, event, list(self.frames)))
        return event


def run_reference_string(reference_string, num_frames):
    sim = FIFOReplacement(num_frames)
    for page in reference_string:
        sim.access(page)
    return sim


if __name__ == "__main__":
    reference_string = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    sim = run_reference_string(reference_string, num_frames=3)

    print(f"Reference string: {reference_string}")
    print(f"Frame sayısı: 3\n")
    for page, event, frames in sim.history:
        print(f"  erişim={page:<3} -> {event:<5}  frames={frames}")

    print(f"\nToplam page fault: {sim.page_faults}")
    print(f"Toplam hit       : {sim.hits}")
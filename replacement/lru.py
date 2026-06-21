"""
LRU - Least Recently Used
----------------------------
FIFO'nun zayıf noktası: bir sayfa sık kullanılsa da, sadece "eski"
olduğu için atılabilir. LRU bunu düzeltir: çıkarılacak sayfa,
EN UZUN SÜRE kullanılmamış olandır (en son kullanım zamanına göre).

Uygulama tekniği: Python'un OrderedDict'i ile, her erişimde o sayfayı
sözlüğün SONUNA taşıyoruz (move_to_end). Böylece sözlüğün başı her
zaman "en uzun süredir dokunulmamış" sayfa olur - frame dolunca
popitem(last=False) ile başı (en LRU olanı) atarız.
"""

from collections import OrderedDict


class LRUReplacement:
    def __init__(self, num_frames):
        self.num_frames = num_frames
        # OrderedDict: key=page_number, value=None (sadece sıralama için
        # kullanıyoruz, gerçek bir değere ihtiyacımız yok).
        self.frames = OrderedDict()
        self.page_faults = 0
        self.hits = 0
        self.history = []

    def access(self, page_number):
        if page_number in self.frames:
            self.hits += 1
            event = "HIT"
            # Az önce kullanıldı -> en güncel konuma (sona) taşı.
            self.frames.move_to_end(page_number)
        else:
            self.page_faults += 1
            event = "FAULT"
            if len(self.frames) >= self.num_frames:
                # En başta duran = en uzun süre kullanılmayan -> at.
                evicted_page, _ = self.frames.popitem(last=False)
            self.frames[page_number] = None

        self.history.append((page_number, event, list(self.frames.keys())))
        return event


def run_reference_string(reference_string, num_frames):
    sim = LRUReplacement(num_frames)
    for page in reference_string:
        sim.access(page)
    return sim


if __name__ == "__main__":
    from replacement.fifo import run_reference_string as run_fifo

    reference_string = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]

    print(f"Reference string: {reference_string}")
    print("Frame sayısı: 3\n")

    print("--- LRU ---")
    lru_sim = run_reference_string(reference_string, num_frames=3)
    for page, event, frames in lru_sim.history:
        print(f"  erişim={page:<3} -> {event:<5}  frames={frames}")
    print(f"LRU toplam page fault: {lru_sim.page_faults}\n")

    print("--- FIFO (karşılaştırma için) ---")
    fifo_sim = run_fifo(reference_string, num_frames=3)
    for page, event, frames in fifo_sim.history:
        print(f"  erişim={page:<3} -> {event:<5}  frames={frames}")
    print(f"FIFO toplam page fault: {fifo_sim.page_faults}")

    print("\n=== KARŞILAŞTIRMA ===")
    print(f"FIFO page fault sayısı: {fifo_sim.page_faults}")
    print(f"LRU  page fault sayısı: {lru_sim.page_faults}")
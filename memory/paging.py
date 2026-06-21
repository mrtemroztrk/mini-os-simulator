"""
Paging
-------
Segmentation'daki problem: segmentler değişken boyutlu olduğu için
bellekte "dış parçalanma" (external fragmentation) oluşur. Paging bu
sorunu, belleği SABİT boyutlu eşit parçalara (page/frame) bölerek çözer.

Kavramlar:
  - Sanal bellek "page" (sayfa) denen sabit boyutlu parçalara bölünür.
  - Fiziksel bellek "frame" denen AYNI boyutlu parçalara bölünür.
  - Page Table: hangi sayfa (page_number) hangi çerçevede (frame_number)
    duruyor bilgisini tutar.

Adres çevirme formülü:
  page_number = virtual_address // page_size
  offset      = virtual_address %  page_size
  frame_number = page_table[page_number]      <- burada PAGE FAULT olabilir
  physical_address = frame_number * page_size + offset
"""


class PageFault(Exception):
    """Page table'da olmayan bir sayfaya erişilmeye çalışıldığında fırlatılır."""
    pass


class PageTable:
    def __init__(self, page_size):
        self.page_size = page_size
        self.table = {}  # page_number -> frame_number

    def map_page(self, page_number, frame_number):
        """Bir sayfayı bir çerçeveye eşler (gerçek OS'te bu, sayfa ilk
        kez belleğe yüklendiğinde yapılır)."""
        self.table[page_number] = frame_number

    def translate(self, virtual_address):
        page_number = virtual_address // self.page_size
        offset = virtual_address % self.page_size

        print(f"  VA={virtual_address}  -> page_number={page_number}, "
              f"offset={offset} (page_size={self.page_size})")

        if page_number not in self.table:
            print(f"  -> PAGE FAULT: page {page_number} bellekte yok!")
            raise PageFault(f"page_number={page_number} page table'da yok")

        frame_number = self.table[page_number]
        physical_address = frame_number * self.page_size + offset
        print(f"  -> frame={frame_number}, PA = frame*page_size + offset "
              f"= {frame_number}*{self.page_size}+{offset} = {physical_address}")
        return physical_address


if __name__ == "__main__":
    # page_size=16: her sayfa 16 adreslik yer kaplıyor (küçük tutuyoruz
    # ki elle hesaplayıp doğrulayabilesin).
    pt = PageTable(page_size=16)
    pt.map_page(0, 5)   # page 0 -> frame 5
    pt.map_page(1, 2)   # page 1 -> frame 2
    pt.map_page(2, 9)   # page 2 -> frame 9

    print("VA=20 çevirisi (page 1, offset 4):")
    pt.translate(20)

    print("\nVA=35 çevirisi (page 2, offset 3):")
    pt.translate(35)

    print("\nVA=50 -> page 3, page table'da YOK (page fault bekleniyor):")
    try:
        pt.translate(50)
    except PageFault as e:
        print("  Hata yakalandı (doğru davranış):", e)
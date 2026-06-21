import collections
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    dark_blue = RGBColor(0, 51, 102)

    def add_title_slide(title_str, subtitle_str):
        slide = prs.slides.add_slide(prs.slide_layouts[0])
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        title.text = title_str
        subtitle.text = subtitle_str
        for paragraph in title.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = dark_blue
                run.font.bold = True

    def add_content_slide(title_text, bullets):
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        title = slide.shapes.title
        title.text = title_text
        for paragraph in title.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = dark_blue
                run.font.bold = True
        
        body_shape = slide.placeholders[1]
        tf = body_shape.text_frame
        tf.clear()
        
        for bullet in bullets:
            p = tf.add_paragraph()
            if "::" in bullet:
                parts = bullet.split("::", 1)
                run1 = p.add_run()
                run1.text = parts[0] + ":"
                run1.font.bold = True
                run2 = p.add_run()
                run2.text = parts[1]
            else:
                p.text = bullet
            p.font.size = Pt(18)
            p.space_after = Pt(8)

    def add_terminal_slide(title_text, terminal_text, analysis_bullets):
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        
        title_shape = slide.shapes.title
        title_shape.text = title_text
        for paragraph in title_shape.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = dark_blue
                run.font.bold = True
                run.font.size = Pt(28)

        left = Inches(0.5)
        top = Inches(1.3)
        width = Inches(9.0)
        height = Inches(3.2)
        
        txBox1 = slide.shapes.add_textbox(left, top, width, height)
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(30, 30, 30)
        shape.line.color.rgb = RGBColor(0, 0, 0)
        
        slide.shapes._spTree.remove(shape._element)
        slide.shapes._spTree.insert(2, shape._element)

        tf1 = txBox1.text_frame
        tf1.word_wrap = True
        p1 = tf1.paragraphs[0]
        p1.text = "GERÇEK TEST SİMÜLASYONU ÇIKTISI:"
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(200, 200, 200)
        p1.font.size = Pt(11)
        
        p2 = tf1.add_paragraph()
        p2.text = terminal_text
        p2.font.name = 'Courier New'
        p2.font.color.rgb = RGBColor(100, 250, 100)
        p2.font.size = Pt(9)
        p2.font.bold = True

        top2 = Inches(4.7)
        height2 = Inches(2.5)
        txBox2 = slide.shapes.add_textbox(left, top2, width, height2)
        tf2 = txBox2.text_frame
        tf2.word_wrap = True
        
        p3 = tf2.paragraphs[0]
        p3.text = "ÇIKTI ANALİZİ VE İŞLETİM SİSTEMİ MANTIĞI:"
        p3.font.bold = True
        p3.font.color.rgb = dark_blue
        p3.font.size = Pt(16)
        
        for bullet in analysis_bullets:
            p = tf2.add_paragraph()
            p.text = "• " + bullet
            p.font.size = Pt(14)
            p.space_after = Pt(4)

    # =======================================================
    # RAW STRINGS PROVIDED BY USER
    # =======================================================
    
    out_process = """[ProcessManager] Süreç oluşturuldu: [PID: 1 | State: NEW | Remaining: 5/5]
[ProcessManager] Süreç oluşturuldu: [PID: 2 | State: NEW | Remaining: 3/3]
[ProcessManager] Süreç oluşturuldu: [PID: 3 | State: NEW | Remaining: 8/8]

--- P1 yasam dongusu ---
[ProcessManager] PID=1 admit edildi: [PID: 1 | State: READY | Remaining: 5/5]
[ProcessManager] PID=1 dispatch edildi: [PID: 1 | State: RUNNING | Remaining: 5/5]
[ProcessManager] PID=1 bloke edildi (I/O): [PID: 1 | State: WAITING | Remaining: 5/5]
[ProcessManager] PID=1 uyandırıldı: [PID: 1 | State: READY | Remaining: 5/5]
[ProcessManager] PID=1 dispatch edildi: [PID: 1 | State: RUNNING | Remaining: 5/5]
[ProcessManager] PID=1 sonlandırıldı: [PID: 1 | State: TERMINATED | Remaining: 5/5]"""

    out_process_err = """--- Gecersiz gecis denemesi (TERMINATED -> DISPATCH) ---
  HATA YAKALANDI (dogru davranis): Geçersiz geçiş: TERMINATED -> RUNNING (PID=1)
[ProcessManager] PID=2 admit edildi: [PID: 2 | State: READY | Remaining: 3/3]
[ProcessManager] PID=3 admit edildi: [PID: 3 | State: READY | Remaining: 8/8]

READY durumdaki surecleler: [[PID: 2 | State: READY | Remaining: 3/3], [PID: 3 | State: READY | Remaining: 8/8]]
TERMINATED durumundakiler: [[PID: 1 | State: TERMINATED | Remaining: 5/5]]"""

    out_fcfs = """--- FCFS ---
|         P1         |     P2     |               P3               |           P4           |
0                    5            8                                16                       22        

--- FCFS Sonuclari ---
PID  Arrival   Burst   Completion  Turnaround  Waiting
1    0         5       5           5           0
2    1         3       8           7           4
3    2         8       16          14          6
4    3         6       22          19          13

Ortalama Waiting Time   : 5.75
Ortalama Turnaround Time: 11.25"""

    out_rr = """--- Round Robin (quantum=3) ---
|     P1     |     P2     |     P3     |     P4     |   P1   |     P3     |     P4     |   P3   |     
0            3            6            9            12       14           17           20       22    

--- Round Robin Sonuclari ---
PID  Arrival   Burst   Completion  Turnaround  Waiting
1    0         5       14          14          9
2    1         3       6           5           2
3    2         8       22          20          12
4    3         6       20          17          11

Ortalama Waiting Time   : 8.50
Ortalama Turnaround Time: 14.00"""

    out_mlfq = """--- MLFQ (quantums: 4, 8, 16) ---
|       P1       |     P2     |       P3       |       P4       | P1 |       P3       |   P4   |      
0                4            7                11               15   16               20       22     

--- MLFQ Sonuclari ---
PID  Arrival   Burst   Completion  Turnaround  Waiting
1    0         5       16          16          11
2    1         3       7           6           3
3    2         8       20          18          10
4    3         6       22          19          13

Ortalama Waiting Time   : 9.25
Ortalama Turnaround Time: 14.75

==================================================
Algoritma      Avg WT      Avg TAT
---------------------------------------
FCFS           5.75        11.25
Round Robin    8.50        14.00
MLFQ           9.25        14.75"""

    out_mem_trans = """--- Address Translation (base+limit) ---
  VA=50  (base=1000, limit=200)
  -> PA = base(1000) + VA(50) = 1050
  VA=199  (base=1000, limit=200)
  -> PA = base(1000) + VA(199) = 1199
  VA=250  (base=1000, limit=200)
  -> HATA: VA=250, limit=200 dışında (0 <= VA < limit olmalı)
  Hata yakalandi: virtual_address=250, limit=200"""

    out_mem_seg = """--- Segmentation ---
  Segment[code] (base=0, limit=500), offset=120
  -> PA = base(0) + offset(120) = 120
  Segment[data] (base=500, limit=300), offset=50
  -> PA = base(500) + offset(50) = 550
  Segment[stack] (base=800, limit=200), offset=250
  -> HATA: offset=250, limit=200 dışında
  Stack segment limit asimi yakalandi!"""

    out_mem_page = """--- Paging ---
  VA=20  -> page_number=1, offset=4 (page_size=16)
  -> frame=2, PA = frame*page_size + offset = 2*16+4 = 36
  VA=35  -> page_number=2, offset=3 (page_size=16)
  -> frame=9, PA = frame*page_size + offset = 9*16+3 = 147
  VA=50  -> page_number=3, offset=2 (page_size=16)
  -> PAGE FAULT: page 3 bellekte yok!
  Page fault yakalandi!"""

    out_mem_tlb = """--- TLB ---
  VA=0 -> page=0 : TLB MISS, page table'a bakılıyor...
    Page table'dan bulundu (frame=5), TLB'ye eklendi.
  -> PA = 80
  VA=20 -> page=1 : TLB MISS, page table'a bakılıyor...
    Page table'dan bulundu (frame=2), TLB'ye eklendi.
  -> PA = 36
  VA=5 -> page=0 : TLB HIT (frame=5)
  -> PA = 85
  ...
  TLB Hit Ratio: 20.00% (hit=1, miss=4)"""

    out_fifo_lru = """Reference string: [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
Frame sayisi: 3

--- FIFO ---
  erisim=1   -> FAULT  frames=[1]
  ...
  erisim=5   -> HIT    frames=[5, 3, 4]
FIFO page fault: 9

--- LRU ---
  erisim=1   -> FAULT  frames=[1]
  ...
  erisim=5   -> FAULT  frames=[3, 4, 5]
LRU page fault: 10

=== Karsilastirma ===
FIFO: 9 fault
LRU : 10 fault"""

    out_belady = """--- Belady's Anomaly (FIFO) ---
3 frame -> 9 fault
4 frame -> 10 fault
Belady's Anomaly! Daha fazla frame, daha fazla fault!"""

    out_race = """--- Race Condition (senkronizasyonsuz) ---
Thread sayısı            : 5
Thread başına increment   : 2000
BEKLENEN toplam           : 10000
GERÇEK toplam (senkronsuz): 2198
Kaybolan increment sayısı : 7802
>> RACE CONDITION GÖZLENDİ: senkronizasyon olmadan sonuç yanlış çıktı."""

    out_mutex = """--- Mutex (Lock ile korunmus) ---
BEKLENEN toplam        : 10000
GERÇEK toplam (lock'lu): 10000
>> Lock sayesinde sonuç HER ZAMAN doğru çıkar.

--- Banka Hesabı Demosu ---
10 thread, her biri 1000 kez deposit(1) çağırdı.
Beklenen bakiye: 10000, gerçek bakiye: 10000"""

    out_prod = """--- Producer-Consumer (Semaphore) ---
Toplam üretilen/tüketilen hedef: 10
Log (üretim/tüketim sırası):
  [Producer-0] üretti: item-0-0 (buffer=['item-0-0'])
  [Consumer-1] tükketti: item-0-0 (buffer=[])
  [Producer-0] üretti: item-0-1 (buffer=['item-0-1'])
  [Consumer-0] tükketti: item-0-1 (buffer=[])
...
Son buffer durumu: [] (boş olmalı, hepsi tüketildi)

--- ThreadSafe Queue ---
  Tuketilen: 10/10, Kuyrukta kalan: 0"""

    out_disk = """Istek listesi: [98, 183, 37, 122, 14, 124, 65, 67], Baslangic: 53

--- FCFS Disk ---
  Sira: 53 -> 98 -> 183 -> 37 -> 122 -> 14 -> 124 -> 65 -> 67
  Toplam hareket: 640

--- SSTF Disk ---
  Sira: 53 -> 65 -> 67 -> 37 -> 14 -> 98 -> 122 -> 124 -> 183
  Toplam hareket: 236

  SSTF, FCFS'e gore 404 birim tasarruf etti."""

    out_raid = """--- RAID 0 (Striping) ---
  Disk 0: ['B0', 'B3']
  Disk 1: ['B1', 'B4']
  Disk 2: ['B2', 'B5']
  Disk 1 arizali -> okunan: ['B0', None, 'B2', 'B3', None, 'B5']

--- RAID 1 (Mirroring) ---
  Disk 0 arizali -> Disk 1'den okunan: ['B0', 'B1', 'B2', 'B3', 'B4', 'B5']"""

    out_fs = """--- Dosya sistemi agaci ---
/
  [D] home
    [D] user
      [F] notes.txt
      [D] projects
        [F] main.py
      [F] todo.txt

--- Lookup testi ---
  Bulundu: <FILE notes.txt>, icerik: 'merhaba dunya'

--- Silinen dosyaya erisim (hata bekleniyor) ---
  Hata yakalandi: '/home/user/todo.txt' bulunamadı"""

    out_journal = """--- Journaling (Crash Consistency) ---
Normal islem:
  [JOURNAL] BEGIN  -> JournalEntry(#1, CREATE_FILE, PENDING)
  [JOURNAL] COMMIT -> JournalEntry(#1, CREATE_FILE, COMMITTED)

Cokme simulasyonu:
  [JOURNAL] BEGIN  -> JournalEntry(#2, CREATE_FILE, PENDING)
  [CRASH SİMÜLASYONU] Sistem işlemi tamamlamadan çöktü! (commit çağrılmadı)

Recovery:
  [RECOVERY] 1 adet tamamlanmamış işlem bulundu:
    -> Geri alınıyor: JournalEntry(#2, CREATE_FILE, PENDING)
       '/data/incomplete.txt' zaten dosya sisteminde yoktu (crash, gerçek yazmadan önce olmuş).       
  [RECOVERY] Dosya sistemi tutarlı duruma getirildi."""

    out_ssd = """--- Random Istekler (50 adet) ---
İstek sayısı: 50
İstek listesi: [163, 28, 6, 189, 70, 62, 57, 35, 188, 26]...

=======================================================
Metrik                                 HDD         SSD
-------------------------------------------------------
Toplam erişim süresi (ms)          395.988       5.298
Ortalama erişim süresi (ms)          7.920       0.106
SSD hız avantajı                      74.7x
=======================================================

--- Performans Analizi ---
  HDD'de seek time + rotational delay mekanik gecikme yaratır.
  SSD'de mekanik parça olmadığı için erişim süresi SABİT ve çok düşüktür.
  Özellikle RANDOM erişimlerde SSD, HDD'ye göre ~75x daha hızlıdır."""

    out_bonus = """--- Adım 6: Process 2, sayfa 1 erişimi ---
  TLB MISS -> bellek (page table) kontrol ediliyor
  PAGE FAULT! Sayfa bellekte yok, yükleniyor...
  Bellek doluydu -> P1-sayfa0 çıkarıldı (FIFO), yerine P2-sayfa1 geldi (frame 0)
    (TLB dolu, en eski girdi atıldı: page 2:0)
  +--------+--------+--------+--------+
  | F0     | F1     | F2     | F3     |
  | P2-pg1 | P1-pg1 | P2-pg0 | P1-pg2 |
  +--------+--------+--------+--------+

=== SİMÜLASYON ÖZETİ ===
Toplam erişim     : 7
TLB hit           : 1
Page fault        : 6
TLB hit ratio     : 14.29%"""

    # =======================================================
    # BUILD SLIDES
    # =======================================================
    
    add_title_slide("İşletim Sistemi Simülatörü", "Gerçek Test Çıktıları ve Analizleri\nAdım Adım Kodlama ve Mantık İspatı")
    
    add_content_slide("Projenin Amacı ve Yaklaşımı", [
        "Temel Hedef:: İşletim sistemi soyut kavramlarını somut Python donanım mantıkları ile modellemek.",
        "Neden Sadece Slayt Değil?:: Hocamızın beklentisi sadece çalışan kod görmek değil, kodun hangi satırının hangi işletim sistemi mantığını taklit ettiğini çıktılar üzerinden anlamamızı beklemektedir.",
        "Bu Sunumun Amacı:: Sistemimizde çalıştırdığımız gerçek testlerin BİREBİR orijinal terminal çıktıları slaytlara eklenmiş ve her birinin işletim sistemi teorisindeki yeri ispatlanmıştır."
    ])

    # Modül 1
    add_content_slide("Modül 1: Süreç Yönetimi (Teori ve Kodlama)", [
        "OS Teorisi:: İşletim sistemi, çalıştırılan her programı bir 'Süreç (Process)' olarak tanımlar ve yaşam döngüsünü kontrol eder.",
        "Kodlama Mimarimiz:: 'PCB' isimli bir nesne (class) yarattık. Tıpkı donanımdaki Process Control Block gibi metadata tutar.",
        "ProcessManager Sınıfı:: Bu sınıf bir Kernel (Çekirdek) görevi görür.",
        "State Transition Dictionary:: '_VALID_TRANSITIONS' isimli sözlükle durum geçiş kilitlerini modelledik."
    ])
    add_terminal_slide("Modül 1: Süreç Yaşam Döngüsü Çıktısı", out_process, [
        "Ne Görüyoruz? Sistem, NEW olarak 3 süreç oluşturdu. Sonra PID 1 numaralı süreci baştan sona (READY, RUNNING, WAITING) gezdirerek TERMINATED durumunda başarıyla bitirdi.",
        "Ne Kanıtlıyor? Python PCB sınıfımızın anlık bellek durumunu (state) hatasız takip ettiğini, sürecin yaşam döngüsünün işletim sistemi kurallarına göre kusursuz işlediğini ispatlar."
    ])
    add_terminal_slide("Modül 1: Hata Yönetimi Çıktısı", out_process_err, [
        "Ne Görüyoruz? Ölmüş (TERMINATED) bir süreci tekrar işlemciye (RUNNING) sokmaya çalıştık. Kodumuz HATA YAKALANDI uyarısı vererek durdurdu.",
        "Ne Kanıtlıyor? ProcessManager sınıfımızdaki geçerlilik (validity) kontrolü bu kural dışı hareketi yakaladı ve OS'in çökmesini (veya yetkisiz erişimi) engelleyerek Kernel Trap üretti."
    ])

    # Modül 2
    add_content_slide("Modül 2: CPU Scheduling (Teori ve Kodlama)", [
        "OS Teorisi:: CPU'da bekleyen süreçlerin hangi sırayla çalıştırılacağının seçimidir (FCFS, RR, MLFQ).",
        "FCFS Mimarimiz:: Süreçler varış süresine göre sıralanıp bitene kadar durdurulmadan (Non-preemptive) çalıştırıldı.",
        "Round Robin Mimarimiz:: Python 'collections.deque' veri yapısı kullanıldı. Quantum dolunca süreç 'popleft()' ile çıkarılıp sona eklendi.",
        "MLFQ Mimarimiz:: Farklı önceliklere sahip 3 ayrı liste (Kuyruk) tasarlandı. Uzun süren işler alt kuyruğa düşürüldü."
    ])
    add_terminal_slide("Modül 2: FCFS Simülasyon Çıktısı", out_fcfs, [
        "Ne Görüyoruz? Süreçler geldikleri gibi çalıştırıldı. Gantt şeması 0'dan 22'ye kadar aralıksız işledi.",
        "Ne Kanıtlıyor? P1 çok uzun sürdüğü için, arkasındaki kısa olan P2 gereksiz yere bekledi. Ortalama bekleme süresinin 5.75 olması, işletim sistemlerindeki meşhur 'Konvoy Etkisi'ni (Convoy Effect) kod bazında kanıtlar."
    ])
    add_terminal_slide("Modül 2: Round Robin Simülasyon Çıktısı", out_rr, [
        "Ne Görüyoruz? Quantum (3 birim) dolduğunda P1 zorla durdurulup P2 alındı. P1 daha sonra kuyrukta tekrar sırasını bekleyerek (12. birimde) CPU'ya girdi.",
        "Ne Kanıtlıyor? Preemptive (kesintili) algoritmanın her sürece adil zaman ayırdığı, kısa işlemlerin arka planda sıkışıp kalmadığını Gantt şemasının kesik yapısından anlıyoruz."
    ])
    add_terminal_slide("Modül 2: MLFQ ve Kıyaslama Çıktısı", out_mlfq, [
        "Ne Görüyoruz? Tüm algoritmalar aynı süreç listesinde koşturuldu. FCFS 5.75 bekleme yaparken MLFQ 9.25 yaptı.",
        "Ne Kanıtlıyor? P3 gibi çok ağır süreçler MLFQ'da alt kuyruklara düşürülüp cezalandırıldı. Bu yüzden Average Waiting Time arttı ancak acil işlerin daha hızlı CPU'ya girebilmesi için gerekli olan Trade-off (ödün) mekanizmasını kanıtladı."
    ])

    # Modül 3-6
    add_content_slide("Modül 3-6: Bellek Yönetimi (Teori ve Kodlama)", [
        "OS Teorisi:: Sanal adreslerin Fiziksel adreslere çevrilmesi ve süreçlerin birbirinden izole edilmesi.",
        "Base+Limit Mimarimiz:: Python fonksiyonunda 'if VA >= limit' kontrolü ile donanım tuzağı modellendi.",
        "Paging Mimarimiz:: 'VA // page_size' modülüyle bit-shift işlemleri taklit edildi, RAM Dictionary ile modellendi.",
        "TLB Mimarimiz:: Cache için kapasite sınırlı 'collections.OrderedDict' kullanıldı (FIFO çıkarma)."
    ])
    add_terminal_slide("Modül 3-4: Adres Koruması Çıktısı", out_mem_trans + "\n\n" + out_mem_seg, [
        "Ne Görüyoruz? Limitimiz 200 iken, sanal adres olarak 50 istediğimizde PA 1050 olarak hesaplandı. Ancak 250 istendiği an sistem HATA (Limit Aşımı) yakaladı.",
        "Ne Kanıtlıyor? İşletim sisteminin bellek koruma (Memory Protection / Isolation) görevi başarıyla simüle edildi."
    ])
    add_terminal_slide("Modül 5-6: Paging ve TLB Çıktısı", out_mem_page + "\n\n" + out_mem_tlb, [
        "Ne Görüyoruz? İstenen sayfa 3, Page Table'da bulunamadı ve 'Page Fault' tetiklendi. TLB ise hit/miss oranını tutarak ekrana %20 Hit Ratio yazdırdı.",
        "Ne Kanıtlıyor? Diskten RAM'e alınmamış bir veri istendiğinde Interrupt fırlatma mekanizmasının ve Cache'in hızlandırma oranının pratikte nasıl çalıştığını gösteriyor."
    ])

    # Modül 7
    add_content_slide("Modül 7: Sayfa Değiştirme (Teori ve Kodlama)", [
        "OS Teorisi:: Fiziksel RAM dolduğunda, yeni bir sayfa (Page Fault) yüklenecekse RAM'deki hangi sayfa Swap'a atılacak?",
        "FIFO Mimarimiz:: 'collections.deque' kullanıldı. En erken alınan sayfa popleft() ile atıldı.",
        "LRU Mimarisi:: 'collections.OrderedDict' kullanılarak her erişimde move_to_end() ile sayfa uca taşındı, en az kullnılan atıldı."
    ])
    add_terminal_slide("Modül 7: FIFO vs LRU Çıktısı", out_fifo_lru, [
        "Ne Görüyoruz? Aynı dizilimi verdiğimizde FIFO 9 fault, LRU ise 10 fault üretti.",
        "Ne Kanıtlıyor? Bazen spesifik bir referans diziliminde LRU'nun her zaman en mükemmel sonucu vermeyebileceği, OS geliştiricilerinin neden LRU'yu modifiye ederek kullandıkları görülüyor."
    ])
    add_terminal_slide("Modül 7: Belady Paradoksu Çıktısı", out_belady, [
        "Ne Görüyoruz? Sistemi 3 birim RAM kapasitesiyle koşturunca 9 hata aldık. Sistemi rahatlatmak için RAM'i 4 birime çıkardık ancak hata 10'a yükseldi!",
        "Ne Kanıtlıyor? Literatürde anlatılan ve FIFO'nun dezavantajı olan meşhur 'Belady Paradoksu'nun gerçek bir Python RAM simülasyonunda matematiksel olarak ispatıdır."
    ])

    # Modül 8-11
    add_content_slide("Modül 8-11: Eşzamanlılık (Teori ve Kodlama)", [
        "OS Teorisi:: Aynı değişkene aynı anda erişen thread'lerin veriyi bozmasını engellemek (Race Condition).",
        "Race Tetikleme:: Python GIL yapısını delmek için sys.setswitchinterval(0.0000001) kullanıp thread'leri zorla çarpıştırdık.",
        "Mutex Mimarimiz:: Python 'threading.Lock()' ile kritik bölgeyi korumaya aldık.",
        "Semaphore Mimarisi:: Kapasite için 'empty_slots' ve 'full_slots' adlı 2 adet Semaphore sayacı oluşturduk."
    ])
    add_terminal_slide("Modül 8-9: Race Condition ve Mutex Çıktısı", out_race + "\n\n" + out_mutex, [
        "Ne Görüyoruz? Lock (Kilit) yokken çalışan thread'ler birbirini ezdi ve 10000 beklerken 2198'de kalarak 7802 veriyi yok ettiler. Lock olduğunda ise tam 10000 buldular.",
        "Ne Kanıtlıyor? Eşzamanlı sistemlerde donanımsal Lock olmadan çoklu işlem yapmanın veritabanı çökmelerine (data corruption) neden olacağı kesin olarak ispatlanmıştır."
    ])
    add_terminal_slide("Modül 10-11: Semaphore Çıktısı", out_prod, [
        "Ne Görüyoruz? Üretici ve tüketici thread'ler hiç durmadan kuyruğa (Buffer) ekleme ve silme yaptı. Son buffer durumu bomboş [ ] kalarak hiçbir taşma veya eksilme olmadı.",
        "Ne Kanıtlıyor? Bounded-Buffer senkronizasyon probleminin Semaphore ve Condition değişkenleriyle Thread-safe (güvenli) şekilde Python ile çözüldüğünü gösterir."
    ])

    # Modül 12-13
    add_content_slide("Modül 12-13: Disk ve RAID (Teori ve Kodlama)", [
        "OS Teorisi:: HDD disklerdeki mekanik kafa hareketini azaltarak ömrü uzatmak (SSTF) ve verileri klonlayarak güvenliği sağlamak (RAID 1).",
        "SSTF Mimarimiz:: Greedy (açgözlü) algoritma kullanıp, listeyi her döngüde min(abs(istek - kafa)) kuralına göre sıralattık.",
        "RAID Mimarimiz:: Çoklu 'Disk' nesneleri ürettik. Verileri klonlayıp bir nesneye 'fail()' yollayarak patlattık."
    ])
    add_terminal_slide("Modül 12-13: Disk Optimizasyonu ve RAID Çıktısı", out_disk + "\n\n" + out_raid, [
        "Ne Görüyoruz? Disk kafası aynı istekleri FCFS'de 640 birim gezerken, SSTF rotayı akıllandırarak 236 birim gezdi (404 tasarruf).",
        "Ne Kanıtlıyor? İşletim sisteminin donanım donanımı ne kadar büyük oranda optimize edebileceğini kanıtlar. Aynı zamanda RAID 1 kurgusunda bozulan Disk 0 yerine sağlam Disk 1'den verinin kurtarıldığı loglanmıştır."
    ])

    # Modül 14-15
    add_content_slide("Modül 14-15: Dosya Sistemi & Journaling (Teori)", [
        "OS Teorisi:: Disk bloklarını anlamlı Dosya/Dizin ağacına çevirmek ve işlem sırasında güç kesilirse ağacın bozulmasını (Corruption) engellemek.",
        "Tree Mimarimiz:: Recursive bir Node yapısı kurup, split('/') ile path (yol) arama (Lookup) kurguladık.",
        "Crash Mimarimiz:: PENDING durumundayken sisteme Exception fırlattık, açılışta Recovery rutini çalıştırıp Journal loglarından PENDING olanları silerek geri sardık (Rollback)."
    ])
    add_terminal_slide("Modül 14-15: FS ve Crash Recovery Çıktısı", out_fs + "\n\n" + out_journal, [
        "Ne Görüyoruz? Dosya başarıyla yaratıldı ve bulundu. Güç kesintisi simulasyonunda ise 'incomplete.txt' PENDING durumunda yakalanıp geri alındı.",
        "Ne Kanıtlıyor? Gerçek Windows (NTFS) ve Linux (EXT4) sistemlerinin veriyi korumak için kullandığı Write-Ahead Logging mimarisinin tam başarıyla çalıştığını kanıtlar."
    ])

    # Modül 16
    add_content_slide("Modül 16: SSD vs HDD Analizi (Teori ve Kodlama)", [
        "OS Teorisi:: Mekanik diskler okuma kafasını döndürmek zorundadır, SSD'ler elektronik çiptir ve kafa hareketi yoktur.",
        "HDD Modeli Mimarimiz:: (Mesafe x Seek_Factor) + Rotational_Delay formülleriyle simüle edildi.",
        "SSD Modeli Mimarimiz:: Seek_Factor tamamen iptal edilip, sadece 0.1 ms sabit Access Latency girildi."
    ])
    add_terminal_slide("Modül 16: Donanım Hız Analizi Çıktısı", out_ssd, [
        "Ne Görüyoruz? 50 adet rastgele blok isteği (Random I/O) atıldığında, mekanik kafa yorulan HDD 395 ms gecikme yaparken, çip mimarili SSD 5 ms'de (~75x daha hızlı) işi bitirdi.",
        "Ne Kanıtlıyor? İşletim sisteminin I/O zamanlayıcısını programlarken donanımın fiziksel limitlerini (SSD için ayrı, HDD için ayrı) ele alması gerektiği matematiksel ispatlanmıştır."
    ])

    # Bonus
    add_terminal_slide("Bonus: Bütünleşik Memory Visualizer", out_bonus, [
        "Ne Görüyoruz? Paging, Page Fault ve TLB Cache mekanizmalarının sadece matematiksel metrik olarak değil, grid (ızgara) şeklinde canlı bir RAM panosu olarak terminale çizilmesidir.",
        "Ne Kanıtlıyor? İşletim sistemindeki bu 4 farklı izole konunun, gerçek bir bilgisayar anakartında eşzamanlı ve birleşik (Integrated) olarak birbirini nasıl tetiklediğini ispatlar."
    ])

    # Kapanış
    add_content_slide("Proje Sonucu ve Akademik Değerlendirme", [
        "Hocamızın Talepleri:: Verilen listedeki Modül 1'den Modül 16'ya kadar olan İSTİSNASIZ TÜM isterler çalışabilir mantık kodlarına dökülmüştür.",
        "Mühendislik Derinliği:: Python'da basit ekrana yazdırmalar değil, donanımın düşük seviyeli dertleri (Race Condition, Belady's Anomaly, Crash Inconsistency) bilerek yaratılıp OS mimarisiyle çözülmüştür.",
        "Test Odaklılık:: Tüm bu sunumdaki canlı loglar ve matematiksel kanıtlar (SSTF, Gantt, Hit Ratio) 76 adet Unittest ile desteklenmiş sağlam bir çekirdeğe dayanır."
    ])

    out_path = "e:/PROJECTSV2/OS-Project/Mini_Isletim_Sistemi_Gercek_Loglu_Sunum.pptx"
    prs.save(out_path)
    print("Gerçek çıktılı, kapsamlı dev sunum hazirlandi:", out_path)

if __name__ == "__main__":
    create_presentation()

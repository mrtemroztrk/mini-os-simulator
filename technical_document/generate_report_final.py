import collections
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_shading(paragraph):
    """Add light gray shading to a paragraph to mimic a terminal background."""
    pPr = paragraph._element.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F0F0F0') # Light gray
    pPr.append(shd)

def create_report():
    doc = Document()
    
    # --- Title Page ---
    title = doc.add_heading('Mini İşletim Sistemi Simülatörü\nGerçek Loglu ve İspatlı Teknik Rapor', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph('\n')
    subtitle = doc.add_paragraph('Bu belge, yazılan kodların işletim sistemi donanım kısıtlamalarını modellediğini ispatlayan GERÇEK terminal test çıktılarını ve teknik analizlerini içermektedir.')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    def add_module_section(title_text, os_logic, terminal_text, analysis_bullets):
        doc.add_heading(title_text, level=1)
        
        # OS Logic
        doc.add_heading('1. İşletim Sistemi Teorisi ve Kodlama Mimarisi', level=2)
        for bullet in os_logic:
            p = doc.add_paragraph(bullet, style='List Bullet')
            
        # Terminal Output
        doc.add_heading('2. Gerçek Test Simülasyon Çıktısı', level=2)
        
        # Create a table to act as a container for the gray background to ensure it spans the width nicely
        table = doc.add_table(rows=1, cols=1)
        table.autofit = True
        cell = table.cell(0, 0)
        
        # Set cell background color to very dark gray
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), '1E1E1E') # Dark gray
        tcPr.append(shd)

        # Add the terminal text
        p = cell.paragraphs[0]
        run = p.add_run(terminal_text)
        run.font.name = 'Courier New'
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0, 255, 0) # Terminal green

        doc.add_paragraph('\n')
        
        # Output Analysis
        doc.add_heading('3. Çıktı Analizi ve Mantık İspatı', level=2)
        for bullet in analysis_bullets:
            doc.add_paragraph(bullet, style='List Bullet')
            
        doc.add_page_break()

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
[ProcessManager] PID=1 sonlandırıldı: [PID: 1 | State: TERMINATED | Remaining: 5/5]

--- Gecersiz gecis denemesi (TERMINATED -> DISPATCH) ---
  HATA YAKALANDI (dogru davranis): Geçersiz geçiş: TERMINATED -> RUNNING (PID=1)"""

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
Ortalama Turnaround Time: 14.75"""

    out_mem = """--- Address Translation (base+limit) ---
  VA=50  (base=1000, limit=200)
  -> PA = base(1000) + VA(50) = 1050
  VA=250  (base=1000, limit=200)
  -> HATA: VA=250, limit=200 dışında (0 <= VA < limit olmalı)
  Hata yakalandi: virtual_address=250, limit=200

--- Segmentation ---
  Segment[stack] (base=800, limit=200), offset=250
  -> HATA: offset=250, limit=200 dışında
  Stack segment limit asimi yakalandi!

--- Paging ---
  VA=50  -> page_number=3, offset=2 (page_size=16)
  -> PAGE FAULT: page 3 bellekte yok!
  Page fault yakalandi!

--- TLB ---
  VA=0 -> page=0 : TLB MISS, page table'a bakılıyor...
  VA=5 -> page=0 : TLB HIT (frame=5)
  TLB Hit Ratio: 20.00% (hit=1, miss=4)"""

    out_fifo_lru = """Reference string: [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
Frame sayisi: 3

=== Karsilastirma ===
FIFO: 9 fault
LRU : 10 fault

--- Belady's Anomaly (FIFO) ---
3 frame -> 9 fault
4 frame -> 10 fault
Belady's Anomaly! Daha fazla frame, daha fazla fault!"""

    out_concurrency = """--- Race Condition (senkronizasyonsuz) ---
Thread sayısı            : 5
BEKLENEN toplam           : 10000
GERÇEK toplam (senkronsuz): 2198
>> RACE CONDITION GÖZLENDİ: senkronizasyon olmadan sonuç yanlış çıktı.

--- Mutex (Lock ile korunmus) ---
BEKLENEN toplam        : 10000
GERÇEK toplam (lock'lu): 10000
>> Lock sayesinde sonuç HER ZAMAN doğru çıkar.

--- Producer-Consumer (Semaphore) ---
Toplam üretilen/tüketilen hedef: 10
  [Producer-0] üretti: item-0-0 (buffer=['item-0-0'])
  [Consumer-1] tükketti: item-0-0 (buffer=[])
Son buffer durumu: [] (boş olmalı, hepsi tüketildi)"""

    out_disk = """Istek listesi: [98, 183, 37, 122, 14, 124, 65, 67], Baslangic: 53

--- FCFS Disk ---
  Toplam hareket: 640

--- SSTF Disk ---
  Toplam hareket: 236
  SSTF, FCFS'e gore 404 birim tasarruf etti.

--- RAID 0 (Striping) ---
  Disk 1 arizali -> okunan: ['B0', None, 'B2', 'B3', None, 'B5']

--- RAID 1 (Mirroring) ---
  Disk 0 arizali -> Disk 1'den okunan: ['B0', 'B1', 'B2', 'B3', 'B4', 'B5']"""

    out_fs = """--- Journaling (Crash Consistency) ---
Normal islem:
  [JOURNAL] BEGIN  -> JournalEntry(#1, CREATE_FILE, PENDING)
  [JOURNAL] COMMIT -> JournalEntry(#1, CREATE_FILE, COMMITTED)

Cokme simulasyonu:
  [JOURNAL] BEGIN  -> JournalEntry(#2, CREATE_FILE, PENDING)
  [CRASH SİMÜLASYONU] Sistem işlemi tamamlamadan çöktü! (commit çağrılmadı)

Recovery:
  [RECOVERY] 1 adet tamamlanmamış işlem bulundu:
    -> Geri alınıyor: JournalEntry(#2, CREATE_FILE, PENDING)
       '/data/incomplete.txt' zaten dosya sisteminde yoktu.
  [RECOVERY] Dosya sistemi tutarlı duruma getirildi."""

    out_ssd = """İstek sayısı: 50 (Random Access)
=======================================================
Metrik                                 HDD         SSD
-------------------------------------------------------
Toplam erişim süresi (ms)          395.988       5.298
Ortalama erişim süresi (ms)          7.920       0.106
SSD hız avantajı                      74.7x
======================================================="""

    # --- Add Modules ---

    add_module_section(
        "Modül 1: Süreç Yönetimi (Process Management)",
        [
            "İşletim sistemi her çalışan programı PCB (Process Control Block) nesnesi olarak yönetir.",
            "Python'da 'ProcessManager' sınıfı Kernel görevi görmekte ve süreçleri '_VALID_TRANSITIONS' kural listesine göre ilerletmektedir."
        ],
        out_process,
        [
            "Görüldüğü üzere PID=1 başarıyla tüm durumları (READY, RUNNING, WAITING, TERMINATED) sırasıyla dolaşmıştır.",
            "Sistem TERMINATED olmuş bir süreci tekrar RUNNING yapmaya çalışınca 'Geçersiz geçiş' diyerek (Kernel Exception) OS çökmesini engellemiş ve bu mimariyi kanıtlamıştır."
        ]
    )

    add_module_section(
        "Modül 2: CPU Scheduling - FCFS Algoritması",
        [
            "FCFS (First Come First Serve) işlemciye ilk gelene tüm CPU'yu verir.",
            "Kodlamada Python'un standart 'list' yapısı kullanılmış ve sadece 'arrival_time' (varış süresi) özelliği baz alınarak işlemler art arda çalıştırılmıştır."
        ],
        out_fcfs,
        [
            "P1 numaralı ilk gelen süreç çok uzun olduğu için, Gantt şemasında görüldüğü gibi arkasındaki diğer süreçlerin bekleme sürelerini mahvetmiştir.",
            "Ortalama bekleme süresinin yüksek çıkması (5.75) meşhur 'Konvoy Etkisi' (Convoy Effect) paradoksunun matematiksel bir kanıtıdır."
        ]
    )

    add_module_section(
        "Modül 2: CPU Scheduling - Round Robin Algoritması",
        [
            "Round Robin her sürece eşit 'Quantum' süresi vererek adalet sağlar. Bitmeyen süreci CPU'dan koparır (Preemption).",
            "Python'da 'collections.deque' yapısı kullanılarak, quantumu dolan process popleft() ile alınıp tekrar kuyruğun arkasına append() edilmiştir."
        ],
        out_rr,
        [
            "Gantt şemasındaki kesik kesik P1, P3, P4 sıralaması, Preemption mantığının mükemmel işlediğini gösterir.",
            "FCFS'e kıyasla sistem hiçbir süreci aç (starve) bırakmamış ve adaletli CPU dağılımını başarmıştır."
        ]
    )

    add_module_section(
        "Modül 2: CPU Scheduling - MLFQ (Çok Seviyeli Kuyruk)",
        [
            "MLFQ, kısa işlemlere anında tepki verirken, CPU'yu işgal eden uzun süreçleri alt kuyruklara (Demotion) düşürür.",
            "Kodlamada farklı quantum değerlerine (4, 8, 16) sahip çoklu List yapısı kurulmuştur."
        ],
        out_mlfq,
        [
            "Sistem en ağır hesaplamaları Q2 (en alt) kuyruğuna hapsetmiş, bu sayede ortalama bekleme süresi diğerlerine göre (9.25) daha yüksek ama dengeli çıkmıştır.",
            "İşletim sistemlerinin 'Tepki süresi vs Toplam işlem süresi' dengesini kurmak için neden MLFQ kullandığının kanıtıdır."
        ]
    )

    add_module_section(
        "Modül 3-6: Bellek Yönetimi (Memory Management)",
        [
            "Süreçlerin bellekte birbirini ezmemesi için Base+Limit kurgusu yapılır. Sayfalama (Paging) ile RAM parçalara bölünür.",
            "Python kodumuzda 'if VA >= limit' denetimi ile sınır aşıldığında bilerek Exception fırlatılarak donanım Interrupt sistemi modellenmiştir."
        ],
        out_mem,
        [
            "Sanal adres (VA=250) limiti aştığı an sistem 'HATA' fırlatarak belleği korumuştur.",
            "Disk'te var olan ama RAM'de olmayan bir sayfa (Page 3) talep edildiğinde sistem 'PAGE FAULT' üreterek gerçek bir donanım kesmesini başarıyla taklit etmiştir."
        ]
    )

    add_module_section(
        "Modül 7: Sayfa Değiştirme ve Belady Paradoksu",
        [
            "FIFO ilk giren sayfayı bellekten atarken, LRU (collections.OrderedDict) en uzun süre kullanılmayanı bellekten atar.",
            "Belady's Anomaly, FIFO algoritmasında RAM artarsa performansın düşebileceğini söyleyen teorik bir paradokstur."
        ],
        out_fifo_lru,
        [
            "Test senaryomuzda FIFO 3 frame kapasite ile 9 hata (Fault) almıştır.",
            "Ancak bellek kapasitesini 4 frame'e çıkardığımızda hata sayısı azalacağına artarak 10'a çıkmıştır. Bu durum işletim sistemi literatüründeki Belady paradoksunun kod bazında bir ispatıdır."
        ]
    )

    add_module_section(
        "Modül 8-11: Eşzamanlılık (Concurrency & Synch)",
        [
            "Birden fazla Thread aynı anda çalışıp (sys.setswitchinterval(0.0000001) ile GIL kırılarak) ortak değişkenleri ezerse buna Race Condition denir.",
            "Çözüm olarak Python'un 'threading.Lock' ve 'threading.Semaphore' nesneleri ile kritik bölgeler güvenceye alınmıştır."
        ],
        out_concurrency,
        [
            "Loglar açıkça göstermektedir ki, Lock olmadan sayaç 2198'de kalmış ve 7802 veri çakışmadan dolayı yok olmuştur.",
            "Aynı süreç Lock (Mutex) ile çalıştırıldığında sonuç kusursuzca 10000 olmuştur. Semaphore sayesinde ise Producer/Consumer buffer'ı hiçbir zaman taşmamıştır."
        ]
    )

    add_module_section(
        "Modül 12-13: Disk Optimizasyonu ve RAID Sistemleri",
        [
            "Mekanik disk kafa hareketini (Seek Time) minimuma indirmek için SSTF açgözlü algoritması kullanılır.",
            "RAID 0 veri dağıtarak hız sağlar, RAID 1 veri kopyalayarak arıza güvenliği (Tolerance) sağlar."
        ],
        out_disk,
        [
            "Kafa hareketi FCFS sıradanlığında 640 birim dolaşırken, kodumuzdaki SSTF matematiği ile rotayı kısaltıp 236 birime düşürerek 404 birimlik devasa bir optimizasyon sağlamıştır.",
            "RAID 1 simülasyonunda Disk 0 çöktüğünde sistemin 'Disk 1'den okunan' diyerek şeffaf bir veri kurtarma işlemi yaptığı ispatlanmıştır."
        ]
    )

    add_module_section(
        "Modül 14-15: Dosya Sistemi & Journaling",
        [
            "Bir dosya yaratılırken donanım aniden kapanırsa tüm sistem ağacı (Tree) bozulur. OS bunu Write-Ahead Logging (Journaling) ile çözer.",
            "İşlemi yapmadan önce 'PENDING' durumuna alan kod, işlem biterse 'COMMITTED' yapar."
        ],
        out_fs,
        [
            "Çıktıda açıkça 'Sistem işlemi tamamlamadan çöktü!' satırı görünmektedir.",
            "Bunun ardından çalışan Recovery (Kurtarma) algoritması askıda kalan PENDING kaydını tespit etmiş, değişikliği iptal ederek (Rollback) işletim sisteminin bütünlüğünü korumuştur."
        ]
    )

    add_module_section(
        "Modül 16: SSD vs HDD Analizi",
        [
            "HDD dönen bir kafaya sahip olduğu için 'Seek Time' gecikmesi alır. SSD ise elektronik olduğu için mekanik gecikme 0 kabul edilir."
        ],
        out_ssd,
        [
            "Rastgele (Random I/O) 50 blok okuma işleminde HDD 395 milisaniye harcayarak sürünürken, SSD 5 milisaniyede işlemi tamamlamıştır.",
            "Bu durum I/O zamanlayıcısının rastgele erişimlerde mekanik gecikmeden dolayı nasıl tıkandığını ve OS'in SSD vs HDD farkındalığına sahip olması gerektiğini net olarak kanıtlar."
        ]
    )

    out_path = "e:/PROJECTSV2/OS-Project/technical_document/Mini_Isletim_Sistemi_Gercek_Loglu_Rapor.docx"
    doc.save(out_path)
    print("Gerçek loglu teknik rapor oluşturuldu:", out_path)

if __name__ == '__main__':
    create_report()

"""
Process Control Block (PCB)
-------------------------------
Her süreç (process) için işletim sisteminin tuttuğu temel veri yapısı.
Gerçek bir OS'te PCB, CPU register'larından bellek haritasına kadar çok
şey tutar; biz sadece scheduling ve state management için gereken
alanları modelliyoruz.

State sabitleri modül seviyesinde tanımlanmıştır - diğer modüller
bunları 'from process.pcb import RUNNING' şeklinde import edebilir.
"""

# ── State Sabitleri ──────────────────────────────────────────────────
# Modül seviyesinde tutuyoruz ki 'from process.pcb import RUNNING'
# gibi kısa import'lar çalışsın (ProcessState.RUNNING yazmak yerine).
NEW = "NEW"
READY = "READY"
RUNNING = "RUNNING"
WAITING = "WAITING"
TERMINATED = "TERMINATED"


class ProcessState:
    """Sürecin yaşam döngüsündeki durumları tanımlayan enum benzeri yapı."""
    NEW = NEW
    READY = READY
    RUNNING = RUNNING
    WAITING = WAITING
    TERMINATED = TERMINATED


class PCB:
    def __init__(self, pid: int, arrival_time: int = 0, burst_time: int = 0,
                 priority: int = 0):
        # Kimlik ve Zamanlama Bilgileri
        self.pid = pid                      # Sürecin benzersiz kimliği
        self.state = NEW                    # Süreç ilk doğduğunda NEW durumundadır
        self.priority = priority            # Öncelik değeri (MLFQ seviyesi vb.)

        # CPU Zamanlaması için Metrikler
        self.arrival_time = arrival_time    # Sürecin sisteme giriş zamanı
        self.burst_time = burst_time        # Tamamlanması için gereken toplam CPU süresi
        self.remaining_time = burst_time    # Kalan CPU süresi (RR ve MLFQ için kritik)

        # Analiz Metrikleri
        self.start_time = None              # CPU'yu ilk teslim aldığı an
        self.completion_time = None         # İşinin tamamen bittiği an
        self.waiting_time = 0               # Kuyruklarda bekleyerek geçirdiği toplam süre
        self.turnaround_time = 0            # Sistemde geçirdiği toplam süre

    def __str__(self):
        """Süreci ekrana yazdırdığımızda güzel bir çıktı görmek için."""
        return (f"[PID: {self.pid} | State: {self.state} | "
                f"Remaining: {self.remaining_time}/{self.burst_time}]")

    def __repr__(self):
        return self.__str__()

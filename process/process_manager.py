"""
Process Manager
-----------------
Süreçlerin yaşam döngüsünü yöneten sınıf. PCB nesneleri üzerinde
state geçişlerini kontrol eder ve geçersiz geçişleri engeller.

State geçiş diyagramı (klasik 5-state process model):
  NEW -> READY -> RUNNING -> TERMINATED
                    |   ^
                    v   |
                  WAITING

Her geçiş fonksiyonu, mevcut state'in geçiş için UYGUN olup olmadığını
kontrol eder. Uygun değilse InvalidStateTransition hatası fırlatır.
"""

import time
from .pcb import PCB, NEW, READY, RUNNING, WAITING, TERMINATED


class InvalidStateTransition(Exception):
    """Geçersiz bir state geçişi denendiğinde fırlatılır.
    Örnek: TERMINATED -> RUNNING geçişi."""
    pass


# Hangi state'ten hangi state'e geçiş YASAL:
_VALID_TRANSITIONS = {
    NEW:        [READY],
    READY:      [RUNNING],
    RUNNING:    [READY, WAITING, TERMINATED],
    WAITING:    [READY],
    TERMINATED: [],  # TERMINATED'den hiçbir yere gidilemez
}


class ProcessManager:
    """Süreç yöneticisi: süreç oluşturma, state geçişleri, listeleme."""

    def __init__(self):
        self.processes = {}   # pid -> PCB
        self.pid_counter = 1  # otomatik PID üreteci

    # ── Süreç Oluşturma ────────────────────────────────────────────

    def create_process(self, arrival_time: int = 0, burst_time: int = 0,
                       priority: int = 0) -> PCB:
        """Yeni bir süreç oluşturur (NEW) ve sisteme kaydeder."""
        pid = self.pid_counter
        new_pcb = PCB(pid, arrival_time, burst_time, priority)
        self.processes[pid] = new_pcb
        self.pid_counter += 1
        print(f"[ProcessManager] Süreç oluşturuldu: {new_pcb}")
        return new_pcb

    # ── Dahili: Geçiş Kontrolü ─────────────────────────────────────

    def _transition(self, pid, target_state):
        """Genel geçiş fonksiyonu: mevcut state'ten target_state'e
        geçişin YASAL olup olmadığını kontrol eder."""
        if pid not in self.processes:
            raise KeyError(f"PID {pid} bulunamadı")

        pcb = self.processes[pid]
        current = pcb.state

        if target_state not in _VALID_TRANSITIONS.get(current, []):
            raise InvalidStateTransition(
                f"Geçersiz geçiş: {current} -> {target_state} (PID={pid})")

        pcb.state = target_state
        return pcb

    # ── State Geçişleri ────────────────────────────────────────────

    def admit(self, pid):
        """NEW -> READY geçişi (süreç sisteme kabul ediliyor)."""
        pcb = self._transition(pid, READY)
        print(f"[ProcessManager] PID={pid} admit edildi: {pcb}")
        return pcb

    def dispatch(self, pid):
        """READY -> RUNNING geçişi (süreç CPU'ya atanıyor)."""
        pcb = self._transition(pid, RUNNING)
        print(f"[ProcessManager] PID={pid} dispatch edildi: {pcb}")
        return pcb

    def block(self, pid):
        """RUNNING -> WAITING geçişi (I/O bekleme simülasyonu)."""
        pcb = self._transition(pid, WAITING)
        print(f"[ProcessManager] PID={pid} bloke edildi (I/O): {pcb}")
        return pcb

    def wakeup(self, pid):
        """WAITING -> READY geçişi (I/O tamamlandı, tekrar kuyruğa)."""
        pcb = self._transition(pid, READY)
        print(f"[ProcessManager] PID={pid} uyandırıldı: {pcb}")
        return pcb

    def terminate(self, pid):
        """Herhangi bir YASAL state'ten -> TERMINATED geçişi.
        completion_time'ı current time olarak doldurur."""
        pcb = self._transition(pid, TERMINATED)
        pcb.completion_time = time.time()
        print(f"[ProcessManager] PID={pid} sonlandırıldı: {pcb}")
        return pcb

    # ── Listeleme ──────────────────────────────────────────────────

    def list_by_state(self, state):
        """Belirli durumdaki süreçlerin listesini döner."""
        return [pcb for pcb in self.processes.values() if pcb.state == state]

    def list_all(self):
        """Tüm süreçleri döner."""
        return list(self.processes.values())
"""
MLFQ - Multi Level Feedback Queue
-----------------------------------
RR'ın "tek kuyruk" mantığını birden fazla kuyruğa genişletiyoruz.
Mantık:
  - Seviye 0 (en üst, en yüksek öncelik): küçük quantum (örn. 4)
  - Seviye 1 (orta): orta quantum (örn. 8)
  - Seviye 2 (en alt, en düşük öncelik): büyük quantum (örn. 16)

Kurallar (klasik MLFQ):
  1. Yeni process her zaman seviye 0'a girer (en yüksek öncelik).
  2. Bir process kendi seviyesindeki quantum'u BİTİRMEDEN işini
     tamamlarsa -> TERMINATED.
  3. Quantum'u doldurur ama işi bitmezse -> BİR SEVİYE AŞAĞI iner
     (CPU'yu çok kullanan process "CPU-bound" kabul edilip
     cezalandırılır).
  4. Scheduler HER ZAMAN önce en üst (boş olmayan) seviyeye bakar.
     Üst seviyede process varken alt seviyedekiler çalışmaz
     (strict priority - "starvation" riski var, bunu raporda
     tartışabilirsin).

Bu yüzden MLFQ'yu class olarak yazıyoruz - çünkü birden fazla kuyruk +
her kuyruğun kendi quantum'u + "hangi process hangi seviyede" bilgisini
tutmamız gerekiyor; tek bir fonksiyona sıkıştırmak okunaksız olurdu.
"""

from collections import deque
from process.pcb import RUNNING, READY, TERMINATED


class MLFQ:
    def __init__(self, quantums=(4, 8, 16)):
        # Her seviye için kendi deque'si. quantums[i] = i. seviyenin quantum'u.
        self.quantums = quantums
        self.queues = [deque() for _ in quantums]
        self.execution_log = []
        self.current_time = 0

    def _admit_new_arrivals(self, not_arrived):
        """arrival_time'ı gelmiş process'leri seviye 0'a ekler."""
        while not_arrived and not_arrived[0].arrival_time <= self.current_time:
            pcb = not_arrived.pop(0)
            pcb.priority = 0  # MLFQ'da priority = "hangi seviyede" demek
            self.queues[0].append(pcb)

    def _highest_nonempty_queue(self):
        for level, q in enumerate(self.queues):
            if q:
                return level
        return None

    def run(self, pcb_list):
        not_arrived = sorted(pcb_list, key=lambda p: p.arrival_time)

        # Başlangıç: saat 0'da gelmiş olanları al.
        self._admit_new_arrivals(not_arrived)
        if not any(self.queues) and not_arrived:
            self.current_time = not_arrived[0].arrival_time
            self._admit_new_arrivals(not_arrived)

        while any(self.queues) or not_arrived:
            level = self._highest_nonempty_queue()

            if level is None:
                # Hiçbir kuyrukta process yok ama hâlâ gelecek olanlar var
                # -> CPU idle, saati ileri sar.
                self.current_time = not_arrived[0].arrival_time
                self._admit_new_arrivals(not_arrived)
                continue

            pcb = self.queues[level].popleft()
            quantum = self.quantums[level]

            pcb.state = RUNNING
            if pcb.start_time is None:
                pcb.start_time = self.current_time

            run_time = min(quantum, pcb.remaining_time)
            start = self.current_time
            end = self.current_time + run_time
            self.execution_log.append((pcb.pid, start, end, level))

            self.current_time = end
            pcb.remaining_time -= run_time

            # Bu çalışma sırasında yeni gelen process'leri seviye 0'a al.
            self._admit_new_arrivals(not_arrived)

            if pcb.remaining_time > 0:
                # İşini bitiremedi -> ceza, bir seviye aşağı in
                # (en alt seviyedeyse zaten aynı seviyede kalır).
                next_level = min(level + 1, len(self.queues) - 1)
                pcb.priority = next_level
                pcb.state = READY
                self.queues[next_level].append(pcb)
            else:
                pcb.state = TERMINATED
                pcb.completion_time = self.current_time

        return self.execution_log


if __name__ == "__main__":
    from process.pcb import PCB
    from scheduling.metrics import summarize

    processes = [
        PCB(pid=1, arrival_time=0, burst_time=10),
        PCB(pid=2, arrival_time=1, burst_time=4),
        PCB(pid=3, arrival_time=2, burst_time=20),
        PCB(pid=4, arrival_time=3, burst_time=6),
    ]

    mlfq = MLFQ(quantums=(4, 8, 16))
    log = mlfq.run(processes)

    print("Execution log (pid, start, end, seviye):")
    for entry in log:
        print(" ", entry)

    summarize(processes, title="MLFQ Sonuçları")
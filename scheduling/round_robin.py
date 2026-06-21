"""
Round Robin
-----------
FCFS'ten farkı: process'ler tek seferde bitene kadar değil, sabit bir
"time_quantum" süresi kadar çalışır. Süre dolduğunda iş bitmemişse
process kuyruğun SONUNA geri eklenir (preemptive - kesintili).

Mantık adımları:
  1. Ready queue (deque) kullan - process'ler arrival_time sırasına göre
     kuyruğa eklenir.
  2. Kuyruktan baştaki process'i al, quantum kadar (veya kalan süresi
     quantum'dan azsa kalan süre kadar) çalıştır.
  3. remaining_time'ı güncelle.
     - remaining_time == 0 ise process bitti -> TERMINATED, completion_time yaz.
     - remaining_time > 0 ise process'i kuyruğun sonuna geri koy.
  4. Bu sırada henüz kuyruğa girmemiş ama arrival_time'ı gelmiş olan
     yeni process'leri de kuyruğa eklemeyi unutmamak gerekir - bu RR'ın
     en çok atlanan detayıdır.
"""

from collections import deque
from process.pcb import RUNNING, READY, TERMINATED


def round_robin_schedule(pcb_list, time_quantum):
    # arrival_time'a göre sıralı bir "henüz gelmemiş process'ler" listesi.
    not_arrived = sorted(pcb_list, key=lambda p: p.arrival_time)
    ready_queue = deque()

    execution_log = []
    current_time = 0

    def admit_new_arrivals(up_to_time):
        """Şu ana kadar arrival_time'ı gelmiş olan process'leri
        not_arrived listesinden ready_queue'ya taşır."""
        while not_arrived and not_arrived[0].arrival_time <= up_to_time:
            ready_queue.append(not_arrived.pop(0))

    # Başlangıçta saat 0, o ana kadar gelmiş process'leri kuyruğa al.
    admit_new_arrivals(current_time)

    # Eğer saat 0'da hiç process gelmediyse, ilk process'in arrival_time'ına
    # atla (CPU idle durumu).
    if not ready_queue and not_arrived:
        current_time = not_arrived[0].arrival_time
        admit_new_arrivals(current_time)

    while ready_queue:
        pcb = ready_queue.popleft()
        pcb.state = RUNNING
        if pcb.start_time is None:
            pcb.start_time = current_time

        run_time = min(time_quantum, pcb.remaining_time)
        start = current_time
        end = current_time + run_time
        execution_log.append((pcb.pid, start, end))

        current_time = end
        pcb.remaining_time -= run_time

        # Bu process çalışırken sisteme yeni gelen process'ler oldu mu?
        # Gerçek RR'da yeni gelenler, az önce CPU'dan çıkan process'ten
        # ÖNCE kuyruğa girer (aynı anda gelirlerse) - bu yüzden önce
        # admit_new_arrivals'ı çağırıyoruz, pcb'yi sonra ekliyoruz.
        admit_new_arrivals(current_time)

        if pcb.remaining_time > 0:
            pcb.state = READY
            ready_queue.append(pcb)
        else:
            pcb.state = TERMINATED
            pcb.completion_time = current_time

        # Kuyruk boşaldı ama hâlâ gelecek process varsa, saati ileri sar.
        if not ready_queue and not_arrived:
            current_time = max(current_time, not_arrived[0].arrival_time)
            admit_new_arrivals(current_time)

    return execution_log


if __name__ == "__main__":
    from process.pcb import PCB
    from scheduling.metrics import summarize, print_gantt_chart

    processes = [
        PCB(pid=1, arrival_time=0, burst_time=5),
        PCB(pid=2, arrival_time=1, burst_time=3),
        PCB(pid=3, arrival_time=2, burst_time=8),
        PCB(pid=4, arrival_time=3, burst_time=6),
    ]

    log = round_robin_schedule(processes, time_quantum=3)
    print_gantt_chart(log)
    summarize(processes, title="Round Robin (q=3) Sonuçları")
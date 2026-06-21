"""
FCFS - First Come First Served
--------------------------------
En basit scheduler. Mantık:
  1. Process'leri arrival_time'a göre küçükten büyüğe sırala.
  2. CPU'yu sırayla ver - bir process bitmeden diğeri başlamaz
     (non-preemptive, yani kesintisiz).
  3. Eğer CPU process'i arrival_time'dan önce bitirip "boşta" kalırsa
     (yani bir sonraki process henüz gelmediyse), CPU'nun boşta
     beklediği süreyi de hesaba katmalıyız (idle time).
"""

from process.pcb import PCB, RUNNING, TERMINATED


def fcfs_schedule(pcb_list):
    """pcb_list: PCB nesnelerinin listesi.
    Döner: execution_log = [(pid, start, end), ...]
    Yan etki: her PCB'nin start_time / completion_time alanlarını doldurur.
    """
    # Orijinal listeyi bozmamak için sıralı yeni bir liste kullanıyoruz.
    queue = sorted(pcb_list, key=lambda p: p.arrival_time)

    execution_log = []
    current_time = 0

    for pcb in queue:
        # Eğer CPU, bu process gelmeden önce boştaysa, saati process'in
        # geldiği zamana ileri sarıyoruz (CPU idle kalmış demektir).
        if current_time < pcb.arrival_time:
            current_time = pcb.arrival_time

        pcb.state = RUNNING
        pcb.start_time = current_time

        start = current_time
        end = current_time + pcb.burst_time
        execution_log.append((pcb.pid, start, end))

        current_time = end
        pcb.remaining_time = 0
        pcb.completion_time = current_time
        pcb.state = TERMINATED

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

    log = fcfs_schedule(processes)
    print_gantt_chart(log)
    summarize(processes, title="FCFS Sonuçları")
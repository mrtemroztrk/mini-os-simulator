"""
Scheduling Metrics
-------------------
Her scheduling algoritması process'leri farklı sırada çalıştırır ama
SONUÇTA hepsi aynı iki şeyi üretmeli:

  1. execution_log: process'lerin CPU'da hangi aralıkta çalıştığının
     kaydı -> [(pid, start, end), ...]   (Gantt chart için)
  2. PCB'lerin start_time / completion_time alanları doldurulmuş olmalı
     -> waiting time / turnaround time hesabı için

Bu fonksiyonları tek bir yerde topluyoruz ki FCFS, RR, MLFQ kod
tekrarı yapmasın - üçü de aynı metrics.py'ı çağırsın.

Tanımlar (OS dersinde standart):
  turnaround_time = completion_time - arrival_time
      (process sisteme girdiği andan bitene kadar geçen TOPLAM süre)
  waiting_time = turnaround_time - burst_time
      (process'in CPU dışında, kuyrukta bekleyerek geçirdiği süre)
"""


def calculate_turnaround_time(pcb):
    return pcb.completion_time - pcb.arrival_time


def calculate_waiting_time(pcb):
    return calculate_turnaround_time(pcb) - pcb.burst_time


def summarize(pcb_list, title="Özet"):
    """Tüm process'lerin waiting/turnaround time tablosunu basar,
    ortalamaları döner (algoritmaları karşılaştırmak için kullanılacak)."""
    print(f"\n--- {title} ---")
    print(f"{'PID':<5}{'Arrival':<10}{'Burst':<8}{'Completion':<12}"
          f"{'Turnaround':<12}{'Waiting':<8}")

    total_wt = 0
    total_tat = 0
    for pcb in sorted(pcb_list, key=lambda p: p.pid):
        tat = calculate_turnaround_time(pcb)
        wt = calculate_waiting_time(pcb)
        total_tat += tat
        total_wt += wt
        print(f"{pcb.pid:<5}{pcb.arrival_time:<10}{pcb.burst_time:<8}"
              f"{pcb.completion_time:<12}{tat:<12}{wt:<8}")

    n = len(pcb_list)
    avg_wt = total_wt / n
    avg_tat = total_tat / n
    print(f"\nOrtalama Waiting Time   : {avg_wt:.2f}")
    print(f"Ortalama Turnaround Time: {avg_tat:.2f}")
    return {"avg_waiting": avg_wt, "avg_turnaround": avg_tat}


def print_gantt_chart(execution_log):
    """execution_log = [(pid, start, end), ...]
    Text tabanlı, zaman çizgili bir Gantt chart basar.

    Örnek çıktı:
    | P1 | P1 | P2 | P3 | P3 | P3 |
    0    1    2    3    4    5    6
    """
    if not execution_log:
        print("(boş execution log)")
        return

    top = "|"
    bottom = ""
    cursor = 0
    for pid, start, end in execution_log:
        duration = end - start
        label = f" P{pid} "
        cell_width = max(len(label), (end - start) * 4)
        top += label.center(cell_width) + "|"
        # Zaman damgalarını hücrenin SOL kenarına hizalıyoruz.
        bottom += str(start).ljust(cell_width + 1)
        cursor = end
    bottom += str(cursor)

    print(top)
    print(bottom)
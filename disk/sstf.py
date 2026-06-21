"""
Disk Scheduling - SSTF (Shortest Seek Time First)
-----------------------------------------------------
FCFS'in aksine, kafa her adımda KENDİSİNE EN YAKIN olan isteği seçer
(geliş sırası önemsiz). Bu, toplam kafa hareketini genellikle azaltır
ama bazı istekler "açıkta kalıp" uzun süre bekleyebilir (starvation
riski - bunu raporda tartışabilirsin, FCFS bu riski taşımaz).
"""


def sstf_disk_schedule(requests, start_position):
    remaining = list(requests)
    current = start_position
    order = [current]
    total_movement = 0

    while remaining:
        # Şu anki konuma en yakın isteği bul.
        closest = min(remaining, key=lambda r: abs(r - current))
        total_movement += abs(closest - current)
        current = closest
        order.append(current)
        remaining.remove(closest)

    return order, total_movement


if __name__ == "__main__":
    from disk.fcfs_disk import fcfs_disk_schedule

    requests = [98, 183, 37, 122, 14, 124, 65, 67]
    start = 53

    print("--- SSTF ---")
    order, total = sstf_disk_schedule(requests, start)
    print(f"Kafa hareketi sırası: {' -> '.join(map(str, order))}")
    print(f"Toplam head movement: {total}")

    print("\n--- FCFS (karşılaştırma için) ---")
    fcfs_order, fcfs_total = fcfs_disk_schedule(requests, start)
    print(f"Kafa hareketi sırası: {' -> '.join(map(str, fcfs_order))}")
    print(f"Toplam head movement: {fcfs_total}")

    print(f"\n=== KARŞILAŞTIRMA ===")
    print(f"FCFS toplam hareket: {fcfs_total}")
    print(f"SSTF toplam hareket: {total}")
    print(f"SSTF, FCFS'e göre {fcfs_total - total} birim daha az hareket etti.")
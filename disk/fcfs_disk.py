"""
Disk Scheduling - FCFS
-------------------------
Disk kafası (head), gelen istekleri SIRAYLA (geliş sırasına göre) işler.
Hiçbir optimizasyon yok - bu yüzden kafa çok fazla ileri-geri gidebilir.
"Toplam head movement" (toplam kafa hareketi), performansın temel
ölçütüdür: ne kadar küçükse o kadar iyi (daha az mekanik hareket,
daha az gecikme).
"""


def fcfs_disk_schedule(requests, start_position):
    """requests: işlenecek disk track numaraları, GELİŞ SIRASINDA.
    Döner: (order, total_movement)
      order: kafanın ziyaret ettiği sıra (start_position dahil)
      total_movement: toplam kat edilen mesafe
    """
    order = [start_position] + list(requests)
    total_movement = 0
    for i in range(1, len(order)):
        total_movement += abs(order[i] - order[i - 1])
    return order, total_movement


if __name__ == "__main__":
    requests = [98, 183, 37, 122, 14, 124, 65, 67]
    start = 53

    order, total = fcfs_disk_schedule(requests, start)
    print(f"Başlangıç pozisyonu: {start}")
    print(f"İstek sırası (FCFS): {requests}")
    print(f"Kafa hareketi sırası: {' -> '.join(map(str, order))}")
    print(f"Toplam head movement: {total}")
"""
Producer-Consumer (Semaphores)
---------------------------------
Klasik senkronizasyon problemi: Producer'lar bir buffer'a veri üretip
koyar, Consumer'lar buffer'dan veri alıp tüketir. İki kural var:
  1. Buffer DOLUYKEN producer beklemeli (taşırmamalı).
  2. Buffer BOŞKEN consumer beklemeli (boş yerden okumamalı).

Çözüm: İKİ semaphore kullanırız.
  - empty_slots: buffer'da kaç BOŞ yer var (başlangıçta buffer_size).
    Producer bunu acquire eder (boş yer "harcar"), consumer release eder
    (yeni boş yer "yaratır").
  - full_slots: buffer'da kaç DOLU yer var (başlangıçta 0).
    Consumer bunu acquire eder, producer release eder.

NOT: Semaphore sadece "sayaç" mantığıdır, buffer LİSTESİNİN kendisini
(veri yapısını) aynı anda iki thread'in bozmasını önlemez. Bu yüzden
ayrıca bir Lock ile de buffer'a erişimi koruyoruz - bu ayrımı raporunda
mutlaka vurgula, hoca "neden hem semaphore hem lock var" diye sorabilir.
"""

import threading
import time
import random

BUFFER_SIZE = 5


class ProducerConsumerSystem:
    def __init__(self, buffer_size=BUFFER_SIZE):
        self.buffer = []
        self.buffer_size = buffer_size

        self.empty_slots = threading.Semaphore(buffer_size)
        self.full_slots = threading.Semaphore(0)
        self.buffer_lock = threading.Lock()

        self.log = []
        self.log_lock = threading.Lock()

    def _record(self, message):
        with self.log_lock:
            self.log.append(message)

    def produce(self, producer_id, item):
        self.empty_slots.acquire()       # boş yer var mı? yoksa BEKLE
        with self.buffer_lock:            # buffer'a erişimi koru
            self.buffer.append(item)
            self._record(f"[Producer-{producer_id}] üretti: {item} "
                         f"(buffer={list(self.buffer)})")
        self.full_slots.release()         # "1 dolu yer daha var" sinyali

    def consume(self, consumer_id):
        self.full_slots.acquire()         # dolu yer var mı? yoksa BEKLE
        with self.buffer_lock:
            item = self.buffer.pop(0)
            self._record(f"[Consumer-{consumer_id}] tükketti: {item} "
                         f"(buffer={list(self.buffer)})")
        self.empty_slots.release()        # "1 boş yer daha var" sinyali
        return item


def run_producer_consumer_demo(num_items=15, num_producers=2, num_consumers=2):
    system = ProducerConsumerSystem(buffer_size=BUFFER_SIZE)
    items_per_producer = num_items // num_producers
    # Bölme tam olmayabilir (örn. 15//2=7) -> gerçek üretilecek toplam,
    # istenen num_items'tan az olabilir. Consumer'ların kaç item
    # bekleyeceğini bu GERÇEK toplama göre ayarlıyoruz, yoksa consumer'lar
    # hiç gelmeyecek bir item için sonsuza dek bekler (deadlock).
    actual_total = items_per_producer * num_producers

    def producer_job(producer_id):
        for i in range(items_per_producer):
            item = f"item-{producer_id}-{i}"
            time.sleep(random.uniform(0.001, 0.01))  # üretim "süresi"
            system.produce(producer_id, item)

    consumed_count = {"count": 0}
    consumed_lock = threading.Lock()

    def consumer_job(consumer_id):
        while True:
            with consumed_lock:
                if consumed_count["count"] >= actual_total:
                    return
                consumed_count["count"] += 1
            time.sleep(random.uniform(0.001, 0.01))
            system.consume(consumer_id)

    threads = []
    for pid in range(num_producers):
        threads.append(threading.Thread(target=producer_job, args=(pid,)))
    for cid in range(num_consumers):
        threads.append(threading.Thread(target=consumer_job, args=(cid,)))

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"Toplam üretilen/tüketilen hedef: {actual_total}")
    print(f"Log (üretim/tüketim sırası):")
    for line in system.log:
        print(" ", line)
    print(f"\nSon buffer durumu: {system.buffer} (boş olmalı, hepsi tüketildi)")


if __name__ == "__main__":
    run_producer_consumer_demo()
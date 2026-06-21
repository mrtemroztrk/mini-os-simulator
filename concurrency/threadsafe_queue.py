"""
Thread-Safe Queue (kendi yazdığımız - hazır queue.Queue KULLANILMADI)
------------------------------------------------------------------------
Amaç: Python'un hazır queue.Queue'sunu kullanmadan, kendi lock +
condition variable mantığımızla thread-safe bir kuyruk yazmak. Bu,
Module 10'da semaphore ile yaptığımız producer-consumer'ı, bu kez
condition variable ile çözmemizi sağlıyor.

Condition Variable nedir?
  Bir Lock'un üzerine inşa edilmiş, "bir koşul gerçekleşene kadar
  thread'i UYUT (wait), koşul gerçekleşince UYANDIR (notify)" mekanizması.

  - wait(): lock'u bırakır, thread'i uyutur. Başka bir thread notify
    çağırınca tekrar lock'u alıp uyanır.
  - notify()/notify_all(): bekleyen thread(lerden bir)ini uyandırır.

Bizim queue'muzda:
  - enqueue(): lock al, listeye ekle, "artık eleman var" diye notify et.
  - dequeue(): lock al, liste BOŞSA wait() ile uyu (lock'u bırakarak),
    notify gelince devam et, elemanı al.
"""

import threading


class ThreadSafeQueue:
    def __init__(self):
        self._items = []
        self._lock = threading.Lock()
        # Condition, kendi lock'umuzu kullanacak şekilde kuruluyor -
        # böylece wait/notify ile aynı lock üzerinden senkronize oluyoruz.
        self._condition = threading.Condition(self._lock)

    def enqueue(self, item):
        with self._condition:
            self._items.append(item)
            # Kuyrukta yeni eleman var - bekleyen bir dequeue() varsa uyandır.
            self._condition.notify()

    def dequeue(self):
        with self._condition:
            while not self._items:
                # Liste boş -> lock'u bırak, "notify" gelene kadar uyu.
                # wait() bittiğinde lock otomatik geri alınmış olur.
                self._condition.wait()
            return self._items.pop(0)

    def size(self):
        with self._lock:
            return len(self._items)


if __name__ == "__main__":
    import time
    import random

    q = ThreadSafeQueue()
    NUM_ITEMS = 10
    results = []
    results_lock = threading.Lock()

    def producer():
        for i in range(NUM_ITEMS):
            time.sleep(random.uniform(0.001, 0.01))
            q.enqueue(f"item-{i}")
            print(f"[Producer] enqueue: item-{i}")

    def consumer():
        for _ in range(NUM_ITEMS):
            item = q.dequeue()  # kuyruk boşsa burada otomatik bekler
            with results_lock:
                results.append(item)
            print(f"[Consumer] dequeue: {item}")

    t_prod = threading.Thread(target=producer)
    t_cons = threading.Thread(target=consumer)
    t_prod.start()
    t_cons.start()
    t_prod.join()
    t_cons.join()

    print(f"\nToplam tüketilen eleman: {len(results)} / {NUM_ITEMS}")
    print(f"Kuyrukta kalan eleman sayısı: {q.size()} (0 olmalı)")
"""
Mutex (Lock) Demo
-------------------
race_condition_demo.py'daki sorunu çözüyoruz: paylaşılan kaynağa
(counter) erişimi bir threading.Lock() ile koruyarak "critical section"
(kritik bölge) oluşturuyoruz.

Mantık: bir thread lock'u ALDIĞINDA (`acquire`), başka hiçbir thread
aynı lock'u alamaz - kritik bölgeye giremez. İşi biten thread lock'u
BIRAKIR (`release`), bir sonraki thread girebilir. Böylece "oku-artır-yaz"
işlemi artık BÖLÜNEMEZ (atomik) hale gelir.

Bonus örnek: gerçekçi bir senaryo olsun diye basit bir "banka hesabı"
da ekliyoruz - deposit/withdraw işlemlerini lock ile koruyoruz
(Module 9 - Locks bunu da kapsıyor).
"""

import threading
import time

counter = 0
counter_lock = threading.Lock()


def increment_safe(amount):
    global counter
    for _ in range(amount):
        with counter_lock:  # "with" bloğu otomatik acquire/release yapar
            current = counter
            time.sleep(0)  # race_condition_demo.py ile adil karşılaştırma için
            counter = current + 1


def run_mutex_demo(num_threads=5, increments_per_thread=2000):
    global counter
    counter = 0

    threads = [
        threading.Thread(target=increment_safe, args=(increments_per_thread,))
        for _ in range(num_threads)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    expected = num_threads * increments_per_thread
    actual = counter

    print(f"BEKLENEN toplam        : {expected}")
    print(f"GERÇEK toplam (lock'lu): {actual}")
    if actual == expected:
        print(">> Lock sayesinde sonuç HER ZAMAN doğru çıkar.")
    else:
        print(">> Beklenmeyen durum - lock mantığı kontrol edilmeli.")

    return expected, actual


class BankAccount:
    """Module 9 - Locks: paylaşılan kaynağı (bakiye) koruma örneği."""

    def __init__(self, balance=0):
        self.balance = balance
        self.lock = threading.Lock()

    def deposit(self, amount):
        with self.lock:
            self.balance += amount

    def withdraw(self, amount):
        with self.lock:
            if amount > self.balance:
                raise ValueError("Yetersiz bakiye")
            self.balance -= amount


def run_bank_account_demo():
    account = BankAccount(balance=0)

    def make_deposits():
        for _ in range(1000):
            account.deposit(1)

    threads = [threading.Thread(target=make_deposits) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"\n--- Banka Hesabı Demosu ---")
    print(f"10 thread, her biri 1000 kez deposit(1) çağırdı.")
    print(f"Beklenen bakiye: 10000, gerçek bakiye: {account.balance}")


if __name__ == "__main__":
    print("=== Mutex (Lock) ile korunmuş counter ===")
    run_mutex_demo()
    run_bank_account_demo()
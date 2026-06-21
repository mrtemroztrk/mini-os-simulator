"""
Race Condition Demo
---------------------
Birden fazla thread, aynı paylaşılan değişkene SENKRONİZASYON OLMADAN
erişirse, beklenmeyen/yanlış sonuçlar ortaya çıkabilir. Buna "race
condition" denir.

Neden olur? `counter += 1` görünüşte tek satır ama içeride 3 adımdır:
  1. counter'ın değerini OKU
  2. değeri 1 artır
  3. yeni değeri counter'a YAZ

İki thread bu 3 adımı İÇ İÇE (interleaved) çalıştırırsa, ikisi de aynı
eski değeri okuyup üzerine +1 yazabilir - bir artış "kaybolur".

Python'da GIL (Global Interpreter Lock) olsa bile bu üç adım atomik
DEĞİLDİR, thread'ler arasında context switch tam ortada olabilir.
Bu yüzden bu demo Python'da da gerçek bir race condition gösterir.
"""

import threading
import time
import sys

# Python'da GIL (Global Interpreter Lock) thread'leri belirli aralıklarla
# değiştirir (varsayılan: 5ms'de bir). Bu süre uzun olduğu için bazen
# race condition şansla hiç görünmeyebilir. Demoyu GÜVENİLİR şekilde
# göstermek için context switch sıklığını artırıyoruz - bu sadece
# eğitim amaçlı, gerçek bir OS ayarı değil.
sys.setswitchinterval(0.0000001)

counter = 0


def increment_unsafe(amount):
    global counter
    for _ in range(amount):
        current = counter
        # Okuma ile yazma arasına bilinçli olarak çok küçük bir boşluk
        # koyuyoruz. Bu, gerçek dünyada context switch'in "okudum ama
        # henüz yazmadım" anında araya girmesini SIMÜLE eder - normalde
        # bu boşluk yoktur ama şans eseri görünmeyebileceği için demoyu
        # güvenilir hale getirmek amacıyla bilerek genişletiyoruz.
        time.sleep(0)
        counter = current + 1


def run_race_condition_demo(num_threads=5, increments_per_thread=2000):
    global counter
    counter = 0

    threads = []
    for _ in range(num_threads):
        t = threading.Thread(target=increment_unsafe, args=(increments_per_thread,))
        threads.append(t)

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    expected = num_threads * increments_per_thread
    actual = counter

    print(f"Thread sayısı            : {num_threads}")
    print(f"Thread başına increment   : {increments_per_thread}")
    print(f"BEKLENEN toplam           : {expected}")
    print(f"GERÇEK toplam (senkronsuz): {actual}")
    print(f"Kaybolan increment sayısı : {expected - actual}")

    if actual != expected:
        print(">> RACE CONDITION GÖZLENDİ: senkronizasyon olmadan sonuç yanlış çıktı.")
    else:
        print(">> Bu çalıştırmada kayıp olmadı (şans faktörü - tekrar çalıştırınca "
              "farklı sonuç çıkabilir, bu yüzden birden fazla kez denenmeli).")

    return expected, actual


if __name__ == "__main__":
    run_race_condition_demo()
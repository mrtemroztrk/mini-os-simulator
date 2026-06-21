"""
Module 16 — SSD vs HDD Analysis
-----------------------------------
HDD ve SSD'nin performans farklarını simüle eden modül.

HDD Modeli:
  - Mekanik kafa hareketi var → seek time (kafanın hedef track'e gitmesi)
  - Disk dönüyor → rotational delay (sektörün kafa altına gelmesi)
  - Toplam erişim süresi = seek_time + rotational_delay + transfer_time
  - Seek time, kafanın mevcut konumu ile hedef arasındaki mesafeye bağlı

SSD Modeli:
  - Mekanik parça yok → seek time ve rotational delay SIFIR
  - Sabit (çok düşük) erişim süresi → sadece transfer_time + küçük sabit gecikme
  - Konum fark etmez (random access gerçekten random)

Bu simülasyonda aynı disk isteklerini her iki model üzerinden çalıştırıp
toplam erişim süresini, ortalama gecikmeyi ve throughput'u karşılaştırıyoruz.
"""

import random


class HDDSimulator:
    """Mekanik sabit disk (Hard Disk Drive) simülatörü.

    Parametreler gerçekçi değerlerden esinlenmiştir (7200 RPM disk):
      - Ortalama seek time: ~8 ms (mesafeye göre değişir)
      - Ortalama rotational delay: ~4.17 ms (yarım tur, 7200 RPM)
      - Transfer rate: ~0.01 ms per sector
    """

    def __init__(self, avg_seek_factor=0.05, rotation_delay=4.17,
                 transfer_time=0.01, max_track=200):
        self.avg_seek_factor = avg_seek_factor  # ms per track mesafe
        self.rotation_delay = rotation_delay    # ms (ortalama yarım tur)
        self.transfer_time = transfer_time      # ms per request
        self.max_track = max_track
        self.current_position = 0

    def access(self, track):
        """Tek bir disk isteğinin erişim süresini hesaplar (ms)."""
        distance = abs(track - self.current_position)
        seek_time = distance * self.avg_seek_factor
        # Rotational delay: ortalama yarım tur + biraz rastgelelik
        rot_delay = self.rotation_delay * random.uniform(0.5, 1.5)
        total = seek_time + rot_delay + self.transfer_time
        self.current_position = track
        return {
            "track": track,
            "seek_time": round(seek_time, 3),
            "rotational_delay": round(rot_delay, 3),
            "transfer_time": self.transfer_time,
            "total": round(total, 3),
        }

    def process_requests(self, requests):
        """Birden fazla isteği sırayla işler, toplam istatistikleri döner."""
        self.current_position = 0
        results = []
        total_time = 0
        for track in requests:
            res = self.access(track)
            results.append(res)
            total_time += res["total"]
        return {
            "results": results,
            "total_time": round(total_time, 3),
            "avg_time": round(total_time / len(requests), 3),
            "request_count": len(requests),
        }


class SSDSimulator:
    """Katı hal sürücüsü (Solid State Drive) simülatörü.

    Parametreler:
      - Sabit erişim gecikmesi: ~0.1 ms (NAND flash okuma)
      - Transfer time: ~0.005 ms per request
      - Konum FARK ETMEZ (mekanik parça yok)
    """

    def __init__(self, access_latency=0.1, transfer_time=0.005):
        self.access_latency = access_latency  # ms (sabit)
        self.transfer_time = transfer_time    # ms per request

    def access(self, track):
        """Tek bir SSD erişimi — konum fark etmez."""
        # Küçük bir varyans ekle (gerçek SSD'lerde de biraz var)
        latency = self.access_latency * random.uniform(0.8, 1.2)
        total = latency + self.transfer_time
        return {
            "track": track,
            "access_latency": round(latency, 3),
            "transfer_time": self.transfer_time,
            "total": round(total, 3),
        }

    def process_requests(self, requests):
        """Birden fazla isteği işler."""
        results = []
        total_time = 0
        for track in requests:
            res = self.access(track)
            results.append(res)
            total_time += res["total"]
        return {
            "results": results,
            "total_time": round(total_time, 3),
            "avg_time": round(total_time / len(requests), 3),
            "request_count": len(requests),
        }


def compare_hdd_ssd(requests, hdd=None, ssd=None):
    """Aynı istek listesini HDD ve SSD ile çalıştırıp karşılaştırır."""
    if hdd is None:
        hdd = HDDSimulator()
    if ssd is None:
        ssd = SSDSimulator()

    hdd_stats = hdd.process_requests(requests)
    ssd_stats = ssd.process_requests(requests)

    speedup = hdd_stats["total_time"] / ssd_stats["total_time"]

    return {
        "hdd": hdd_stats,
        "ssd": ssd_stats,
        "speedup": round(speedup, 2),
    }


def print_comparison_report(requests):
    """Detaylı karşılaştırma raporu basar."""
    result = compare_hdd_ssd(requests)
    hdd = result["hdd"]
    ssd = result["ssd"]

    print(f"İstek sayısı: {len(requests)}")
    print(f"İstek listesi: {requests[:10]}{'...' if len(requests) > 10 else ''}")

    print(f"\n{'='*55}")
    print(f"{'Metrik':<30}{'HDD':>12}{'SSD':>12}")
    print(f"{'-'*55}")
    print(f"{'Toplam erişim süresi (ms)':<30}{hdd['total_time']:>12.3f}{ssd['total_time']:>12.3f}")
    print(f"{'Ortalama erişim süresi (ms)':<30}{hdd['avg_time']:>12.3f}{ssd['avg_time']:>12.3f}")
    print(f"{'SSD hız avantajı':<30}{result['speedup']:>12.1f}x")
    print(f"{'='*55}")

    print(f"\n--- Performans Analizi ---")
    print(f"  HDD'de seek time + rotational delay mekanik gecikme yaratır.")
    print(f"  SSD'de mekanik parça olmadığı için erişim süresi SABİT ve çok düşüktür.")
    print(f"  Özellikle RANDOM erişimlerde SSD, HDD'ye göre ~{result['speedup']:.0f}x daha hızlıdır.")

    print(f"\n--- Genel Karşılaştırma Tablosu ---")
    print(f"{'Özellik':<25}{'HDD':<20}{'SSD':<20}")
    print(f"{'-'*65}")
    print(f"{'Erişim Süresi':<25}{'~5-15 ms':<20}{'~0.1 ms':<20}")
    print(f"{'Mekanik Parça':<25}{'VAR (kafa+disk)':<20}{'YOK':<20}")
    print(f"{'Random Access':<25}{'YAVAŞ':<20}{'HIZLI':<20}")
    print(f"{'Sequential Access':<25}{'İYİ':<20}{'ÇOK İYİ':<20}")
    print(f"{'Dayanıklılık (Fiziksel)':<25}{'DÜŞÜK (titreşim)':<20}{'YÜKSEK':<20}")
    print(f"{'Yazma Ömrü':<25}{'SINIR YOK':<20}{'SINIRLI (P/E)':<20}")
    print(f"{'Maliyet (GB başı)':<25}{'DÜŞÜK':<20}{'YÜKSEK':<20}")
    print(f"{'Kapasite':<25}{'YÜKSEK (20+ TB)':<20}{'ORTA (8 TB)':<20}")
    print(f"{'Güç Tüketimi':<25}{'YÜKSEK':<20}{'DÜŞÜK':<20}")
    print(f"{'Kullanım Alanı':<25}{'Arşiv/Yedek':<20}{'OS/Uygulama':<20}")

    return result


if __name__ == "__main__":
    # Aynı disk scheduling istekleri (Module 12'den)
    requests = [98, 183, 37, 122, 14, 124, 65, 67]
    print("=== Sequential İstekler ===")
    print_comparison_report(requests)

    # Random erişim senaryosu (SSD'nin asıl parladığı yer)
    print("\n\n=== Random İstekler (50 adet) ===")
    random.seed(42)
    random_requests = [random.randint(0, 200) for _ in range(50)]
    print_comparison_report(random_requests)

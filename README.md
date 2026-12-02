# İşletim Sistemleri Ödevi: CPU Zamanlama Algoritmaları Simülatörü

> **English:** A Python simulator that runs six CPU scheduling algorithms (FCFS, SJF, SRTF, Round Robin, preemptive and non-preemptive Priority) on CSV process lists and reports waiting time, turnaround time, throughput and CPU utilization.

Bu proje, CSV dosyasından okunan süreç listesi üzerinde altı CPU zamanlama algoritmasını çalıştırır ve her algoritma için zaman tablosu (Gantt), bekleme ve tamamlanma süreleri, throughput, CPU verimliliği ve bağlam değiştirme sayısını içeren bir rapor dosyası üretir. Sadece Python standart kütüphanesi kullanılır (`csv`, `copy`, `os`, `threading`).

## Algoritmalar

| Algoritma | Kesmeli (preemptive) mi? | Seçim ölçütü | Çıktı dosyası |
|---|---|---|---|
| FCFS (İlk Gelen İlk Hizmet Alır) | Hayır | Varış zamanı | `FCFS_Results.txt` |
| SJF | Hayır | En kısa CPU süresi (eşitlikte varış zamanı) | `SJF_NonPreemptive_Results.txt` |
| SJF Kesmeli (SRTF) | Evet (1 birimlik adımlarla) | En kısa kalan süre (eşitlikte varış zamanı) | `SJF_Preemptive_Results.txt` |
| Round Robin | Evet | Sıra (FIFO kuyruk), **quantum = 10** | `RoundRobin_Results.txt` |
| Öncelikli | Hayır | En yüksek öncelik (eşitlikte varış zamanı) | `Priority_NonPreemptive_Results.txt` |
| Öncelikli Kesmeli | Evet (1 birimlik adımlarla) | En yüksek öncelik (eşitlikte varış zamanı) | `Priority_Preemptive_Results.txt` |

- **Öncelik eşlemesi:** `high` = 1 (en yüksek), `normal` = 2, `low` = 3. Tanınmayan değerler `low` sayılır.
- **Çoklu iş parçacığı (bonus):** Altı algoritma `threading.Thread` ile aynı anda, ayrı iş parçacıklarında çalıştırılır; her biri süreç listesinin kendi kopyası (`copy.deepcopy`) üzerinde çalışır.
- **Bağlam değiştirme:** Kodda bağlam değiştirme maliyeti `context_switch_time = 0.001` olarak tanımlıdır, ancak zaman hesaplarına **eklenmez**. Raporlardaki "Toplam Bağlam Değiştirme" değeri, zaman tablosundaki parça sayısıdır (boşta/IDLE aralıkları dahil).
- CPU boşta kaldığında zaman tablosunda `IDLE` olarak gösterilir.

## Girdi biçimi

`case1.csv` (100 süreç) ve `case2.csv` (200 süreç) aşağıdaki sütunlara sahiptir:

```csv
Process_ID,Arrival_Time,CPU_Burst_Time,Priority
P001,0,4,high
P002,2,7,normal
```

## Çıktılar

Her durum kendi klasörüne yazılır: `Sonuclar_Case1/` ve `Sonuclar_Case2/`. Her algoritmanın rapor dosyasında şunlar bulunur:

- **a)** Zaman tablosu: `[başlangıç]--süreç--[bitiş]`
- **b)** Bekleme süresi: en büyük ve ortalama
- **c)** Tamamlanma (turnaround) süresi: en büyük ve ortalama
- **d)** Throughput: T = 50, 100, 150, 200 anına kadar tamamlanan süreç sayısı
- **e)** Ortalama CPU verimliliği (toplam CPU süresi / toplam geçen süre)
- **f)** Toplam bağlam değiştirme (zaman tablosundaki parça sayısı)

## Çalıştırma

Python 3 yeterlidir, ek paket gerekmez.

```bash
python3 main.py
```

Program önce `case1.csv`, ardından `case2.csv` dosyasını yükler ve sonuçları sırasıyla `Sonuclar_Case1/` ve `Sonuclar_Case2/` klasörlerine yazar.

## Sonuç özeti

Ortalama değerler zaman birimi cinsindendir (repodaki sonuç dosyalarından alınmıştır).

**Case 1 (100 süreç)**

| Algoritma | Ort. bekleme | Ort. tamamlanma (turnaround) | Bağlam değiştirme |
|---|---:|---:|---:|
| FCFS | 418.00 | 428.50 | 100 |
| SJF | 268.39 | 278.89 | 100 |
| SJF Kesmeli (SRTF) | **267.86** | **278.36** | 111 |
| Round Robin (q=10) | 511.18 | 521.68 | 150 |
| Öncelikli | 409.63 | 420.13 | 100 |
| Öncelikli Kesmeli | 411.39 | 421.89 | 101 |

**Case 2 (200 süreç)**

| Algoritma | Ort. bekleme | Ort. tamamlanma (turnaround) | Bağlam değiştirme |
|---|---:|---:|---:|
| FCFS | 813.50 | 824.00 | 201 |
| SJF | 537.42 | 547.92 | 201 |
| SJF Kesmeli (SRTF) | **537.00** | **547.50** | 214 |
| Round Robin (q=10) | 1003.49 | 1013.99 | 301 |
| Öncelikli | 824.77 | 835.27 | 201 |
| Öncelikli Kesmeli | 833.63 | 844.13 | 203 |

Her iki durumda da en düşük ortalama bekleme ve tamamlanma süresini SJF Kesmeli (SRTF) verir; Round Robin, adil paylaşım karşılığında en yüksek ortalamaları ve en fazla bağlam değiştirmeyi üretir. CPU verimliliği Case 1'de %100.00, Case 2'de %99.95'tir (Case 2 verisinde 1 birimlik boşta kalma aralığı olduğu için).

## Belgeler

- [Proje Raporu (PDF)](Proje_Raporu.pdf)
- [Kullanım Kılavuzu (PDF)](Kullanim_Kilavuzu.pdf)

## Dosya yapısı

```
main.py              Simülatör (Process ve Scheduler sınıfları, 6 algoritma)
case1.csv            100 süreçlik girdi
case2.csv            200 süreçlik girdi
Sonuclar_Case1/      Case 1 sonuç raporları
Sonuclar_Case2/      Case 2 sonuç raporları
Proje_Raporu.pdf     Proje raporu
Kullanim_Kilavuzu.pdf Kullanım kılavuzu
```

---
Geliştiren: [Nazife Fidanol](https://nazife-fdnl.github.io/)

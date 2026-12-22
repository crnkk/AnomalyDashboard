# Dağılım kayması — CIC-IDS2017

> Bu sayfa `scripts/drift_report.py` ile üretildi (2026-12-22, repodaki tabakalı örnek veri, 14,409 satır).
> Elle düzenlemeyin; yeniden üretmek için: `python scripts/drift_report.py cicids2017`

**Soru:** Etiketlerin bilinmediği canlı ortamda modelin kararlarına güvenebilir miyiz?

**Yöntem.** Model **Pazartesi (Referans normal)** verisiyle eğitilmiş, sonraki günler "canlı" trafik gibi
düşünülür (simülasyon). Her özellik için referans ile hedef gün arasındaki fark, etiket
kullanılmadan **Kolmogorov-Smirnov (KS)** istatistiğiyle ölçülür: iki birikimli dağılım eğrisi
(ECDF) arasındaki en büyük dikey uzaklık, 0–1 arası. Referans kendi içinde rastgele ikiye
bölünerek bir **gürültü tabanı** elde edilir; bir günün kayması ancak bunun belirgin şekilde
üstündeyse anlamlıdır. Fikir: SafeML (Aslansefat vd., IMBSA 2020). Hesaplar: [`drift.py`](../../drift.py).

## Özet

![Pazartesi'ye göre ortalama kayma](mean_ks.png)

- **Etiketsiz trafikte kayma belirgin olan günler** (gürültü tabanının 2 katından fazla): Cuma öğleden sonra — PortScan (13.2×), Cuma öğleden sonra — DDoS (13.1×), Çarşamba — DoS/DDoS (7.0×), Perşembe öğleden sonra — Infiltration (4.9×), Perşembe sabah — Web Attack (3.2×), Salı — Brute Force (2.5×).
- **Kayması gürültü tabanına yakın kalan günler:** Cuma sabah — Bot. Bu günlerdeki saldırılar ortalama kaymada görünmüyor; etiketsiz izleme tek başına bunları kaçırabilir.
- **Normal trafiğin kendisi de kayıyor:** Cuma öğleden sonra — DDoS (7.7×), Perşembe öğleden sonra — Infiltration (5.2×), Salı — Brute Force (2.3×). Saldırı olmadan da veri Pazartesi'den farklı; Pazartesi ile eğitilen bir model bu günlerde normal trafiğe yanlış alarm verebilir.

## En çok kayan feature'lar

![En çok kayan feature'lar](heatmap.png)

## Dağılımı gözle görmek

Her grafikte en çok kayan günün en çok kayan feature'ı. KS, iki eğri arasındaki en büyük
dikey uzaklıktır.

![ECDF karşılaştırması](ecdf.png)

## Tablolar

### Tüm trafik (etiketsiz)

| Segment | Referans n | Hedef n | Ortalama KS | Medyan KS | KS kritik | Kayan feature | En çok kayan |
|---|---:|---:|---:|---:|---:|---:|---|
| Gürültü tabanı (referans ↔ referans) | 1,324 | 1,325 | 0.019 | 0.021 | 0.063 | 0 | Init_Win_bytes_forward, Init_Win_bytes_backward, Flow IAT Min |
| Salı — Brute Force | 2,649 | 2,259 | 0.047 | 0.037 | 0.047 | 11 | Fwd Packet Length Min, Flow Bytes/s, Min Packet Length |
| Çarşamba — DoS/DDoS | 2,649 | 3,511 | 0.135 | 0.155 | 0.042 | 53 | Bwd Packets/s, Packet Length Std, Packet Length Variance |
| Perşembe sabah — Web Attack | 2,649 | 961 | 0.061 | 0.076 | 0.061 | 12 | Fwd Packets/s, Flow IAT Std, Flow IAT Mean |
| Perşembe öğleden sonra — Infiltration | 2,649 | 1,475 | 0.093 | 0.084 | 0.053 | 33 | Fwd Packet Length Mean, Avg Fwd Segment Size, Packet Length Std |
| Cuma sabah — Bot | 2,649 | 993 | 0.032 | 0.036 | 0.061 | 0 | Destination Port, Bwd Packet Length Min, Bwd IAT Min |
| Cuma öğleden sonra — PortScan | 2,649 | 1,432 | 0.253 | 0.304 | 0.053 | 54 | Total Length of Fwd Packets, Fwd Packet Length Max, Subflow Fwd Bytes |
| Cuma öğleden sonra — DDoS | 2,649 | 1,129 | 0.252 | 0.291 | 0.058 | 60 | Flow IAT Std, Fwd Packet Length Max, Avg Fwd Segment Size |

### Yalnızca normal trafik

| Segment | Referans n | Hedef n | Ortalama KS | Medyan KS | KS kritik | Kayan feature | En çok kayan |
|---|---:|---:|---:|---:|---:|---:|---|
| Gürültü tabanı (referans ↔ referans) | 1,324 | 1,325 | 0.019 | 0.021 | 0.063 | 0 | Init_Win_bytes_forward, Init_Win_bytes_backward, Flow IAT Min |
| Salı — Brute Force | 2,649 | 2,159 | 0.044 | 0.028 | 0.047 | 11 | Packet Length Mean, Max Packet Length, Average Packet Size |
| Çarşamba — DoS/DDoS | 2,649 | 2,200 | 0.024 | 0.026 | 0.047 | 0 | Init_Win_bytes_forward, Packet Length Std, Flow IAT Min |
| Perşembe sabah — Web Attack | 2,649 | 840 | 0.030 | 0.034 | 0.064 | 0 | min_seg_size_forward, Bwd Packets/s, Init_Win_bytes_backward |
| Perşembe öğleden sonra — Infiltration | 2,649 | 1,439 | 0.099 | 0.096 | 0.053 | 38 | Packet Length Std, Fwd Packet Length Mean, Avg Fwd Segment Size |
| Cuma sabah — Bot | 2,649 | 944 | 0.033 | 0.033 | 0.062 | 0 | Destination Port, Init_Win_bytes_forward, Fwd Packet Length Min |
| Cuma öğleden sonra — PortScan | 2,649 | 637 | 0.038 | 0.044 | 0.072 | 1 | Destination Port, min_seg_size_forward, Init_Win_bytes_forward |
| Cuma öğleden sonra — DDoS | 2,649 | 489 | 0.147 | 0.170 | 0.080 | 58 | Flow IAT Mean, Flow IAT Std, Flow Packets/s |

"Kayan feature": KS hem 0.10 eşiğini hem KS kritik değerini (α = 0.01) aşan feature sayısı.
Temizlemede `inf`/`NaN` içeren 16 satır atıldı.

## Sınırlar

- Simülasyondur; CIC-IDS2017 laboratuvarda üretilmiş trafiktir.
- Kayma, modelin hata yapacağını **kanıtlamaz**; yalnızca verinin eğitimdekinden farklı olduğunu
  gösterir. Kaymanın hatayı öngörüp öngörmediği, model eğitildikten sonra etiketlerle kontrol edilecek.
- Ortalama KS tüm feature'ların ortalamasıdır; az sayıda feature'da güçlü kayma ortalamada
  kaybolabilir (ısı haritasına bakın).
- Örnek veri küçük olduğundan gürültü tabanı ve kritik değer tam veriye göre yüksektir.

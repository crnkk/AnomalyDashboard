# Hiyerarşik Saldırı Tespiti ve Dağılım Kayması — CIC-IDS2017

Ağ trafiğinde **iki aşamalı ("iki elek") saldırı tespiti** için veri hazırlama ve analiz
dashboard'u (Streamlit, TR / EN arayüz).

- **1. elek:** tüm trafik → normal mi, anomali mi? (binary)
- **2. elek:** yalnızca anomaliler → 5 saldırı grubundan hangisi? (multi-class)
- **İnanç filtresi:** güveni düşük kararlar (max p < 0.60) manuel incelemeye gider.

Ayrıca şu soruyu inceler: **Etiketlerin bilinmediği canlı ortamda modelin kararlarına
güvenebilir miyiz?** (bkz. [Dağılım kayması](#dağılım-kayması))

> **Durum:** Veri hattı ve dağılım kayması analizi çalışıyor. Model (Paralel NN + Seri NN)
> tasarım aşamasında; henüz model metriği yok.

## Veri

[CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html): 5 günde kaydedilmiş
2.830.743 ağ akışı, 78 özellik, 15 etiket. Kayıtların %80'i normal trafik.
Repoda küçük bir tabakalı örnek (~14 bin satır) bulunur; tam veri
`scripts/download_data.py` ile indirilir.

## Pipeline

| Sekme | Ne yapar |
|---|---|
| 📂 Veri Yükleme | CSV / ZIP / Kaggle linki; dataset tespiti, SHA-256 doğrulama |
| 🧹 Temizleme | `inf` / `NaN` içeren satırları atar, feature bazında raporlar |
| 🏷️ Etiketleme | `binary_label` (0/1) ve `multi_label` (5 saldırı grubu) |
| ⚖️ Imbalance | Class weight'ler ve SMOTE kararı |
| 📊 Feature Grupları | 78 özellik → Paralel NN için 4 giriş (Flow, Packet, Time, Flags) |
| 🔀 Dağılım Kayması | Etiket kullanmadan, günler arası veri farkını ölçer |

## Öne çıkan bulgular

**Sınıf dengesizliği.** Nadir sınıflarda yalnızca class weight kullanmak eğitimi bozar:
DoS Hulk (231.073 örnek) = 1 alınırsa Heartbleed'in (11 örnek) ağırlığı ×21.007 olur.
Bu yüzden karar kuralı:

| Örnek sayısı | Strateji |
|---|---|
| < 50 | SMOTE zorunlu (en az 2.000 örneğe) |
| 50 – 2.000 | SMOTE + class weight |
| ≥ 2.000 | class weight |

### Dağılım kayması

Simülasyon: model **Pazartesi** (yalnızca normal trafik) verisiyle eğitilmiş, sonraki günler
"canlı" trafik gibi düşünülür. Her özellik için Pazartesi ile diğer gün arasındaki fark
**Kolmogorov-Smirnov (KS)** istatistiğiyle, etiket kullanılmadan ölçülür. Referans,
kendi içinde ikiye bölünerek bir **gürültü tabanı** elde edilir. Fikir: SafeML
(Aslansefat vd., 2020).

Örnek veride ortalama KS (Pazartesi referans):

| Gün | Yalnızca normal trafik | Tüm trafik |
|---|---:|---:|
| Gürültü tabanı | 0.019 | 0.019 |
| Çarşamba (DoS) | 0.024 | **0.135** |
| Perşembe öğleden sonra | **0.099** | 0.093 |
| Cuma sabah (Bot) | 0.033 | 0.032 |
| Cuma öğleden sonra (PortScan) | 0.038 | **0.253** |
| Cuma öğleden sonra (DDoS) | **0.147** | **0.252** |

- Yoğun saldırı günleri etiket görülmeden kayma olarak ortaya çıkıyor.
- Normal trafiğin kendisi de günden güne kayıyor; bu günlerde yanlış alarm riski artar.
- Nadir saldırılar (Bot, trafiğin ~%1'i) ortalama kaymada görünmüyor.

Kayma, modelin hata yapacağını kanıtlamaz; yalnızca verinin eğitimdekinden farklı
olduğunu gösterir. Bu sayılar örnek veriden alınmıştır.

📈 Grafikler ve ayrıntılı tablolar: [docs/drift/drift.md](docs/drift/drift.md)

## Çalıştırma

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run anomali.py
```

Sol panelden `data/sample/cicids2017/` içindeki CSV'leri yükleyin, sonra sekmeleri
sırayla çalıştırın.

## Dosyalar

```
anomali.py        Streamlit dashboard
drift.py          Dağılım kayması hesapları (KS, Wasserstein, gürültü tabanı)
i18n.py           Arayüz metinleri (TR / EN)
registry.py       Dataset config'leri ve dataset tespiti
ingest.py         İndirme, ZIP açma, doğrulama
datasets/         Dataset tanımları (.toml) ve ortak saldırı grupları
scripts/          Veri indirme ve örnek veri üretme
data/sample/      Örnek veri
```

## Sınırlılıklar

- Model ve model metrikleri henüz yok.
- CIC-IDS2017 laboratuvarda üretilmiş trafiktir; dağılım kayması analizi bir simülasyondur.
- Her saldırı türü belli bir günde kaydedildi; rastgele bölme yerine gün bazlı bölme de denenmeli.

## Yol haritası

- [ ] Train / test bölmesi, ölçekleme, SMOTE (yalnızca train üzerinde)
- [ ] Stage 1 Paralel NN ve Stage 2 Seri NN, inanç filtresi
- [ ] Kaymanın hatayı öngörüp öngörmediğinin kontrolü (kayma ve gerçek hata, gün bazında)
- [ ] Sınıf bazlı precision / recall / F1, PR-AUC
- [ ] İkinci dataset (UNSW-NB15) ile karşılaştırma

## Kaynaklar

- Sharafaldin, I., Lashkari, A. H., Ghorbani, A. A. *Toward Generating a New Intrusion Detection
  Dataset and Intrusion Traffic Characterization.* ICISSP 2018.
- Aslansefat, K., Sorokos, I., Whiting, D., Tavakoli Kolagari, R., Papadopoulos, Y. *SafeML: Safety
  Monitoring of Machine Learning Classifiers through Statistical Difference Measures.* IMBSA 2020.
- Chawla, N. V. et al. *SMOTE: Synthetic Minority Over-sampling Technique.* JAIR 16, 2002.

Veri seti bu repoya ait değildir; eğitim ve portfolyo amacıyla kullanılmıştır.

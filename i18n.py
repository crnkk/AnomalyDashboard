"""Dashboard UI text in Turkish and English.

Each key maps to (tr, en). Placeholders use str.format: t("key", lang, n=5).
Markdown (**bold**, *italic*) is allowed; HTML is not.
"""

LANGS = {"tr": "TR", "en": "EN"}

TEXT = {
    # ── General ─────────────────────────────────────────
    "page_title": ("Anomali Tespit", "Anomaly Detection"),
    "app_title": ("🛡️ Anomali Tespit", "🛡️ Anomaly Detection"),
    "app_caption": ("Veri hazırlama pipeline'ı", "Data preparation pipeline"),
    "header_title": ("🛡️ {title} Anomali Tespit Pipeline", "🛡️ {title} Anomaly Detection Pipeline"),
    "header_sub": ("Paralel + Seri Neural Network · {n} Saldırı Grubu · İnanç Filtresi",
                   "Parallel + Serial Neural Network · {n} Attack Groups · Confidence Filter"),
    "unknown_dataset": ("Bilinmeyen dataset", "Unknown dataset"),
    "normal": ("Normal", "Normal"),
    "anomaly": ("Anomali", "Anomaly"),
    "attack": ("Saldırı", "Attack"),

    # ── Sidebar ─────────────────────────────────────────
    "source": ("Veri kaynağı", "Data source"),
    "mode_upload": ("⬆️ Dosya yükle (CSV / ZIP)", "⬆️ Upload files (CSV / ZIP)"),
    "mode_url": ("🔗 Kaggle linki / URL", "🔗 Kaggle link / URL"),
    "uploader": ("CSV ya da ZIP dosyaları (en fazla {n})", "CSV or ZIP files (up to {n})"),
    "uploader_help": ("ZIP içindeki tüm CSV'ler açılır. Çok büyük veriler için "
                      "'Kaggle linki / URL' seçeneği daha hızlıdır.",
                      "All CSVs inside a ZIP are extracted. For very large data, "
                      "the 'Kaggle link / URL' option is faster."),
    "too_many_uploads": ("En fazla {n} dosya yüklenebilir; ilk {n} dosya kullanılıyor.",
                         "At most {n} files can be uploaded; using the first {n}."),
    "opening": ("{name} açılıyor:", "Opening {name}:"),
    "url_input": ("Kaggle linki ya da dosya URL'si", "Kaggle link or file URL"),
    "download": ("⬇️ İndir", "⬇️ Download"),
    "downloading": ("İndiriliyor:", "Downloading:"),
    "detecting": ("Dosyalar tanınıyor...", "Detecting files..."),
    "dataset_recognized": ("Tanınan dataset: **{title}**", "Detected dataset: **{title}**"),
    "dataset_unknown": ("Dataset tanınmadı. Etiket sütunu: **{label}**. "
                        "Kalıcı eşleme için `datasets/` altına bir .toml ekleyin.",
                        "Dataset not recognized. Label column: **{label}**. "
                        "Add a .toml under `datasets/` for a permanent mapping."),
    "too_many_csv": ("{n} CSV bulundu; aynı anda en fazla {max} tanesi seçilebilir.",
                     "{n} CSVs found; at most {max} can be selected at once."),
    "csv_files": ("CSV dosyaları", "CSV files"),
    "csv_files_help": ("Analize dahil edilecek dosyalar", "Files to include in the analysis"),
    "selected_size": ("Seçilen: {mb:,.0f} MB · işlerken gereken bellek ~{gb:,.1f} GB",
                      "Selected: {mb:,.0f} MB · memory needed while processing ~{gb:,.1f} GB"),
    "ram_warning": ("Bu seçim bilgisayarın belleğini ({gb:,.0f} GB) zorlayabilir. Daha az dosya seçin.",
                    "This selection may strain the computer's memory ({gb:,.0f} GB). Select fewer files."),
    "uploads_on_disk": ("🗑️ Yüklenen veriler ({gb:,.2f} GB)", "🗑️ Uploaded data ({gb:,.2f} GB)"),
    "uploads_caption": ("Diskte {n} kaynak var. {days} gün kullanılmayanlar ve toplam {max_gb:.0f} GB'ı "
                        "aşan kısım (en eski kullanılandan başlayarak) uygulama açılırken otomatik silinir.",
                        "{n} sources on disk. Sources unused for {days} days, and anything beyond {max_gb:.0f} GB "
                        "in total (least recently used first), are deleted automatically when the app starts."),
    "delete_this": ("Bu kaynağı sil", "Delete this source"),
    "delete_all": ("Tümünü sil", "Delete all"),
    "pipeline_title": ("### Pipeline aşamaları", "### Pipeline stages"),
    "pipeline_steps": ("1. 📂 **Veri Yükleme**\n2. 🧹 **Temizleme**\n3. 🏷️ **Etiketleme**\n"
                       "4. ⚖️ **Imbalance Analizi**\n5. 📊 **Feature Grupları**\n6. 🔀 **Dağılım Kayması**",
                       "1. 📂 **Data Loading**\n2. 🧹 **Cleaning**\n3. 🏷️ **Labeling**\n"
                       "4. ⚖️ **Imbalance Analysis**\n5. 📊 **Feature Groups**\n6. 🔀 **Distribution Shift**"),
    "cache_caption": ("Tüm aşamalar önbelleğe alınır. Seçim değişirse yeniden hesaplanır.",
                      "All stages are cached and recomputed when the selection changes."),

    # ── Tabs ────────────────────────────────────────────
    "tab_load": ("📂 Veri Yükleme", "📂 Data Loading"),
    "tab_clean": ("🧹 Temizleme", "🧹 Cleaning"),
    "tab_label": ("🏷️ Etiketleme", "🏷️ Labeling"),
    "tab_imbalance": ("⚖️ Imbalance", "⚖️ Imbalance"),
    "tab_features": ("📊 Feature Grupları", "📊 Feature Groups"),
    "tab_drift": ("🔀 Dağılım Kayması", "🔀 Distribution Shift"),

    # ── Tab 1: loading ──────────────────────────────────
    "load_header": ("Aşama 0 — Veri Yükleme", "Stage 0 — Data Loading"),
    "load_btn": ("🚀 Veriyi Yükle", "🚀 Load Data"),
    "reading_csv": ("CSV dosyaları okunuyor...", "Reading CSV files..."),
    "scanning": ("Dosyalar taranıyor...", "Scanning files..."),
    "loading_pct": ("Yükleniyor... %{p}", "Loading... {p}%"),
    "no_csv": ("❌ Yüklenecek CSV seçilmedi. Soldaki panelden dosya seçin.",
               "❌ No CSV selected. Choose files in the left panel."),
    "summary": ("#### Özet", "#### Summary"),
    "total_rows": ("Toplam kayıt", "Total records"),
    "loaded_files": ("Yüklenen dosya", "Loaded files"),
    "n_columns": ("Sütun sayısı", "Columns"),
    "missing_files": ("Eksik dosya", "Missing files"),
    "file_details": ("#### Dosya detayları", "#### File details"),
    "missing_files_box": ("⚠️ **Bulunamayan dosyalar:**", "⚠️ **Files not found:**"),
    "label_dist": ("#### Tüm veri sınıf dağılımı", "#### Class distribution (all data)"),
    "day_dist": ("#### Gün bazlı kayıt dağılımı", "#### Records per day"),
    "load_done": ("✅ Veri başarıyla yüklendi. \"Temizleme\" sekmesine geçebilirsiniz.",
                  "✅ Data loaded. Continue with the \"Cleaning\" tab."),
    "load_hint": ("ℹ️ Soldaki panelden veri kaynağını ve CSV dosyalarını seçin, sonra yukarıdaki butona tıklayın.",
                  "ℹ️ Choose a data source and CSV files in the left panel, then click the button above."),
    "col_file": ("Dosya", "File"),
    "col_day": ("Gün", "Day"),
    "col_rows": ("Kayıt", "Records"),
    "col_classes": ("Sınıflar", "Classes"),
    "col_labels": ("Etiketler", "Labels"),
    "col_label": ("Etiket", "Label"),
    "col_count": ("Sayı", "Count"),
    "col_ratio": ("Oran %", "Share %"),
    "col_type": ("Tür", "Type"),

    # ── Tab 2: cleaning ─────────────────────────────────
    "clean_header": ("Aşama 1 — Veri Temizleme", "Stage 1 — Data Cleaning"),
    "need_load": ("Önce **Veri Yükleme** sekmesinden veriyi yükleyin.",
                  "Load the data in the **Data Loading** tab first."),
    "clean_btn": ("🧹 Temizlemeyi Başlat", "🧹 Start Cleaning"),
    "cleaning": ("Inf ve NaN değerler temizleniyor...", "Removing inf and NaN values..."),
    "before_clean": ("Temizleme öncesi", "Before cleaning"),
    "after_clean": ("Temizleme sonrası", "After cleaning"),
    "dropped_rows": ("Silinen satır", "Dropped rows"),
    "data_loss": ("Veri kaybı", "Data loss"),
    "inf_dist": ("#### Inf değer dağılımı (feature bazlı)", "#### Inf values per feature"),
    "nan_dist": ("#### NaN değer dağılımı (feature bazlı)", "#### NaN values per feature"),
    "no_inf": ("Inf değer bulunamadı.", "No inf values found."),
    "no_nan": ("NaN değer bulunamadı.", "No NaN values found."),
    "col_inf": ("Inf Sayısı", "Inf count"),
    "col_nan": ("NaN Sayısı", "NaN count"),
    "preview": ("#### Temiz veriden ilk 5 satır önizleme", "#### First 5 rows of the cleaned data"),
    "clean_done": ("✅ Temizleme tamamlandı. \"Etiketleme\" sekmesine geçebilirsiniz.",
                   "✅ Cleaning done. Continue with the \"Labeling\" tab."),

    # ── Tab 3: labeling ─────────────────────────────────
    "label_header": ("Aşama 2 — Binary & Multi-class Etiketleme", "Stage 2 — Binary & Multi-class Labeling"),
    "need_clean": ("Önce **Temizleme** sekmesini çalıştırın.", "Run the **Cleaning** tab first."),
    "label_btn": ("🏷️ Etiketlemeyi Başlat", "🏷️ Start Labeling"),
    "labeling": ("Etiketler oluşturuluyor...", "Creating labels..."),
    "unmatched": ("❌ **Config'te eşlemesi olmayan etiketler**: {labels}  \n"
                  "`datasets/{ds}.toml` → `[labels]` altına ekleyin.",
                  "❌ **Labels without a mapping in the config**: {labels}  \n"
                  "Add them under `[labels]` in `datasets/{ds}.toml`."),
    "all_matched": ("✅ Tüm saldırı etiketleri gruplara başarıyla eşlendi.",
                    "✅ All attack labels were mapped to groups."),
    "binary_title": ("#### Binary etiket (Stage 1 — 1. Elek)", "#### Binary label (Stage 1 — first sieve)"),
    "multi_title": ("#### Multi-class etiket (Stage 2 — 2. Elek)", "#### Multi-class label (Stage 2 — second sieve)"),
    "col_label01": ("Etiket (0/1)", "Label (0/1)"),
    "col_desc": ("Açıklama", "Meaning"),
    "anomaly_low": ("⚠️ Anomali oranı **%{p:.3f}** → %1 altında! SMOTE zorunlu.",
                    "⚠️ Anomaly rate **{p:.3f}%** → below 1%! SMOTE required."),
    "anomaly_ok": ("ℹ️ Anomali oranı **%{p:.2f}** → class_weight yeterli.",
                   "ℹ️ Anomaly rate **{p:.2f}%** → class_weight is enough."),
    "col_group_id": ("Grup ID", "Group ID"),
    "col_group_name": ("Grup Adı", "Group name"),
    "col_strategy": ("Strateji", "Strategy"),
    "smote_required": ("🔴 SMOTE zorunlu", "🔴 SMOTE required"),
    "cw_careful": ("🟡 CW dikkat", "🟡 CW with care"),
    "group_map": ("#### Saldırı grubu haritası", "#### Attack group map"),
    "col_group": ("Grup", "Group"),
    "normal_unused": ("Normal (kullanılmaz)", "Normal (not used)"),

    # ── Tab 4: imbalance ────────────────────────────────
    "imb_header": ("Aşama 3 — Imbalance Analizi & Class Weight", "Stage 3 — Imbalance Analysis & Class Weight"),
    "need_label": ("Önce **Etiketleme** sekmesini çalıştırın.", "Run the **Labeling** tab first."),
    "binary_cw": ("#### Binary class weight (Stage 1)", "#### Binary class weight (Stage 1)"),
    "only_one_class": ("Seçilen veride sadece **{what}** trafik var; binary class weight hesaplanamaz. "
                       "Hem normal hem saldırı içeren dosyaları seçin.",
                       "The selected data contains only **{what}** traffic, so binary class weights cannot be "
                       "computed. Select files with both normal and attack traffic."),
    "only_normal": ("normal", "normal"),
    "only_attack": ("saldırı", "attack"),
    "w_normal": ("Normal ağırlığı (0)", "Normal weight (0)"),
    "w_anomaly": ("Anomali ağırlığı (1)", "Anomaly weight (1)"),
    "w_ratio": ("Ağırlık oranı (1/0)", "Weight ratio (1/0)"),
    "cw_formula": ("ℹ️ class_weight='balanced' formülü: **N_total / (N_classes × N_class_i)**.  \n"
                   "Anomali ağırlığı yüksekse model anomaliyi daha fazla önemser: kayıp fonksiyonunda daha çok cezalandırılır.",
                   "ℹ️ class_weight='balanced' formula: **N_total / (N_classes × N_class_i)**.  \n"
                   "A higher anomaly weight makes the model care more about anomalies: their errors cost more in the loss."),
    "day_imb": ("#### Gün bazlı imbalance özeti", "#### Imbalance per day"),
    "col_total": ("Toplam", "Total"),
    "col_anomaly_pct": ("Anomali %", "Anomaly %"),
    "col_status": ("Durum", "Status"),
    "st_smote": ("🔴 SMOTE", "🔴 SMOTE"),
    "st_cw": ("🟡 CW", "🟡 CW"),
    "st_balanced": ("🟢 Dengeli", "🟢 Balanced"),
    "multi_cw": ("#### Multi-class (Stage 2) class weight", "#### Multi-class (Stage 2) class weight"),
    "no_groups": ("Gruplara eşlenmiş saldırı etiketi yok (veride saldırı yok ya da dataset tanınmadı), "
                  "Stage 2 ağırlıkları hesaplanamaz.",
                  "No attack labels mapped to groups (no attacks in the data or dataset not recognized), "
                  "so Stage 2 weights cannot be computed."),
    "col_smote_needed": ("SMOTE gerekli?", "SMOTE needed?"),
    "yes": ("🔴 Evet", "🔴 Yes"),
    "no": ("🟢 Hayır", "🟢 No"),
    "smote_target": ("⚠️ **SMOTE hedefi:** 50'den az örnek içeren sınıflar (Heartbleed, Infiltration, SQLi) "
                     "için en az 2000 sentetik örnek üretilecek.",
                     "⚠️ **SMOTE target:** classes with fewer than 50 samples (Heartbleed, Infiltration, SQLi) "
                     "will be oversampled to at least 2000 synthetic samples."),
    "code_cw": ("Python kodu — class_weight hesaplama", "Python code — class_weight computation"),

    # ── Tab 5: feature groups ───────────────────────────
    "feat_header": ("Aşama 4 — Feature Gruplandırma (Paralel NN için)", "Stage 4 — Feature Grouping (for the parallel NN)"),
    "n_features": ("Toplam feature sayısı", "Total features"),
    "grp_flow": ("🌊 Paket 1 — Flow Stats", "🌊 Input 1 — Flow Stats"),
    "grp_packet": ("📦 Paket 2 — Packet Details", "📦 Input 2 — Packet Details"),
    "grp_time": ("⏱️ Paket 3 — Time Features", "⏱️ Input 3 — Time Features"),
    "grp_flag": ("🚩 Paket 4 — Flags & TCP", "🚩 Input 4 — Flags & TCP"),
    "n_feat_metric": ("{n} feature", "{n} features"),
    "col_dtype": ("Veri tipi", "Dtype"),
    "col_mean": ("Ortalama", "Mean"),
    "no_feat_in_group": ("Bu grupta eşleşen feature bulunamadı.", "No matching features in this group."),
    "all_features": ("#### Tüm feature listesi", "#### All features"),
    "code_feat": ("Python kodu — feature grupları ve index hazırlama", "Python code — feature groups and indices"),
    "prep_done": ("✅ Tüm ön işleme aşamaları tamamlandı. Bir sonraki adım: StandardScaler + train/test split + Keras model inşası.",
                  "✅ All preprocessing stages are done. Next: StandardScaler + train/test split + building the Keras model."),

    # ── Tab 6: distribution shift ───────────────────────
    "drift_header": ("Aşama 5 — Dağılım Kayması (etiketsiz güven izleme)",
                     "Stage 5 — Distribution Shift (label-free trust monitoring)"),
    "drift_intro": ("**Soru:** Etiketlerin bilinmediği canlı ortamda modelin kararlarına güvenebilir miyiz?\n\n"
                    "**İlk adım:** canlı verinin, modelin eğitildiği veriden ne kadar farklı olduğunu "
                    "**etiket kullanmadan** ölçmek. Veri eğitimdekinden belirgin şekilde farklıysa modelin "
                    "kararlarına temkinli yaklaşılmalı.\n\n"
                    "**Simülasyon:** referans gün (varsayılan Pazartesi, yalnızca normal trafik) modelin eğitildiği "
                    "dünya; sonraki günler \"canlı\" trafik.\n\n"
                    "**Fikir:** SafeML — Aslansefat vd., *Safety Monitoring of Machine Learning Classifiers through "
                    "Statistical Difference Measures*, IMBSA 2020.",
                    "**Question:** Can we trust a model's decisions in a live environment where labels are unknown?\n\n"
                    "**First step:** measure, **without using labels**, how different the live data is from the "
                    "data the model was trained on. If the data differs clearly from training, the model's "
                    "decisions should be treated with caution.\n\n"
                    "**Simulation:** the reference day (Monday by default, normal traffic only) is the world the "
                    "model was trained on; the following days are \"live\" traffic.\n\n"
                    "**Idea:** SafeML — Aslansefat et al., *Safety Monitoring of Machine Learning Classifiers through "
                    "Statistical Difference Measures*, IMBSA 2020."),
    "need_two_segments": ("Kıyas için en az iki gün/segment seçin (ör. Pazartesi + bir saldırı günü).",
                          "Select at least two days/segments to compare (e.g. Monday + an attack day)."),
    "ref_segment": ("Referans (eğitim) segmenti", "Reference (training) segment"),
    "traffic": ("Karşılaştırılan trafik", "Traffic compared"),
    "traffic_normal": ("Yalnızca normal trafik", "Normal traffic only"),
    "traffic_all": ("Tüm trafik (etiketsiz)", "All traffic (unlabeled)"),
    "traffic_help": ("Yalnızca normal: normal trafiğin kendisi günden güne değişiyor mu? "
                     "Tüm trafik: canlı sistemin etiket bilmeden gördüğü veri.",
                     "Normal only: does normal traffic itself change from day to day? "
                     "All traffic: what the live system sees without labels."),
    "max_rows": ("Segment başına en fazla satır", "Max rows per segment"),
    "max_rows_help": ("Büyük veride hız için rastgele örneklenir (seed=42).",
                      "Large data is randomly sampled for speed (seed=42)."),
    "threshold": ("Kayma eşiği (KS)", "Shift threshold (KS)"),
    "threshold_help": ("Bir feature, KS bu eşiği VE KS kritik değerini aşarsa 'kayan' sayılır.",
                       "A feature counts as 'shifted' if its KS exceeds this threshold AND the KS critical value."),
    "computing_drift": ("Kayma hesaplanıyor...", "Computing shift..."),
    "ref_too_small": ("Referans segmentte yeterli satır yok: {err}", "Not enough rows in the reference segment: {err}"),
    "noise_floor": ("Referans ↔ referans (gürültü tabanı)", "Reference ↔ reference (noise floor)"),
    "m_noise": ("Gürültü tabanı (ort. KS)", "Noise floor (mean KS)"),
    "m_top": ("En çok kayan segment", "Most shifted segment"),
    "m_top_delta": ("ort. KS {v:.3f}", "mean KS {v:.3f}"),
    "m_over_noise": ("Gürültünün 2 katını aşan segment", "Segments above 2× noise"),
    "seg_summary": ("#### Segment bazlı özet", "#### Summary per segment"),
    "col_segment": ("Segment", "Segment"),
    "col_n_ref": ("Referans n", "Reference n"),
    "col_n_tgt": ("Hedef n", "Target n"),
    "col_mean_ks": ("Ortalama KS", "Mean KS"),
    "col_median_ks": ("Medyan KS", "Median KS"),
    "col_ks_crit": ("KS kritik (α)", "KS critical (α)"),
    "col_n_shifted": ("Kayan feature", "Shifted features"),
    "col_top": ("En çok kayan", "Most shifted"),
    "col_wasserstein": ("Wasserstein (σ)", "Wasserstein (σ)"),
    "noise_caption": ("İlk satır referansın kendi içindeki iki rastgele yarısını karşılaştırır: aynı dağılımdan "
                      "gelen iki örneklem arasındaki doğal fark. Bir segmentin kayması ancak bu tabanın belirgin "
                      "şekilde üstündeyse anlamlıdır. KS kritik değeri α = 0.01 içindir.",
                      "The first row compares two random halves of the reference: the natural gap between two "
                      "samples of the same distribution. A segment's shift is meaningful only if it is clearly "
                      "above this floor. The KS critical value is for α = 0.01."),
    "mean_shift": ("#### Ortalama kayma", "#### Mean shift"),
    "top_features": ("#### En çok kayan 15 feature (KS)", "#### Top 15 shifted features (KS)"),
    "ecdf_title": ("#### Dağılımı gözle karşılaştır (ECDF)", "#### Compare distributions visually (ECDF)"),
    "ecdf_caption": ("KS, iki eğri arasındaki en büyük dikey uzaklıktır.",
                     "KS is the largest vertical gap between the two curves."),
    "target_segment": ("Hedef segment", "Target segment"),
    "cum_share": ("Birikimli oran", "Cumulative share"),
    "all_feats_for": ("Tüm feature'lar — {seg}", "All features — {seg}"),
    "drift_limits": ("⚠️ **Sınırlar:** Bu bir simülasyondur; CIC-IDS2017 laboratuvarda üretilmiş trafiktir. "
                     "Kayma, modelin hata yapacağını **kanıtlamaz**, yalnızca verinin eğitimdekinden farklı "
                     "olduğunu gösterir. Kaymanın gerçekten hatayı öngörüp öngörmediği, bir model eğitildikten "
                     "sonra etiketlerle kontrol edilecek (sonraki adım). Örnek veri küçük olduğundan gürültü "
                     "tabanı ve kritik değer tam veriye göre yüksektir.",
                     "⚠️ **Limits:** This is a simulation; CIC-IDS2017 is traffic generated in a lab. Shift does "
                     "**not prove** that the model will make errors, it only shows that the data differs from "
                     "training. Whether shift actually predicts errors will be checked with labels once a model "
                     "is trained (next step). With the small sample data, the noise floor and critical value are "
                     "higher than with the full data."),
}


def t(key, lang, **kwargs):
    tr, en = TEXT[key]
    text = en if lang == "en" else tr
    return text.format(**kwargs) if kwargs else text

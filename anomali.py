import streamlit as st
import pandas as pd
import numpy as np
import os
import glob
import time
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ingest  
import registry  
import drift  
import i18n  
import altair as alt  

# ── Sayfa ayarları ──────────────────────────────────────────────
st.set_page_config(
    page_title=i18n.t("page_title", st.session_state.get("lang", "tr")),
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
[data-testid="stMetricValue"] { font-size: 2rem !important; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    padding: 8px 20px;
    font-weight: 500;
}
.stage-header {
    background: linear-gradient(135deg, #0F6E56, #1D9E75);
    color: white;
    padding: 16px 24px;
    border-radius: 12px;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

# ── Dil seçimi (sayfanın en üstü) ───────────────────────────────
_, lang_col = st.columns([8, 1])
LANG = lang_col.radio("Dil / Language", list(i18n.LANGS), format_func=i18n.LANGS.get,
                      key="lang", horizontal=True, label_visibility="collapsed")

def t(key, **kwargs):
    return i18n.t(key, LANG, **kwargs)

# ══════════════════════════════════════════════════════
# Constants
# ══════════════════════════════════════════════════════
DROP_COLS = {'Label', 'binary_label', 'multi_label', 'day'}

# ══════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════
MODE_UPLOAD = "upload"
MODE_URL    = "url"
MAX_CSV     = 10    # aynı anda analize alınabilecek en fazla CSV
RAM_FACTOR  = 15    # ölçüm: 885 MB CSV, üç aşama boyunca ~13,6 GB tepe bellek

def total_ram_bytes():
    try:
        return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
    except (ValueError, OSError, AttributeError):
        return None

def progress_bar(text):
    """st.progress'i ingest modülünün progress(done, total) arayüzüne bağlar."""
    bar = st.progress(0.0, text=text)
    def update(done, total):
        if total:
            bar.progress(min(done / total, 1.0), text=f"{text} {done / 1e6:,.0f} / {total / 1e6:,.0f} MB")
        else:
            bar.progress(0.0, text=f"{text} {done / 1e6:,.0f} MB")
    return bar, update

@st.cache_data(show_spinner=False)
def detect_csvs(paths):
    """CSV dosyalarının hangi kayıtlı datasete ait olduğunu bulur (None = tanınmadı)."""
    first = Path(paths[0])
    columns = pd.read_csv(first, nrows=0).columns.tolist()

    def read_label_column(col):
        return pd.read_csv(first, usecols=lambda c: c.strip() == col, low_memory=False).iloc[:, 0]

    name = registry.detect_dataset([Path(p).name for p in paths], columns, read_label_column)
    return name, registry.guess_label_column(columns)

def reset_uploads():
    """Silme sonrası: oturumdaki yükleme kayıtlarını ve yükleme kutusunu sıfırlar."""
    for key in ['ingested', 'url_folder', 'data', 'load_log', 'missing', 'clean_data',
                'clean_stats', 'labeled_data', 'benign_unmatched', 'source_key']:
        st.session_state.pop(key, None)
    st.session_state['uploader_gen'] = st.session_state.get('uploader_gen', 0) + 1
    st.rerun()

def localized_title(meta, fallback):
    """Config'teki başlık: seçili dilde (title_en) varsa o, yoksa title."""
    return meta.get(f'title_{LANG}') or meta.get('title', fallback)

# Uygulama açılırken (oturum başına bir kez) eski ve fazla yüklemeleri temizle
if 'uploads_cleaned' not in st.session_state:
    ingest.cleanup_uploads()
    st.session_state['uploads_cleaned'] = True

with st.sidebar:
    st.title(t("app_title"))
    st.caption(t("app_caption"))
    st.divider()

    MODE = st.radio(t("source"), [MODE_UPLOAD, MODE_URL], format_func=lambda m: t(f"mode_{m}"), key="source_mode")
    csv_paths, MISSING, folders = [], [], []

    if MODE == MODE_UPLOAD:
        uploads = st.file_uploader(
            t("uploader", n=MAX_CSV),
            type=["csv", "zip"],
            accept_multiple_files=True,
            key=f"uploader_{st.session_state.get('uploader_gen', 0)}",
            help=t("uploader_help"),
        )
        uploads = uploads or []
        if len(uploads) > MAX_CSV:
            st.error(t("too_many_uploads", n=MAX_CSV))
            uploads = uploads[:MAX_CSV]
        ingested = st.session_state.setdefault('ingested', {})
        for up in uploads:
            if up.file_id not in ingested:
                bar, update = progress_bar(t("opening", name=up.name))
                try:
                    ingested[up.file_id] = str(ingest.ingest_file(up, up.name, progress=update))
                except (ingest.IngestError, zipfile.BadZipFile) as e:
                    st.error(f"{up.name}: {e}")
                    continue
                finally:
                    bar.empty()
            folders.append(Path(ingested[up.file_id]))
    else:
        url = st.text_input(t("url_input"),
                            placeholder="https://www.kaggle.com/datasets/sahip/dataset", key="url_input")
        if st.button(t("download"), use_container_width=True, disabled=not url.strip()):
            bar, update = progress_bar(t("downloading"))
            try:
                st.session_state['url_folder'] = (url.strip(), str(ingest.ingest_url(url, progress=update)))
            except ingest.IngestError as e:
                st.error(str(e))
            finally:
                bar.empty()
        saved = st.session_state.get('url_folder')
        if saved and saved[0] == url.strip():
            folders.append(Path(saved[1]))

    for folder in folders:
        ingest.touch(folder)

    seen = set()
    for folder in folders:
        for p in sorted(folder.glob("*.csv")):
            if p.name not in seen:
                seen.add(p.name)
                csv_paths.append(p)

    if csv_paths:
        with st.spinner(t("detecting")):
            name, guessed_label = detect_csvs(tuple(str(p) for p in csv_paths))
        if name:
            DATASET, CFG = name, registry.load_dataset(name)
            st.success(t("dataset_recognized", title=CFG['title']))
        else:
            DATASET, CFG = '_bilinmeyen', registry.generic_config(guessed_label)
            st.info(t("dataset_unknown", label=guessed_label))
    else:
        DATASET, CFG = '_bos', registry.generic_config('Label')

    def file_meta(fname):
        stem = Path(fname).stem.replace('.pcap_ISCX', '')
        return CFG['files'].get(fname, {'segment': stem, 'title': stem})

    if csv_paths:
        names = [p.name for p in csv_paths]
        if len(names) > MAX_CSV:
            st.warning(t("too_many_csv", n=len(names), max=MAX_CSV))
        selected = st.multiselect(
            t("csv_files"),
            names,
            default=names[:MAX_CSV],
            max_selections=MAX_CSV,
            format_func=lambda f: localized_title(file_meta(f), f),
            help=t("csv_files_help"),
            key="csv_selected",
        )
        SOURCES = [p for p in csv_paths if p.name in selected]

        size = sum(p.stat().st_size for p in SOURCES)
        need = size * RAM_FACTOR
        st.caption(t("selected_size", mb=size / 1e6, gb=need / 1e9))
        ram = total_ram_bytes()
        if ram and need > ram * 0.6:
            st.warning(t("ram_warning", gb=ram / 1e9))
    else:
        SOURCES = []

    uploads_on_disk = ingest.list_uploads()
    if uploads_on_disk:
        disk_total = sum(size for _, size, _, _ in uploads_on_disk)
        with st.expander(t("uploads_on_disk", gb=disk_total / 1e9)):
            st.caption(t("uploads_caption", n=len(uploads_on_disk), days=ingest.UPLOAD_MAX_AGE_DAYS,
                         max_gb=ingest.UPLOAD_MAX_BYTES / 1e9))
            del_current, del_all = st.columns(2)
            if del_current.button(t("delete_this"), disabled=not folders, use_container_width=True):
                for folder in folders:
                    ingest.delete_upload(folder)
                reset_uploads()
            if del_all.button(t("delete_all"), use_container_width=True):
                ingest.delete_all_uploads()
                reset_uploads()

    st.divider()
    st.markdown(t("pipeline_title"))
    st.markdown(t("pipeline_steps"))
    st.divider()
    st.caption(t("cache_caption"))

# ── Seçimden türetilen tablolar ─────────────────────────
FILE_MAP      = {p.name: file_meta(p.name)['segment'] for p in SOURCES}
DAY_LABELS    = {file_meta(p.name)['segment']: localized_title(file_meta(p.name), p.name) for p in SOURCES}
ATTACK_GROUPS = registry.label_group_ids(CFG)   # ham etiket → grup id (normal = -1)
GROUP_NAMES   = {g['id']: localized_title(g, str(g['id']))   # grup id → başlık (normal hariç)
                 for g in registry.load_taxonomy().values() if g['id'] >= 0}
LABEL_COL     = CFG['label_column']
NORMAL_LABELS = ([lbl for lbl, gid in ATTACK_GROUPS.items() if gid == -1]
                 or list(registry.NORMAL_LABEL_GUESSES))
DATASET_TITLE = CFG['title'] if DATASET not in ('_bilinmeyen', '_bos') else t("unknown_dataset")

# Seçim değişince önceki aşamaların sonuçlarını unut
SOURCE_KEY = f"{DATASET}:" + "|".join(f"{p.resolve()}@{p.stat().st_mtime_ns}" for p in SOURCES)
if st.session_state.get('source_key') != SOURCE_KEY:
    for key in ['data', 'load_log', 'missing', 'clean_data', 'clean_stats',
                'labeled_data', 'benign_unmatched']:
        st.session_state.pop(key, None)
    st.session_state['source_key'] = SOURCE_KEY

# ══════════════════════════════════════════════════════
# YARDIMCI FONKSİYONLAR
# ══════════════════════════════════════════════════════
def safe_map(label):
    return ATTACK_GROUPS.get(label, -1)

def color_ratio(ratio):
    if ratio < 1:
        return "🔴"
    elif ratio < 5:
        return "🟠"
    elif ratio < 20:
        return "🟡"
    else:
        return "🟢"

@st.cache_data(show_spinner=False)
def load_data(source_key, _sources):
    """_sources: CSV yolları. Önbellek anahtarı source_key (dataset + yollar + değişme zamanı).
    load_log dilden bağımsız anahtarlar kullanır; ekranda çevrilir."""
    frames = []
    load_log = []

    for path in _sources:
        fname = path.name
        df = pd.read_csv(path, encoding='utf-8', low_memory=False)
        df.columns = df.columns.str.strip()
        if LABEL_COL not in df.columns:
            raise ValueError(f"{fname}: label column '{LABEL_COL}' not found")
        if LABEL_COL != 'Label':
            df = df.drop(columns=['Label'], errors='ignore').rename(columns={LABEL_COL: 'Label'})
        df['Label'] = registry.normalize_labels(df['Label'], CFG)
        day_tag = FILE_MAP[fname]
        df['day'] = day_tag
        classes = df['Label'].unique().tolist()
        load_log.append({
            'file': fname.replace('.pcap_ISCX.csv', ''),
            'segment': day_tag,
            'rows': len(df),
            'classes': len(classes),
            'labels': ', '.join(sorted(classes))
        })
        frames.append(df)

    if not frames:
        return None, load_log

    data = pd.concat(frames, ignore_index=True)
    return data, load_log

@st.cache_data(show_spinner=False)
def clean_data(data_hash, _data):
    before = len(_data)
    df = _data.copy()
    df.replace([np.inf, -np.inf], np.nan, inplace=True)

    inf_counts = (_data.isin([np.inf, -np.inf])).sum()
    nan_counts = _data.isna().sum()

    df.dropna(inplace=True)
    after = len(df)
    dropped = before - after
    return df, before, after, dropped, inf_counts, nan_counts

@st.cache_data(show_spinner=False)
def label_data(data_hash, _data):
    df = _data.copy()
    df['binary_label'] = (~df['Label'].isin(NORMAL_LABELS)).astype(int)
    df['multi_label']  = df['Label'].apply(safe_map)

    # Config'te [labels] altında olmayan etiketler (yeni dataset eklerken buradan görülür)
    benign_unmatched = sorted(set(df['Label'].unique()) - set(ATTACK_GROUPS))

    return df, benign_unmatched

# ══════════════════════════════════════════════════════
# BAŞLIK
# ══════════════════════════════════════════════════════
st.markdown(f"""
<div class="stage-header">
    <h1 style="margin:0;font-size:1.8rem">{t("header_title", title=DATASET_TITLE)}</h1>
    <p style="margin:4px 0 0;opacity:0.85">{t("header_sub", n=len(GROUP_NAMES))}</p>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════
# SEKMELİ GÖRÜNÜM
# ══════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    t("tab_load"),
    t("tab_clean"),
    t("tab_label"),
    t("tab_imbalance"),
    t("tab_features"),
    t("tab_drift"),
])

# ══════════════════════════════════════════════════════
# TAB 1: VERİ YÜKLEME
# ══════════════════════════════════════════════════════
with tab1:
    st.subheader(t("load_header"))

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        load_btn = st.button(t("load_btn"), type="primary", use_container_width=True,
                             disabled=not SOURCES)

    if load_btn or 'data' in st.session_state:

        if 'data' not in st.session_state or load_btn:
            with st.spinner(t("reading_csv")):
                progress = st.progress(0, text=t("scanning"))
                data, load_log = load_data(SOURCE_KEY, SOURCES)
                missing = MISSING
                for i in range(100):
                    time.sleep(0.005)
                    progress.progress(i + 1, text=t("loading_pct", p=i + 1))
                progress.empty()

            if data is None:
                st.error(t("no_csv"))
                st.stop()

            st.session_state['data']     = data
            st.session_state['load_log'] = load_log
            st.session_state['missing']  = missing

        data     = st.session_state['data']
        load_log = st.session_state['load_log']
        missing  = st.session_state['missing']

        # Özet metrikler
        st.markdown(t("summary"))
        m1, m2, m3, m4 = st.columns(4)
        m1.metric(t("total_rows"), f"{len(data):,}")
        m2.metric(t("loaded_files"), len(load_log))
        m3.metric(t("n_columns"), len(data.columns))
        m4.metric(t("missing_files"), len(missing))

        # Yükleme logu
        st.markdown(t("file_details"))
        log_df = pd.DataFrame(load_log)
        if len(log_df):
            log_df['segment'] = log_df['segment'].map(lambda s: DAY_LABELS.get(s, s))
            log_df = log_df.rename(columns={
                'file': t("col_file"), 'segment': t("col_day"), 'rows': t("col_rows"),
                'classes': t("col_classes"), 'labels': t("col_labels"),
            })
        st.dataframe(log_df, use_container_width=True, hide_index=True)

        # Eksik dosyalar
        if missing:
            st.warning(t("missing_files_box") + "\n" + "\n".join(f"- {f}" for f in missing))

        # Genel Label dağılımı
        st.markdown(t("label_dist"))
        label_counts = data['Label'].value_counts().reset_index()
        label_counts.columns = [t("col_label"), t("col_count")]
        label_counts[t("col_ratio")] = (label_counts[t("col_count")] / len(data) * 100).round(3)
        label_counts[t("col_type")] = label_counts[t("col_label")].apply(
            lambda x: f'🟢 {t("normal")}' if x in NORMAL_LABELS else f'🔴 {t("attack")}'
        )
        st.dataframe(label_counts, use_container_width=True, hide_index=True)

        # Gün bazlı dağılım grafiği
        st.markdown(t("day_dist"))
        day_counts = data.groupby('day').agg(
            normal=('Label', lambda x: x.isin(NORMAL_LABELS).sum()),
            attack=('Label', lambda x: (~x.isin(NORMAL_LABELS)).sum())
        ).reset_index()
        day_counts[t("col_day")] = day_counts['day'].map(DAY_LABELS)
        day_counts = day_counts.rename(columns={'normal': t("normal"), 'attack': t("attack")})
        st.bar_chart(day_counts.set_index(t("col_day"))[[t("normal"), t("attack")]])

        st.success(t("load_done"))
    else:
        st.info(t("load_hint"))

# ══════════════════════════════════════════════════════
# TAB 2: TEMİZLEME
# ══════════════════════════════════════════════════════
with tab2:
    st.subheader(t("clean_header"))

    if 'data' not in st.session_state:
        st.warning(t("need_load"))
        st.stop()

    raw_data = st.session_state['data']

    clean_btn = st.button(t("clean_btn"), type="primary")

    if clean_btn or 'clean_data' in st.session_state:
        if 'clean_data' not in st.session_state or clean_btn:
            with st.spinner(t("cleaning")):
                data_hash = f"{SOURCE_KEY}:{len(raw_data)}"
                clean, before, after, dropped, inf_counts, nan_counts = clean_data(data_hash, raw_data)
                st.session_state['clean_data'] = clean
                st.session_state['clean_stats'] = (before, after, dropped, inf_counts, nan_counts)

        clean = st.session_state['clean_data']
        before, after, dropped, inf_counts, nan_counts = st.session_state['clean_stats']

        # Metrikler
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(t("before_clean"), f"{before:,}")
        c2.metric(t("after_clean"), f"{after:,}")
        c3.metric(t("dropped_rows"), f"{dropped:,}",
                  delta=f"-{dropped/before*100:.2f}%", delta_color="inverse")
        c4.metric(t("data_loss"), f"{dropped/before*100:.3f}%")

        st.divider()

        col_inf, col_nan = st.columns(2)

        with col_inf:
            st.markdown(t("inf_dist"))
            inf_df = inf_counts[inf_counts > 0].reset_index()
            if len(inf_df) > 0:
                inf_df.columns = ['Feature', t("col_inf")]
                st.dataframe(inf_df, use_container_width=True, hide_index=True)
            else:
                st.success(t("no_inf"))

        with col_nan:
            st.markdown(t("nan_dist"))
            nan_df = nan_counts[nan_counts > 0].reset_index()
            if len(nan_df) > 0:
                nan_df.columns = ['Feature', t("col_nan")]
                st.dataframe(nan_df, use_container_width=True, hide_index=True)
            else:
                st.success(t("no_nan"))

        st.divider()
        st.markdown(t("preview"))
        st.dataframe(clean.head(), use_container_width=True)

        st.success(t("clean_done"))

# ══════════════════════════════════════════════════════
# TAB 3: ETİKETLEME
# ══════════════════════════════════════════════════════
with tab3:
    st.subheader(t("label_header"))

    if 'clean_data' not in st.session_state:
        st.warning(t("need_clean"))
        st.stop()

    clean = st.session_state['clean_data']

    label_btn = st.button(t("label_btn"), type="primary")

    if label_btn or 'labeled_data' in st.session_state:
        if 'labeled_data' not in st.session_state or label_btn:
            with st.spinner(t("labeling")):
                data_hash = f"{SOURCE_KEY}:{len(clean)}"
                labeled, benign_unmatched = label_data(data_hash, clean)
                st.session_state['labeled_data']       = labeled
                st.session_state['benign_unmatched']   = benign_unmatched

        labeled           = st.session_state['labeled_data']
        benign_unmatched  = st.session_state['benign_unmatched']

        # Eşleşmeyen etiketler
        if benign_unmatched:
            st.error(t("unmatched", labels=", ".join(benign_unmatched), ds=DATASET))
        else:
            st.success(t("all_matched"))

        st.divider()

        col_bin, col_multi = st.columns(2)

        with col_bin:
            st.markdown(t("binary_title"))
            bin_counts = labeled['binary_label'].value_counts().reset_index()
            bin_counts.columns = [t("col_label01"), t("col_count")]
            bin_counts[t("col_desc")] = bin_counts[t("col_label01")].map(
                {0: f'🟢 {t("normal")}', 1: f'🔴 {t("anomaly")}'})
            bin_counts[t("col_ratio")] = (bin_counts[t("col_count")] / len(labeled) * 100).round(3)
            st.dataframe(bin_counts, use_container_width=True, hide_index=True)

            anomali_oran = labeled['binary_label'].mean() * 100
            if anomali_oran < 1:
                st.error(t("anomaly_low", p=anomali_oran))
            else:
                st.info(t("anomaly_ok", p=anomali_oran))

        with col_multi:
            st.markdown(t("multi_title"))
            multi_counts = (
                labeled[labeled['binary_label'] == 1]['multi_label']
                .value_counts().reset_index()
            )
            multi_counts.columns = [t("col_group_id"), t("col_count")]
            multi_counts[t("col_group_name")] = multi_counts[t("col_group_id")].map(GROUP_NAMES)
            multi_counts[t("col_ratio")] = (multi_counts[t("col_count")] /
                                            multi_counts[t("col_count")].sum() * 100).round(2)
            multi_counts[t("col_strategy")] = multi_counts[t("col_count")].apply(
                lambda x: t("smote_required") if x < 50
                else (t("cw_careful") if x < 2000 else '🟢 class_weight')
            )
            st.dataframe(multi_counts.sort_values(t("col_group_id")),
                         use_container_width=True, hide_index=True)

        st.divider()
        st.markdown(t("group_map"))
        group_table = pd.DataFrame([
            {t("col_group"): k, 'ID': v, t("col_group_name"): GROUP_NAMES.get(v, t("normal_unused"))}
            for k, v in ATTACK_GROUPS.items()
        ])
        st.dataframe(group_table, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════
# TAB 4: IMBALANCE ANALİZİ
# ══════════════════════════════════════════════════════
with tab4:
    st.subheader(t("imb_header"))

    if 'labeled_data' not in st.session_state:
        st.warning(t("need_label"))
        st.stop()

    labeled = st.session_state['labeled_data']

    from sklearn.utils.class_weight import compute_class_weight

    st.markdown(t("binary_cw"))

    y_bin = labeled['binary_label'].values
    if len(np.unique(y_bin)) < 2:
        only = t("only_normal") if y_bin.max() == 0 else t("only_attack")
        st.info(t("only_one_class", what=only))
    else:
        w = compute_class_weight('balanced', classes=np.array([0, 1]), y=y_bin)
        cw_bin = {0: float(w[0]), 1: float(w[1])}

        cw1, cw2, cw3 = st.columns(3)
        cw1.metric(t("w_normal"), f"{cw_bin[0]:.4f}")
        cw2.metric(t("w_anomaly"), f"{cw_bin[1]:.4f}")
        cw3.metric(t("w_ratio"), f"{cw_bin[1]/cw_bin[0]:.1f}x")

    st.info(t("cw_formula"))

    st.divider()
    st.markdown(t("day_imb"))

    day_imbalance = []
    for day_tag in FILE_MAP.values():
        if day_tag not in labeled['day'].values:
            continue
        sub = labeled[labeled['day'] == day_tag]
        total = len(sub)
        normal = (sub['binary_label'] == 0).sum()
        atk    = (sub['binary_label'] == 1).sum()
        ratio  = atk / total * 100
        day_imbalance.append({
            t("col_day"): DAY_LABELS.get(day_tag, day_tag),
            t("col_total"): total,
            t("normal"): normal,
            t("attack"): atk,
            t("col_anomaly_pct"): round(ratio, 3),
            t("col_status"): (t("st_smote") if ratio < 1 and atk > 0
                              else (t("st_cw") if ratio < 5
                                    else (t("st_balanced") if ratio > 40 else t("st_cw")))),
        })
    imb_df = pd.DataFrame(day_imbalance)
    st.dataframe(imb_df, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown(t("multi_cw"))

    y_mul_only = labeled[labeled['binary_label'] == 1]['multi_label'].values
    y_mul_only = y_mul_only[y_mul_only >= 0].astype(int)   # -1 (normal) çıkar
    existing_classes = np.unique(y_mul_only)               # gerçekte var olan sınıflar
    if len(existing_classes) == 0:
        st.info(t("no_groups"))
        cw_mul = {}
    else:
        w_mul = compute_class_weight('balanced', classes=existing_classes, y=y_mul_only)
        cw_mul = {int(cls): float(w) for cls, w in zip(existing_classes, w_mul)}

    cw_df = pd.DataFrame([
        {
            t("col_group_id"): k,
            t("col_group_name"): GROUP_NAMES.get(k, '?'),
            t("col_count"): int((y_mul_only == k).sum()),
            'Class Weight': round(v, 4),
            t("col_smote_needed"): t("yes") if (y_mul_only == k).sum() < 50 else t("no"),
        }
        for k, v in cw_mul.items()
    ])
    st.dataframe(cw_df, use_container_width=True, hide_index=True)

    st.warning(t("smote_target"))

    with st.expander(t("code_cw")):
        st.code("""
from sklearn.utils.class_weight import compute_class_weight
import numpy as np

# Binary (Stage 1)
w = compute_class_weight('balanced', classes=np.array([0,1]), y=y_bin)
class_weight_s1 = {0: float(w[0]), 1: float(w[1])}

# Multi-class (Stage 2 — anomalies only)
y_mul_only = y_mul[y_bin == 1].astype(int)
w_mul = compute_class_weight('balanced', classes=np.arange(5), y=y_mul_only)
class_weight_s2 = {i: float(w_mul[i]) for i in range(5)}
        """, language='python')

# ══════════════════════════════════════════════════════
# TAB 5: FEATURE GRUPLARI
# ══════════════════════════════════════════════════════
with tab5:
    st.subheader(t("feat_header"))

    if 'labeled_data' not in st.session_state:
        st.warning(t("need_label"))
        st.stop()

    labeled = st.session_state['labeled_data']
    feature_cols = [c for c in labeled.columns if c not in DROP_COLS]

    st.metric(t("n_features"), len(feature_cols))

    # Feature grupları
    FLOW_NAMES = [
        'Flow Duration', 'Flow Bytes/s', 'Flow Packets/s',
        'Flow IAT Mean', 'Flow IAT Std', 'Flow IAT Max', 'Flow IAT Min',
        'Fwd IAT Total', 'Fwd IAT Mean', 'Fwd IAT Std', 'Fwd IAT Max', 'Fwd IAT Min',
        'Bwd IAT Total', 'Bwd IAT Mean', 'Bwd IAT Std', 'Bwd IAT Max', 'Bwd IAT Min',
    ]
    PACKET_NAMES = [
        'Total Fwd Packets', 'Total Backward Packets',
        'Total Length of Fwd Packets', 'Total Length of Bwd Packets',
        'Fwd Packet Length Max', 'Fwd Packet Length Min',
        'Fwd Packet Length Mean', 'Fwd Packet Length Std',
        'Bwd Packet Length Max', 'Bwd Packet Length Min',
        'Bwd Packet Length Mean', 'Bwd Packet Length Std',
        'Min Packet Length', 'Max Packet Length',
        'Packet Length Mean', 'Packet Length Std', 'Packet Length Variance',
        'Average Packet Size', 'Avg Fwd Segment Size', 'Avg Bwd Segment Size',
    ]
    TIME_NAMES = [
        'Active Mean', 'Active Std', 'Active Max', 'Active Min',
        'Idle Mean', 'Idle Std', 'Idle Max', 'Idle Min',
    ]
    FLAG_NAMES = [
        'Fwd PSH Flags', 'Bwd PSH Flags', 'Fwd URG Flags', 'Bwd URG Flags',
        'FIN Flag Count', 'SYN Flag Count', 'RST Flag Count', 'PSH Flag Count',
        'ACK Flag Count', 'URG Flag Count', 'CWE Flag Count', 'ECE Flag Count',
        'Down/Up Ratio',
        'Subflow Fwd Packets', 'Subflow Fwd Bytes',
        'Subflow Bwd Packets', 'Subflow Bwd Bytes',
    ]

    def safe_subset(req, avail):
        return [f for f in req if f in avail]

    flow_feats   = safe_subset(FLOW_NAMES,   feature_cols)
    packet_feats = safe_subset(PACKET_NAMES, feature_cols)
    time_feats   = safe_subset(TIME_NAMES,   feature_cols)
    flag_feats   = safe_subset(FLAG_NAMES,   feature_cols)
    used = set(flow_feats + packet_feats + time_feats + flag_feats)
    remaining = [f for f in feature_cols if f not in used]
    packet_feats = packet_feats + remaining  # geri kalanları packet'e ekle

    groups = {
        t("grp_flow"):   flow_feats,
        t("grp_packet"): packet_feats,
        t("grp_time"):   time_feats,
        t("grp_flag"):   flag_feats,
    }

    # Özet
    g1, g2, g3, g4 = st.columns(4)
    cols_list = [g1, g2, g3, g4]
    for col, (gname, gfeats) in zip(cols_list, groups.items()):
        col.metric(gname.split('—')[1].strip(), t("n_feat_metric", n=len(gfeats)))

    st.divider()

    for gname, gfeats in groups.items():
        with st.expander(f"{gname} ({t('n_feat_metric', n=len(gfeats))})"):
            if gfeats:
                feat_df = pd.DataFrame({
                    'Feature': gfeats,
                    t("col_dtype"): [str(labeled[f].dtype) for f in gfeats],
                    'Min': [labeled[f].min() for f in gfeats],
                    'Max': [labeled[f].max() for f in gfeats],
                    t("col_mean"): [labeled[f].mean() for f in gfeats],
                    'Std': [labeled[f].std() for f in gfeats],
                })
                st.dataframe(feat_df.round(4), use_container_width=True, hide_index=True)
            else:
                st.info(t("no_feat_in_group"))

    st.divider()
    st.markdown(t("all_features"))
    all_feat_df = pd.DataFrame({
        'Feature': feature_cols,
        t("col_group"): [
            'Flow' if f in flow_feats else
            'Time' if f in time_feats else
            'Flag' if f in flag_feats else
            'Packet'
            for f in feature_cols
        ],
        'Dtype': [str(labeled[f].dtype) for f in feature_cols],
    })
    st.dataframe(all_feat_df, use_container_width=True, hide_index=True)

    with st.expander(t("code_feat")):
        st.code("""
def safe_idx(names, all_cols):
    return [all_cols.index(n) for n in names if n in all_cols]

idx_flow   = safe_idx(flow_feats,   feature_cols)
idx_packet = safe_idx(packet_feats, feature_cols)
idx_time   = safe_idx(time_feats,   feature_cols)
idx_flag   = safe_idx(flag_feats,   feature_cols)

X_flow   = X_scaled[:, idx_flow]
X_packet = X_scaled[:, idx_packet]
X_time   = X_scaled[:, idx_time]
X_flag   = X_scaled[:, idx_flag]

# Input of the parallel NN:
model_s1.fit(
    [X_flow, X_packet, X_time, X_flag], y_bin,
    class_weight=class_weight_s1
)
        """, language='python')

    st.success(t("prep_done"))

# ══════════════════════════════════════════════════════
# TAB 6: DAĞILIM KAYMASI
# ══════════════════════════════════════════════════════
@st.cache_data(show_spinner=False)
def compute_drift(key, _labeled, features, ref_segment, segments, normal_only, max_rows, threshold):
    """key: önbellek anahtarı (veri + ayarlar). _labeled önbellek anahtarına girmez."""
    return drift.shift_by_segment(_labeled, list(features), ref_segment, list(segments),
                                  normal_only=normal_only, max_rows=max_rows, threshold=threshold)

with tab6:
    st.subheader(t("drift_header"))
    st.info(t("drift_intro"))

    if 'labeled_data' not in st.session_state:
        st.warning(t("need_label"))
    else:
        labeled = st.session_state['labeled_data']
        drift_feats = tuple(c for c in labeled.columns
                            if c not in DROP_COLS and pd.api.types.is_numeric_dtype(labeled[c]))
        segments = tuple(s for s in dict.fromkeys(FILE_MAP.values()) if s in set(labeled['day']))

        def seg_name(s):
            return t("noise_floor") if s == drift.NOISE_FLOOR else DAY_LABELS.get(s, s)

        if len(segments) < 2:
            st.info(t("need_two_segments"))
        else:
            c1, c2 = st.columns(2)
            ref_seg = c1.selectbox(
                t("ref_segment"), segments,
                index=segments.index('monday') if 'monday' in segments else 0,
                format_func=seg_name, key="drift_ref")
            normal_only = c2.radio(
                t("traffic"), [True, False],
                format_func=lambda v: t("traffic_normal") if v else t("traffic_all"),
                help=t("traffic_help"), key="drift_normal_only")
            c3, c4 = st.columns(2)
            max_rows = c3.number_input(t("max_rows"), 1_000, 500_000, 50_000, 1_000,
                                       help=t("max_rows_help"), key="drift_max_rows")
            threshold = c4.slider(t("threshold"), 0.05, 0.5, 0.10, 0.05, help=t("threshold_help"),
                                  key="drift_threshold")

            key = f"{SOURCE_KEY}:{len(labeled)}:{ref_seg}:{normal_only}:{max_rows}:{threshold}"
            try:
                with st.spinner(t("computing_drift")):
                    summary, matrix, per_feature = compute_drift(
                        key, labeled, drift_feats, ref_seg, segments, normal_only, int(max_rows), threshold)
            except ValueError as e:
                st.error(t("ref_too_small", err=e))
                summary = None

            if summary is not None:
                noise = summary.iloc[0]
                rest = summary.iloc[1:]
                m1, m2, m3 = st.columns(3)
                m1.metric(t("m_noise"), f"{noise['mean_ks']:.3f}")
                if len(rest):
                    top = rest.loc[rest['mean_ks'].idxmax()]
                    m2.metric(t("m_top"), seg_name(top['segment']),
                              t("m_top_delta", v=top['mean_ks']), delta_color="off")
                    m3.metric(t("m_over_noise"),
                              f"{int((rest['mean_ks'] > 2 * noise['mean_ks']).sum())} / {len(rest)}")

                st.markdown(t("seg_summary"))
                view = summary.assign(segment=summary['segment'].map(seg_name)).rename(columns={
                    'segment': t("col_segment"), 'n_ref': t("col_n_ref"), 'n_tgt': t("col_n_tgt"),
                    'mean_ks': t("col_mean_ks"), 'median_ks': t("col_median_ks"),
                    'ks_crit': t("col_ks_crit"), 'n_shifted': t("col_n_shifted"), 'top': t("col_top"),
                })
                st.dataframe(
                    view, use_container_width=True, hide_index=True,
                    column_config={
                        t("col_mean_ks"): st.column_config.ProgressColumn(format="%.3f", min_value=0, max_value=1),
                        t("col_median_ks"): st.column_config.NumberColumn(format="%.3f"),
                        t("col_ks_crit"): st.column_config.NumberColumn(format="%.3f"),
                    })
                st.caption(t("noise_caption"))

                st.markdown(t("mean_shift"))
                chart_df = view[[t("col_segment"), t("col_mean_ks")]].set_axis(['segment', 'mean_ks'], axis=1)
                st.altair_chart(
                    alt.Chart(chart_df).mark_bar().encode(
                        x=alt.X('mean_ks:Q', title=t("col_mean_ks"),
                                scale=alt.Scale(domain=[0, max(0.3, chart_df['mean_ks'].max())])),
                        y=alt.Y('segment:N', sort=None, title=None),
                        tooltip=[alt.Tooltip('segment:N', title=t("col_segment")),
                                 alt.Tooltip('mean_ks:Q', title=t("col_mean_ks"), format='.3f')],
                    ) + alt.Chart(pd.DataFrame({'x': [noise['mean_ks']]})).mark_rule(
                        strokeDash=[4, 4]).encode(x='x:Q'),
                    use_container_width=True)

                st.markdown(t("top_features"))
                ranked = matrix.drop(columns=[drift.NOISE_FLOOR]).max(axis=1).sort_values(ascending=False)
                top_feats = matrix.loc[ranked.index[:15]].rename(columns=seg_name)
                st.dataframe(
                    top_feats, use_container_width=True,
                    column_config={c: st.column_config.ProgressColumn(c, format="%.2f", min_value=0, max_value=1)
                                   for c in top_feats.columns})

                st.markdown(t("ecdf_title"))
                st.caption(t("ecdf_caption"))
                e1, e2 = st.columns(2)
                feat = e1.selectbox("Feature", list(ranked.index), key="drift_feature")
                targets = [s for s in segments if s != ref_seg]
                tgt_seg = e2.selectbox(t("target_segment"), targets, format_func=seg_name, key="drift_target")
                base = labeled[labeled['binary_label'] == 0] if normal_only else labeled
                ecdf = drift.ecdf_frame(base.loc[base['day'] == ref_seg, feat],
                                        base.loc[base['day'] == tgt_seg, feat],
                                        seg_name(ref_seg), seg_name(tgt_seg))
                st.altair_chart(
                    alt.Chart(ecdf).mark_line(interpolate='step-after').encode(
                        x=alt.X('value:Q', title=feat), y=alt.Y('ecdf:Q', title=t("cum_share")),
                        color=alt.Color('series:N', title=None)),
                    use_container_width=True)

                with st.expander(t("all_feats_for", seg=seg_name(tgt_seg))):
                    pf = per_feature.get(tgt_seg, pd.DataFrame(columns=['feature', 'ks', 'wasserstein_sigma']))
                    st.dataframe(pf.round(4).rename(columns={
                        'feature': 'Feature', 'ks': 'KS', 'wasserstein_sigma': t("col_wasserstein")}),
                        use_container_width=True, hide_index=True)

                st.warning(t("drift_limits"))

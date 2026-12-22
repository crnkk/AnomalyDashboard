#!/usr/bin/env python3
"""Dağılım kayması raporu üretir: docs/drift/drift.md + PNG grafikler.

Dashboard'daki "Dağılım Kayması" sekmesiyle aynı hesapları (drift.py) kullanır.

    python scripts/drift_report.py cicids2017              # örnek veri
    python scripts/drift_report.py cicids2017 --full       # data/raw/ altındaki tam veri
"""
import argparse
import sys
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt 
from matplotlib.colors import LinearSegmentedColormap  
import numpy as np  
import pandas as pd 

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import drift  
import registry  
BLUE, ORANGE = "#257de0", "#f47230"
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e5e5e5"
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#f4f8fd", "#9dc8f7", "#338ced", "#1757ac", "#0e3d7e"])

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT_2,
    "xtick.color": TEXT_2, "ytick.color": TEXT_2, "text.color": TEXT,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150,
})


def load(dataset, src):
    cfg = registry.load_dataset(dataset)
    frames, titles = [], {}
    for name, meta in cfg["files"].items():
        path = src / name
        if not path.exists():
            continue
        df = pd.read_csv(path, low_memory=False)
        df.columns = df.columns.str.strip()
        df["Label"] = registry.normalize_labels(df[cfg["label_column"]], cfg)
        df["day"] = meta["segment"]
        titles[meta["segment"]] = meta.get("title", meta["segment"])
        frames.append(df)
    if not frames:
        sys.exit(f"{src} altında {dataset} dosyası bulunamadı.")
    data = pd.concat(frames, ignore_index=True)
    before = len(data)
    data = data.replace([np.inf, -np.inf], np.nan).dropna()
    normal = [lbl for lbl, gid in registry.label_group_ids(cfg).items() if gid == -1]
    data["binary_label"] = (~data["Label"].isin(normal)).astype(int)
    feats = [c for c in data.columns if c not in {"Label", "binary_label", "day"}
             and pd.api.types.is_numeric_dtype(data[c])]
    return cfg, data, feats, titles, before - len(data)


def short(title):
    return title.replace("öğleden sonra", "ö.s.")


def plot_mean_ks(s_norm, s_all, titles, path):
    segs = list(s_norm["segment"][1:])
    y = np.arange(len(segs))
    h = 0.38
    fig, ax = plt.subplots(figsize=(8, 0.55 * len(segs) + 1.4))
    for off, s, color, name in [(-h / 2, s_norm, BLUE, "Yalnızca normal trafik"),
                                (h / 2, s_all, ORANGE, "Tüm trafik (etiketsiz)")]:
        vals = s.set_index("segment").loc[segs, "mean_ks"].to_numpy()
        ax.barh(y + off, vals, height=h - 0.04, color=color, label=name)
        for yi, v in zip(y + off, vals):
            ax.text(v + 0.004, yi, f"{v:.3f}", va="center", fontsize=8, color=TEXT_2)
    noise = s_norm.iloc[0]["mean_ks"]
    ax.axvline(noise, color=TEXT_2, ls="--", lw=1, label=f"Gürültü tabanı ({noise:.3f})")
    ax.set_yticks(y, [short(titles.get(s, s)) for s in segs])
    ax.invert_yaxis()
    ax.set_xlim(0, max(s_norm["mean_ks"].max(), s_all["mean_ks"].max()) * 1.12)
    ax.set_xlabel("Ortalama KS (0 = aynı dağılım, 1 = tamamen farklı)")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.set_title("Pazartesi'ye göre ortalama kayma", loc="left", fontsize=11, color=TEXT)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def plot_heatmap(matrix, titles, path, n=15):
    m = matrix.drop(columns=[drift.NOISE_FLOOR])
    m = m.loc[m.max(axis=1).sort_values(ascending=False).index[:n]]
    fig, ax = plt.subplots(figsize=(1.0 * m.shape[1] + 3.2, 0.32 * n + 1.6))
    im = ax.imshow(m.to_numpy(), cmap=SEQ, vmin=0, vmax=max(0.5, float(m.to_numpy().max())), aspect="auto")
    ax.set_xticks(range(m.shape[1]), [short(titles.get(c, c)) for c in m.columns], rotation=35, ha="right")
    ax.set_yticks(range(n), m.index)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("KS")
    cb.outline.set_visible(False)
    ax.set_title(f"En çok kayan {n} feature (tüm trafik, KS)", loc="left", fontsize=11, color=TEXT)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def plot_ecdf(panels, path):
    fig, axes = plt.subplots(1, len(panels), figsize=(5.2 * len(panels), 3.6))
    for ax, (title, feat, a, b, a_name, b_name, ks) in zip(np.atleast_1d(axes), panels):
        e = drift.ecdf_frame(a, b, a_name, b_name)
        for name, color in [(a_name, BLUE), (b_name, ORANGE)]:
            part = e[e["series"] == name]
            ax.step(part["value"], part["ecdf"], where="post", color=color, lw=2, label=name)
        lo, hi = np.quantile(np.concatenate([a, b]), [0.0, 0.99])
        if lo >= 0 and hi > 0 and hi / max(lo, 1) > 1e3:
            ax.set_xscale("symlog")
        ax.set_xlim(lo, hi)
        ax.set_ylim(0, 1.02)
        ax.set_xlabel(feat)
        ax.set_ylabel("Birikimli oran")
        ax.grid(color=GRID, lw=0.8)
        ax.set_title(f"{title}\nKS = {ks:.3f}", loc="left", fontsize=10, color=TEXT)
        ax.legend(loc="lower right", frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def md_table(summary, titles):
    head = "| Segment | Referans n | Hedef n | Ortalama KS | Medyan KS | KS kritik | Kayan feature | En çok kayan |\n"
    head += "|---|---:|---:|---:|---:|---:|---:|---|\n"
    rows = []
    for r in summary.itertuples():
        name = "Gürültü tabanı (referans ↔ referans)" if r.segment == drift.NOISE_FLOOR else titles.get(r.segment, r.segment)
        rows.append(f"| {name} | {r.n_ref:,} | {r.n_tgt:,} | {r.mean_ks:.3f} | {r.median_ks:.3f} | "
                    f"{r.ks_crit:.3f} | {r.n_shifted} | {r.top} |")
    return head + "\n".join(rows)


def observations(s_norm, s_all, titles):
    def above(s):
        noise = s.iloc[0]["mean_ks"]
        rest = s.iloc[1:]
        hi = rest[rest["mean_ks"] > 2 * noise].sort_values("mean_ks", ascending=False)
        lo = rest[rest["mean_ks"] <= 2 * noise]
        fmt = lambda d: ", ".join(f"{titles.get(x.segment, x.segment)} ({x.mean_ks / noise:.1f}×)" for x in d.itertuples())
        return hi, lo, fmt
    hi_a, lo_a, fmt = above(s_all)
    hi_n, _, _ = above(s_norm)
    out = []
    if len(hi_a):
        out.append(f"- **Etiketsiz trafikte kayma belirgin olan günler** (gürültü tabanının 2 katından fazla): {fmt(hi_a)}.")
    if len(lo_a):
        out.append(f"- **Kayması gürültü tabanına yakın kalan günler:** {', '.join(titles.get(s, s) for s in lo_a['segment'])}. "
                   "Bu günlerdeki saldırılar ortalama kaymada görünmüyor; etiketsiz izleme tek başına bunları kaçırabilir.")
    if len(hi_n):
        out.append(f"- **Normal trafiğin kendisi de kayıyor:** {fmt(hi_n)}. Saldırı olmadan da veri Pazartesi'den farklı; "
                   "Pazartesi ile eğitilen bir model bu günlerde normal trafiğe yanlış alarm verebilir.")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dataset", choices=registry.list_datasets())
    ap.add_argument("--full", action="store_true", help="örnek yerine data/raw/<dataset> altındaki tam veri")
    ap.add_argument("--ref", default="monday", help="referans segment (varsayılan: monday)")
    ap.add_argument("--max-rows", type=int, default=50_000, help="segment başına en fazla satır")
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "drift")
    args = ap.parse_args()

    src = registry.raw_dir(args.dataset) if args.full else registry.sample_dir(args.dataset)
    cfg, data, feats, titles, dropped = load(args.dataset, src)
    segments = list(dict.fromkeys(data["day"]))
    run = dict(features=feats, ref_segment=args.ref, segments=segments, max_rows=args.max_rows)
    s_norm, _, pf_norm = drift.shift_by_segment(data, normal_only=True, **run)
    s_all, m_all, pf_all = drift.shift_by_segment(data, normal_only=False, **run)

    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    plot_mean_ks(s_norm, s_all, titles, out / "mean_ks.png")
    plot_heatmap(m_all, titles, out / "heatmap.png")

    def panel(summary, pf, normal_only, label):
        top = summary.iloc[1:].sort_values("mean_ks", ascending=False).iloc[0]
        feat, ks = pf[top["segment"]].iloc[0][["feature", "ks"]]
        base = data[data["binary_label"] == 0] if normal_only else data
        a = base.loc[base["day"] == args.ref, feat].to_numpy(float)
        b = base.loc[base["day"] == top["segment"], feat].to_numpy(float)
        return (f"{label}: {short(titles[top['segment']])}", feat, a, b,
                short(titles[args.ref]), short(titles[top["segment"]]), ks)

    plot_ecdf([panel(s_all, pf_all, False, "Tüm trafik"),
               panel(s_norm, pf_norm, True, "Yalnızca normal")], out / "ecdf.png")

    kind = "tam veri" if args.full else "repodaki tabakalı örnek veri"
    md = f"""# Dağılım kayması — {cfg['title']}

> Bu sayfa `scripts/drift_report.py` ile üretildi ({date.today().isoformat()}, {kind}, {len(data):,} satır).
> Elle düzenlemeyin; yeniden üretmek için: `python scripts/drift_report.py {args.dataset}{' --full' if args.full else ''}`

**Soru:** Etiketlerin bilinmediği canlı ortamda modelin kararlarına güvenebilir miyiz?

**Yöntem.** Model **{titles[args.ref]}** verisiyle eğitilmiş, sonraki günler "canlı" trafik gibi
düşünülür (simülasyon). Her özellik için referans ile hedef gün arasındaki fark, etiket
kullanılmadan **Kolmogorov-Smirnov (KS)** istatistiğiyle ölçülür: iki birikimli dağılım eğrisi
(ECDF) arasındaki en büyük dikey uzaklık, 0–1 arası. Referans kendi içinde rastgele ikiye
bölünerek bir **gürültü tabanı** elde edilir; bir günün kayması ancak bunun belirgin şekilde
üstündeyse anlamlıdır. Fikir: SafeML (Aslansefat vd., IMBSA 2020). Hesaplar: [`drift.py`](../../drift.py).

## Özet

![Pazartesi'ye göre ortalama kayma](mean_ks.png)

{observations(s_norm, s_all, titles)}

## En çok kayan feature'lar

![En çok kayan feature'lar](heatmap.png)

## Dağılımı gözle görmek

Her grafikte en çok kayan günün en çok kayan feature'ı. KS, iki eğri arasındaki en büyük
dikey uzaklıktır.

![ECDF karşılaştırması](ecdf.png)

## Tablolar

### Tüm trafik (etiketsiz)

{md_table(s_all, titles)}

### Yalnızca normal trafik

{md_table(s_norm, titles)}

"Kayan feature": KS hem 0.10 eşiğini hem KS kritik değerini (α = 0.01) aşan feature sayısı.
Temizlemede `inf`/`NaN` içeren {dropped:,} satır atıldı.

## Sınırlar

- Simülasyondur; CIC-IDS2017 laboratuvarda üretilmiş trafiktir.
- Kayma, modelin hata yapacağını **kanıtlamaz**; yalnızca verinin eğitimdekinden farklı olduğunu
  gösterir. Kaymanın hatayı öngörüp öngörmediği, model eğitildikten sonra etiketlerle kontrol edilecek.
- Ortalama KS tüm feature'ların ortalamasıdır; az sayıda feature'da güçlü kayma ortalamada
  kaybolabilir (ısı haritasına bakın).
{"- Örnek veri küçük olduğundan gürültü tabanı ve kritik değer tam veriye göre yüksektir." if not args.full else ""}
"""
    (out / "drift.md").write_text(md)
    print(f"Yazıldı: {out / 'drift.md'} + 3 grafik")


if __name__ == "__main__":
    main()

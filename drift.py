"""Distribution shift measurement.

Question: can we trust a model's decisions in a live environment where labels are unknown?
The first step is to measure, without labels, how different the live data is from the data
the model was trained on. The idea comes from SafeML (Aslansefat et al., IMBSA 2020): the
distribution of each feature in training and live data is compared with statistical distances.

Simulation: CIC-IDS2017 was recorded over 5 consecutive days. The reference day (Monday, normal
traffic only) is the world the model was trained on; the following days are "live" traffic.

Returned tables use language-neutral column names; the dashboard translates them for display.
"""
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp, wasserstein_distance

NOISE_FLOOR = "__noise_floor__"   # summary row: reference vs reference (two random halves)


def ks_critical(n, m, alpha=0.01):
    """Critical value of the two-sample KS test: above it, the difference is not due to chance."""
    c = np.sqrt(-np.log(alpha / 2) / 2)
    return float(c * np.sqrt((n + m) / (n * m)))


def feature_shift(ref, tgt, features):
    """KS statistic and Wasserstein distance (scaled by the reference std) for each feature.

    KS: largest vertical gap between the two ECDFs, in 0–1, scale-free.
    Wasserstein (σ): average distance needed to move one distribution onto the other,
    in units of the reference std. Undefined (NaN) for features constant in the reference.
    """
    rows = []
    for f in features:
        a = ref[f].to_numpy(dtype=float)
        b = tgt[f].to_numpy(dtype=float)
        ks = float(ks_2samp(a, b).statistic)
        sd = a.std()
        wd = float(wasserstein_distance(a, b) / sd) if sd > 0 else np.nan
        rows.append({'feature': f, 'ks': ks, 'wasserstein_sigma': wd})
    return pd.DataFrame(rows)


def _limit(df, max_rows, seed):
    return df if len(df) <= max_rows else df.sample(n=max_rows, random_state=seed)


def shift_by_segment(data, features, ref_segment, segments, normal_only=True,
                     max_rows=50_000, threshold=0.1, seed=42, alpha=0.01):
    """Shift of each segment relative to the reference segment.

    data: cleaned data with 'day' and 'binary_label' columns.
    Labels are only used to filter traffic when normal_only=True;
    the shift measurement itself never sees them.

    Returns (summary, feature × segment KS matrix, segment → per-feature table).
    Raises ValueError if the reference segment has fewer than 40 rows.
    """
    df = data[data['binary_label'] == 0] if normal_only else data
    ref = _limit(df[df['day'] == ref_segment], max_rows, seed)
    if len(ref) < 40:
        raise ValueError(f"reference segment has too few rows ({len(ref)})")

    # Noise floor: two random halves of the reference. The gap between two samples of the
    # same distribution is the baseline the other segments are compared against.
    half = ref.sample(frac=0.5, random_state=seed)
    pairs = [(NOISE_FLOOR, half, ref.drop(half.index))]
    for seg in segments:
        if seg == ref_segment:
            continue
        tgt = df[df['day'] == seg]
        if len(tgt) >= 20:
            pairs.append((seg, ref, _limit(tgt, max_rows, seed)))

    summary, per_feature, matrix = [], {}, {}
    for seg, a, b in pairs:
        fs = feature_shift(a, b, features).sort_values('ks', ascending=False)
        crit = ks_critical(len(a), len(b), alpha)
        shifted = fs['ks'] > max(crit, threshold)
        per_feature[seg] = fs.reset_index(drop=True)
        matrix[seg] = fs.set_index('feature')['ks']
        summary.append({
            'segment': seg,
            'n_ref': len(a),
            'n_tgt': len(b),
            'mean_ks': fs['ks'].mean(),
            'median_ks': fs['ks'].median(),
            'ks_crit': crit,
            'n_shifted': int(shifted.sum()),
            'top': ', '.join(fs['feature'].head(3)),
        })
    return pd.DataFrame(summary), pd.DataFrame(matrix), per_feature


def ecdf_frame(ref_values, tgt_values, ref_name, tgt_name, points=200):
    """ECDFs of two samples on a shared value grid (for plotting)."""
    a = np.sort(np.asarray(ref_values, dtype=float))
    b = np.sort(np.asarray(tgt_values, dtype=float))
    grid = np.unique(np.quantile(np.concatenate([a, b]), np.linspace(0, 1, points)))
    return pd.concat([
        pd.DataFrame({'value': grid, 'ecdf': np.searchsorted(a, grid, side='right') / len(a), 'series': ref_name}),
        pd.DataFrame({'value': grid, 'ecdf': np.searchsorted(b, grid, side='right') / len(b), 'series': tgt_name}),
    ], ignore_index=True)

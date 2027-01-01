"""Turn a piece of audio into numbers. No sample data leaves this file.

The hit finder and its definitions are the ones used for the 52 seed reels
(10 ms steps, eight bands), so a new clip can be compared with them directly.
"""
from common import *

EDGES = [25, 80, 200, 500, 1500, 3000, 5000, 8000, 14000]
BANDS = ["25-80", "80-200", "200-500", "500-1500", "1.5-3k", "3-5k", "5-8k", "8-14k"]
N, STEP = 2048, 0.010


def pc(a, p):
    s = np.sort(np.asarray(a, float))
    return float(s[min(len(s) - 1, int(p * len(s)))])


def spectra(x):
    """10 ms frames: level, band levels, side share, low peak frequency (all in dB except the last two)."""
    hop, win = round(SR * STEP), np.hanning(N + 1)[:N].astype("f4")
    F = (len(x) - N) // hop
    if F < 40:
        raise SystemExit("Clip is shorter than half a second.")
    fr = np.arange(N // 2) * SR / N
    where = [np.flatnonzero((fr >= a) & (fr < b) & (np.arange(N // 2) > 0)) for a, b in zip(EDGES, EDGES[1:])]
    low = np.flatnonzero((fr > 30) & (fr < 260))
    E, D, S, SUB = np.zeros(F), np.zeros((F, 8)), np.zeros(F), np.zeros(F)
    PAN = np.zeros(F)
    p10 = lambda v: 10 * np.log10(v + 1e-9)
    for a in range(0, F, 2000):
        idx = np.arange(a, min(F, a + 2000))[:, None] * hop + np.arange(N)
        L, R = x[idx, 0], x[idx, 1]
        side, mid = ((L - R) ** 2).sum(1), ((L + R) ** 2).sum(1)
        S[a:a + 2000] = side / (mid + side + 1e-9)
        c, h = N // 2, hop // 2
        l2, r2 = (L[:, c - h:c + h] ** 2).mean(1), (R[:, c - h:c + h] ** 2).mean(1)
        E[a:a + 2000] = p10((l2 + r2) / 2)
        PAN[a:a + 2000] = p10(r2) - p10(l2)
        P = np.abs(np.fft.rfft((L + R) / 2 * win, axis=1)[:, :N // 2]) ** 2 / (N * N * .09)
        for k, w in enumerate(where):
            D[a:a + 2000, k] = p10(P[:, w].sum(1))
        j = P[:, low].argmax(1)
        SUB[a:a + 2000] = np.where(P[np.arange(len(j)), low[j]] > 1e-4, fr[low[j]], 0)
    return E, D, S, SUB, PAN


def edge_ms(x, t, lo=2200, hi=11500, before=.06, after=.065):
    """Exact time of the bright edge near t, in 1 ms steps."""
    a, b = max(0, int((t - before) * SR)), int((t + after) * SR)
    y = filt(x[max(0, a - 2400):b].mean(1), lo, hi, zero=True)[a - max(0, a - 2400):]
    n = SR // 1000
    e = np.sqrt((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1))
    if not len(e):
        return t
    k = int(e.argmax())
    pre = np.flatnonzero(e[:k + 1] < e[k] * .35)      # start of the final rise, not its top
    return a / SR + (pre[-1] + 1 if len(pre) else k) / 1000


def measure(x, detail=40):
    E, D, S, SUB, PAN = spectra(x)
    F = len(E)
    top = pc(E, .98)
    hi = 10 * np.log10((10 ** (D[:, 3:] / 10)).sum(1) + 1e-9)
    ht = pc(hi, .98)
    hits = []
    for f in range(8, F - 8):
        lo, up = hi[f - 7:f - 1].min(), hi[f]
        if not (up - lo > 7 and up > ht - 22 and up >= hi[f - 3:f + 4].max() and (not hits or f - hits[-1]["f"] > 7)):
            continue
        g = f
        while g > 1 and hi[g] > lo + 2 and f - g < 15:
            g -= 1
        fall = lambda d, m: next((k for k in range(f, min(F - 1, f + m)) if hi[k] <= up - d), min(F - 1, f + m)) - f
        lowband = 10 * np.log10((10 ** (D[f:min(F, f + 25), :2] / 10)).sum(1) + 1e-9)
        after = [round(float(hi[min(F - 1, f + k)] - up)) for k in (5, 12, 25, 50)]
        hits.append(dict(f=f, t=round(f * STEP + N / 2 / SR, 3), level=round(E[f] - top, 1), rise=round(up - lo, 1),
                         attack_ms=(f - g) * 10, d10_ms=fall(10, 300) * 10, d20_ms=fall(20, 400) * 10,
                         gap_dB=round(E[f] - E[max(0, f - 14):f - 2].min(), 1),
                         bands=[round(v - top) for v in D[f]], side=round(S[f] * 100, 1), pan_dB=round(PAN[f], 1),
                         low_after_ms=int(lowband.argmax()) * 10, bright_after=after,
                         low_hz=[round(float(SUB[min(F - 1, f + k)])) for k in (2, 10, 20, 40, 70)]))
    for h in hits:
        h["edge"] = round(edge_ms(x, h["t"]), 3)
        # a small dry tick 40-140 ms ahead of the main hit
        a, b = max(0, h["f"] - 14), h["f"] - 4
        w = hi[a:b]
        k = int(w.argmax()) if b > a + 2 else 0
        h["pretick_ms"] = (h["f"] - a - k) * 10 if b > a + 2 and 0 < k < len(w) - 1 and w[k] > hi[h["f"]] - 24 and w[k] - w[k:].min() > 5 else 0
    quiet, start = [], None
    for f in range(F + 1):
        off = f < F and E[f] < top - 24
        if off and start is None:
            start = f
        if not off and start is not None:
            if f - start >= 5:
                quiet.append([round(start * STEP, 2), (f - start) * 10])
            start = None
    q = lambda k: [round(pc([h[k] for h in hits], p), 1) for p in (.1, .5, .9)] if hits else None
    out = dict(seconds=round(len(x) / SR, 2), hits=len(hits), hits_per_s=round(len(hits) / (len(x) / SR), 2),
               d10_ms=q("d10_ms"), d20_ms=q("d20_ms"), rise_dB=q("rise"), gap_dB=q("gap_dB"),
               near_top_pct=round(100 * float((E > top - 10).mean())), quiet_pct=round(100 * float((E < top - 24).mean())),
               wide_moments=round(100 * pc(S, .9)),
               b50=[round(pc(D[:, i], .5) - top) for i in range(8)], b95=[round(pc(D[:, i], .95) - top) for i in range(8)],
               quiet=quiet[:25])
    if hits:
        big = max(hits, key=lambda h: (h["level"], h["rise"]))
        strong = sorted(hits, key=lambda h: -h["level"])[:6]
        f = big["f"]
        k = f
        while k < F and E[max(0, k - 5):k + 6].max() > top - 10:
            k += 1
        before = E[max(0, f - 60):max(1, f - 3)]
        full = (k - f) * 10
        tail = next((j for j in range(k, F) if E[j] < top - 24), F) - k
        ticks = [h["pretick_ms"] for h in strong if h["pretick_ms"]]
        out.update(hit_side_max=max(h["side"] for h in strong), pretick_share=round(100 * len(ticks) / len(strong)),
                   low_after_ms=round(float(np.median([h["low_after_ms"] for h in strong]))),
                   big=dict(t=big["edge"], hush_dB=round(float(top - np.percentile(before, 10))) if len(before) else 0,
                            hush_ms=int((before < top - 15).sum()) * 10, full_ms=full, tail_ms=tail * 10))
        seen = sorted(hits, key=lambda h: -h["level"])[:detail]
        out["hit_table"] = [{k: v for k, v in h.items() if k != "f"} for h in sorted(seen, key=lambda h: h["t"])]
    out["envelope"] = [round(float(E[f:f + 10].max() - top)) for f in range(0, F, 10)]
    return out

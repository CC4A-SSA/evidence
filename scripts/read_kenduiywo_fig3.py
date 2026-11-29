"""Read the segmented-regression (sm) lines off Kenduiywo et al. 2021, Fig 3 (decision 0007).

The paper prints no coefficients for its segmented model of livestock mortality on NDVI z-scores,
so draft decision 0007 reads them off the figure. This script makes that reading repeatable.

1. Extract Fig 3, the embedded 2220 x 2492 JPEG on PDF page 14, with poppler:
       pdfimages -f 14 -l 14 -j "<Kenduiywo 2021 PDF>" fig3
2. Run:  python3 scripts/read_kenduiywo_fig3.py fig3-000.jpg

For each panel it finds the plot frame, calibrates both axes on the detected tick marks, takes the
median row of the red (sm) pixels in each pixel column, converts them to data units, and fits a
two-segment broken line by grid search on the break. It prints the break, the mortality at the
break, and the slopes below and above it.

Panels are labelled by their axis titles (NO, RN, MD, LNO, LRN, LMD). The caption lists the
panels in a different order. Needs Pillow and numpy.
"""
import collections
import sys

import numpy as np
from PIL import Image

Y_LABELS = [0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.0]
# name: (frame left, right, top, bottom in pixels, x tick labels)
PANELS = {
    "NO (NOAA NDVI)": (225, 724, 73, 1008, [-3, -2, -1, 0, 1, 2]),
    "RN (rainfall)": (972, 1471, 73, 1008, [-2, -1, 0, 1, 2, 3]),
    "MD (MODIS NDVI)": (1719, 2218, 73, 1008, [-2, -1, 0, 1, 2, 3]),
    "LNO (log NOAA NDVI)": (225, 724, 1380, 2315, [-3, -2, -1, 0, 1, 2]),
    "LRN (log rainfall)": (972, 1471, 1380, 2315, [-2, -1, 0, 1, 2, 3]),
    "LMD (log MODIS NDVI)": (1719, 2218, 1380, 2315, [-2, -1, 0, 1, 2, 3]),
}
LEGEND_BOX = (0, 400, 1930, 2230)  # rows, cols of the legend in panel MD; its red sample is masked


def groups(idx):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= 2:
            out[-1].append(i)
        else:
            out.append([i])
    return [sum(g) / len(g) for g in out]


def main(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(int)
    dark = im.sum(2) < 250
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    red = (r > 170) & (g < 100) & (b < 100)
    y0, y1, x0, x1 = LEGEND_BOX
    red[y0:y1, x0:x1] = False
    for name, (left, right, top, bottom, x_labels) in PANELS.items():
        y_ticks = groups(np.where(dark[top - 10:bottom + 10, left - 19:left - 5].sum(1) >= 12)[0] + top - 10)
        x_ticks = groups(np.where(dark[bottom + 4:bottom + 18, left - 4:right + 6].sum(0) >= 12)[0] + left - 4)
        assert len(y_ticks) == len(Y_LABELS) and len(x_ticks) == len(x_labels), (name, y_ticks, x_ticks)
        to_y = np.polyfit(y_ticks, Y_LABELS, 1)
        to_x = np.polyfit(x_ticks, x_labels, 1)
        ys, xs = np.where(red[top + 3:bottom - 3, left + 3:right - 3])
        cols = collections.defaultdict(list)
        for x, y in zip(xs + left + 3, ys + top + 3):
            cols[x].append(y)
        X = np.array([np.polyval(to_x, x) for x in sorted(cols)])
        Y = np.array([np.polyval(to_y, np.median(cols[x])) for x in sorted(cols)])
        best = None
        for psi in np.arange(X.min() + 0.3, X.max() - 0.3, 0.01):
            A = np.column_stack([np.ones_like(X), X, np.maximum(X - psi, 0)])
            c = np.linalg.lstsq(A, Y, rcond=None)[0]
            sse = ((A @ c - Y) ** 2).sum()
            if best is None or sse < best[0]:
                best = (sse, psi, c)
        sse, psi, c = best
        print(f"{name}: break z = {psi:.2f}; mortality at break {c[0] + c[1] * psi:.3f}; "
              f"slope below {c[1]:.3f} per z; slope above {c[1] + c[2]:.3f} per z; "
              f"line spans z {X.min():.2f} to {X.max():.2f}; fit RMSE {np.sqrt(sse / len(X)):.4f}")


if __name__ == "__main__":
    main(sys.argv[1])

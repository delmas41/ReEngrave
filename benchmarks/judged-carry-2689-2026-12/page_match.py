"""Which full-size pdf page shows the same engraving as pocket page P? From the pages themselves (PDF raster only, no pipeline):
each page rendered to grey, cropped to its ink, resized to one size, blurred; normalised correlation of pocket P against every
full-size page. The right page must win, and by a margin over the runner-up."""
import sys, json
import fitz, numpy as np, cv2

LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/"
POCKET = LIB + "beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"
FULL = LIB + "beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf"
W, H = 600, 800


def norm(pdf, i, height=1600):
    d = fitz.open(pdf)
    pg = d[i]
    z = height / pg.rect.height
    pix = pg.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csGRAY, alpha=False)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).astype(np.float32)
    ink = a < 128
    ys, xs = np.where(ink)
    # robust ink box (ignore specks at the scan border)
    y0, y1 = np.percentile(ys, [0.5, 99.5]).astype(int)
    x0, x1 = np.percentile(xs, [0.5, 99.5]).astype(int)
    c = (255 - a[y0:y1, x0:x1])
    c = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA)
    c = cv2.GaussianBlur(c, (0, 0), 2.0)
    c = (c - c.mean()) / (c.std() + 1e-6)
    return c


def main():
    pages = [int(x) for x in sys.argv[1].split(",")]
    fulls = {j: norm(FULL, j) for j in range(0, 17)}
    out = {}
    for p in pages:
        a = norm(POCKET, p)
        sc = sorted(((float((a * b).mean()), j) for j, b in fulls.items()), reverse=True)
        out[p] = dict(best=sc[0][1], best_r=round(sc[0][0], 3), runner_up=sc[1][1], runner_up_r=round(sc[1][0], 3),
                      expected=p - 1, ok=sc[0][1] == p - 1)
        print("pocket p%d -> full-size best p%d r=%.3f (runner-up p%d r=%.3f) expected p%d %s"
              % (p, sc[0][1], sc[0][0], sc[1][1], sc[1][0], p - 1, "OK" if sc[0][1] == p - 1 else "MISMATCH"))
    json.dump(out, open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__":
    main()

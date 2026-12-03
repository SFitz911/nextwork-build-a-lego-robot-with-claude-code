"""Isometric SVG render of an LDraw model (boxes; painter's algorithm) and an HTML instruction booklet (one step per layer).
Usage: python render.py model.ldr out.svg [--booklet instructions.html]"""
import argparse, collections, html
from validate import load
from parts import COLORS
HEX = {0: "#1b1b1b", 1: "#0055bf", 4: "#c91a09", 14: "#f2cd37", 15: "#f4f4f4", 71: "#a0a5a9", 72: "#6c6e68", 25: "#fe8a18"}
def shade(h, f): r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5)); return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))
def iso(x, y, z, s=1.0): return ((x - z) * 0.866 * s, (x + z) * 0.5 * s - y * s)
def svg(items, s=1.6):
    polys = []
    view = [dict(i, z0=-i["z1"], z1=-i["z0"]) for i in items]          # look at the robot's face (-z side)
    for i in sorted(view, key=lambda i: (i["bot"] // 8, i["x0"] + i["z0"])):
        x0, x1, z0, z1, b, t = i["x0"], i["x1"], i["z0"], i["z1"], i["bot"], i["top"]; c = HEX[i["color"]]
        faces = [([(x0, t, z0), (x1, t, z0), (x1, t, z1), (x0, t, z1)], 1.0), ([(x0, b, z1), (x1, b, z1), (x1, t, z1), (x0, t, z1)], 0.75), ([(x1, b, z0), (x1, b, z1), (x1, t, z1), (x1, t, z0)], 0.55)]
        for pts, f in faces: polys.append((" ".join("%.1f,%.1f" % iso(*p, s) for p in pts), shade(c, f)))
    xs = [float(p.split(",")[0]) for poly, _ in polys for p in poly.split()]; ys = [float(p.split(",")[1]) for poly, _ in polys for p in poly.split()]
    pad = 10; vb = f"{min(xs) - pad:.0f} {min(ys) - pad:.0f} {max(xs) - min(xs) + 2 * pad:.0f} {max(ys) - min(ys) + 2 * pad:.0f}"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="420">' + "".join(f'<polygon points="{p}" fill="{c}" stroke="#222" stroke-width="0.4"/>' for p, c in polys) + "</svg>"
def booklet(items, title):
    levels = sorted({i["bot"] for i in items}); steps = []; shown = []
    for n, lv in enumerate(levels, 1):
        new = [i for i in items if i["bot"] == lv]; shown += new
        cnt = collections.Counter((i["part"], i["color"]) for i in new)
        parts = ", ".join(f"{q}× {p} {COLORS[c][0]}" for (p, c), q in sorted(cnt.items()))
        steps.append(f'<section><h2>Step {n}</h2><p>{html.escape(parts)}</p>{svg(shown, 1.1)}</section>')
    return f"<!doctype html><meta charset=utf-8><title>{html.escape(title)}</title><style>body{{font-family:system-ui;max-width:900px;margin:auto}}section{{page-break-inside:avoid;border-bottom:1px solid #ddd;padding:1rem}}</style><h1>{html.escape(title)}</h1><p>{len(items)} parts, {len(levels)} steps (one per layer, bottom to top; hanging parts appear at their own layer).</p>" + "".join(steps)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("model"); ap.add_argument("out"); ap.add_argument("--booklet"); a = ap.parse_args()
    it = load(a.model); open(a.out, "w").write(svg(it)); print("wrote", a.out)
    if a.booklet: open(a.booklet, "w").write(booklet(it, a.model)); print("wrote", a.booklet)

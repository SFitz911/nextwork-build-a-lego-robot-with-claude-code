"""Independent checks on an LDraw model (the role BrickLink Studio plays in the guide):
library (every part file and colour exists), collisions, connectivity (stud contacts, floating groups), ground plane,
stability (centre of mass over the support polygon), part count, plus a BrickLink Wanted List XML and an inventory CSV.
Usage: python validate.py model.ldr [--ldraw ldraw] [--wanted wanted.xml] [--bom bom.csv]"""
import argparse, collections, csv, os, re, sys
from parts import PARTS, TILES, COLORS
def load(path):
    items = []
    for ln, line in enumerate(open(path), 1):
        t = line.split()
        if not t or t[0] != "1": continue
        color, x, y, z = int(t[1]), float(t[2]), float(t[3]), float(t[4]); a, c = float(t[5]), float(t[7]); part = t[14].removesuffix(".dat")
        w, d, h, _ = PARTS[part]; rot = abs(a) < 0.5
        if rot: w, d = d, w
        items.append(dict(line=ln, part=part, color=color, x0=x - w * 10, x1=x + w * 10, z0=z - d * 10, z1=z + d * 10, top=-y, bot=-y - h * 8, w=w, d=d, h=h))
    return items
def overlap(a0, a1, b0, b1): return min(a1, b1) - max(a0, b0)
def check(path, ldraw="ldraw"):
    it = load(path); res = {}; problems = []
    lib = [i for i in it if not os.path.exists(os.path.join(ldraw, "parts", i["part"] + ".dat"))]
    cfg = open(os.path.join(ldraw, "LDConfig.ldr")).read() if os.path.exists(os.path.join(ldraw, "LDConfig.ldr")) else ""
    colors = {int(m) for m in re.findall(r"CODE\s+(\d+)", cfg)}
    badc = [i for i in it if colors and i["color"] not in colors]
    res["library"] = not lib and not badc
    if lib: problems.append(f"missing part files: {sorted({i['part'] for i in lib})}")
    if badc: problems.append(f"unknown colours: {sorted({i['color'] for i in badc})}")
    col = [(a["line"], b["line"]) for k, a in enumerate(it) for b in it[k + 1:]
           if overlap(a["x0"], a["x1"], b["x0"], b["x1"]) > 0.5 and overlap(a["z0"], a["z1"], b["z0"], b["z1"]) > 0.5 and overlap(a["bot"], a["top"], b["bot"], b["top"]) > 0.5]
    res["collisions"] = not col
    if col: problems.append(f"{len(col)} colliding pair(s), e.g. lines {col[:4]}")
    adj = collections.defaultdict(set)
    for k, a in enumerate(it):
        for j, b in enumerate(it):
            if j <= k: continue
            lo, hi = (a, b) if a["top"] <= b["bot"] + 0.1 and abs(a["top"] - b["bot"]) < 0.1 else (b, a) if abs(b["top"] - a["bot"]) < 0.1 else (None, None)
            if lo is None or lo["part"] in TILES: continue
            if overlap(a["x0"], a["x1"], b["x0"], b["x1"]) >= 19.5 and overlap(a["z0"], a["z1"], b["z0"], b["z1"]) >= 19.5: adj[k].add(j); adj[j].add(k)
    seen, comps = set(), []
    for s in range(len(it)):
        if s in seen: continue
        stack, comp = [s], []
        while stack:
            n = stack.pop()
            if n in seen: continue
            seen.add(n); comp.append(n); stack += list(adj[n])
        comps.append(comp)
    res["connectivity"] = len(comps) == 1
    if len(comps) > 1:
        small = sorted(comps, key=len)[:-1]; problems.append(f"{len(comps)} separate assemblies; floating group(s) at lines {[sorted(it[i]['line'] for i in c) for c in small][:3]}")
    ground = [i for i in it if abs(i["bot"]) < 0.1]
    feet = [i for i in it if i["part"] in ("3020", "3795") and i["bot"] < 9 and i["color"] == 72]
    res["ground_plane"] = all(abs(f["bot"]) < 0.1 for f in feet) and bool(ground)
    if not res["ground_plane"]: problems.append(f"feet not on one ground plane: bottoms at {sorted({f['bot'] for f in feet})} LDU")
    vol = lambda i: i["w"] * i["d"] * i["h"]
    M = sum(vol(i) for i in it); cx = sum(vol(i) * (i["x0"] + i["x1"]) / 2 for i in it) / M; cz = sum(vol(i) * (i["z0"] + i["z1"]) / 2 for i in it) / M
    pts = [(x, z) for g in ground for x in (g["x0"], g["x1"]) for z in (g["z0"], g["z1"])]
    def hull(p):
        p = sorted(set(p)); 
        if len(p) < 3: return p
        cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        lo, up = [], []
        for q in p:
            while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
            lo.append(q)
        for q in reversed(p):
            while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0: up.pop()
            up.append(q)
        return lo[:-1] + up[:-1]
    H = hull(pts)
    inside = len(H) >= 3 and all((H[(i + 1) % len(H)][0] - H[i][0]) * (cz - H[i][1]) - (H[(i + 1) % len(H)][1] - H[i][1]) * (cx - H[i][0]) >= -1e-6 for i in range(len(H)))
    margin = min(abs((H[(i + 1) % len(H)][0] - H[i][0]) * (cz - H[i][1]) - (H[(i + 1) % len(H)][1] - H[i][1]) * (cx - H[i][0])) /
                 max(1e-9, ((H[(i + 1) % len(H)][0] - H[i][0]) ** 2 + (H[(i + 1) % len(H)][1] - H[i][1]) ** 2) ** 0.5) for i in range(len(H))) if inside else 0
    res["stability"] = inside and margin >= 10
    if not res["stability"]: problems.append(f"centre of mass ({cx:.0f}, {cz:.0f}) LDU is {'outside' if not inside else f'only {margin:.0f} LDU inside'} the support polygon")
    res["part_count_100_110"] = 100 <= len(it) <= 110
    if not res["part_count_100_110"]: problems.append(f"{len(it)} parts (target 100-110)")
    return it, res, problems, dict(com=(round(cx), round(cz)), margin=round(margin), parts=len(it), assemblies=len(comps))
def wanted_list(it, path):
    c = collections.Counter((i["part"], i["color"]) for i in it)
    L = ["<INVENTORY>"] + [f"  <ITEM><ITEMTYPE>P</ITEMTYPE><ITEMID>{p.rstrip('b') if p in ('3062b','3070b','3069b') else p}</ITEMID><COLOR>{COLORS[col][1]}</COLOR><MINQTY>{n}</MINQTY><CONDITION>X</CONDITION></ITEM>"
                           for (p, col), n in sorted(c.items())] + ["</INVENTORY>"]
    open(path, "w").write("\n".join(L) + "\n")
def bom(it, path):
    c = collections.Counter((i["part"], i["color"]) for i in it)
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ldraw_part", "name", "color", "bricklink_color_id", "qty"])
        for (p, col), n in sorted(c.items()): w.writerow([p, PARTS[p][3], COLORS[col][0], COLORS[col][1], n])
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("model"); ap.add_argument("--ldraw", default="ldraw"); ap.add_argument("--wanted"); ap.add_argument("--bom"); a = ap.parse_args()
    it, res, probs, info = check(a.model, a.ldraw)
    print(f"{a.model}: {info}")
    for k, v in res.items(): print(f"  {'PASS' if v else 'FAIL'}  {k}")
    for p in probs: print("   -", p)
    if a.wanted: wanted_list(it, a.wanted)
    if a.bom: bom(it, a.bom)
    sys.exit(0 if all(res.values()) else 1)

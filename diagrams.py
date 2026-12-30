"""Small diagram engine for the internship reports (Pillow only).

Layouts:  flow (numbered workflow, snakes onto several rows), tree (org chart),
          cycle (circular process), hub (central idea with spokes),
          converge (several inputs leading to one outcome), gantt (week plan).
Each returns a PIL image drawn at ~430 dpi for a 14 cm wide figure.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = 2400                      # canvas width in px (printed at ~14 cm)
M = 60                        # outer margin
NAVY = (31, 58, 104)
FILL = (232, 238, 247)
FILL2 = (205, 218, 238)
LINE = (60, 60, 60)
TXT = (20, 20, 20)
WHITE = (255, 255, 255)

_FONTS = {}
_FONT_DIRS = [os.environ.get("WINDIR", "C:/Windows") + "/Fonts", "/usr/share/fonts/truetype/msttcorefonts",
              "/Library/Fonts"]


def font(size, bold=False):
    key = (size, bold)
    if key not in _FONTS:
        name = "timesbd.ttf" if bold else "times.ttf"
        for d in _FONT_DIRS:
            p = os.path.join(d, name)
            if os.path.exists(p):
                _FONTS[key] = ImageFont.truetype(p, size)
                break
        else:
            _FONTS[key] = ImageFont.load_default()
    return _FONTS[key]


def wrap(text, f, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if f.getlength(t) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def text_in(d, rect, text, size=54, bold=False, color=TXT, pad=22, min_size=30):
    x, y, w, h = rect
    while True:
        f = font(size, bold)
        lines = wrap(text, f, w - 2 * pad)
        lh = int(size * 1.18)
        if (len(lines) * lh <= h - 2 * pad and all(f.getlength(l) <= w - 2 * pad for l in lines)) \
                or size <= min_size:
            break
        size -= 2
    total = len(lines) * lh
    ty = y + (h - total) / 2
    for l in lines:
        tw = f.getlength(l)
        d.text((x + (w - tw) / 2, ty + (lh - size) / 2 - size * 0.08), l, font=f, fill=color)
        ty += lh


def box(d, rect, text, fill=FILL, outline=NAVY, bold=False, color=TXT, size=54, radius=26):
    x, y, w, h = rect
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=outline, width=5)
    text_in(d, rect, text, size=size, bold=bold, color=color)


def arrow(d, p1, p2, color=LINE, width=7, head=30):
    (x1, y1), (x2, y2) = p1, p2
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
    d.line([(x1, y1), (bx, by)], fill=color, width=width)
    left = (bx + head * 0.55 * math.sin(ang), by - head * 0.55 * math.cos(ang))
    right = (bx - head * 0.55 * math.sin(ang), by + head * 0.55 * math.cos(ang))
    d.polygon([(x2, y2), left, right], fill=color)


def path_arrow(d, pts, color=LINE, width=7):
    for a, b in zip(pts[:-2], pts[1:-1]):
        d.line([a, b], fill=color, width=width)
    arrow(d, pts[-2], pts[-1], color, width)


def edge(rect, toward, gap=10):
    """Point on the border of rect on the line from its centre to `toward`."""
    x, y, w, h = rect
    cx, cy = x + w / 2, y + h / 2
    dx, dy = toward[0] - cx, toward[1] - cy
    if dx == 0 and dy == 0:
        return cx, cy
    t = min((w / 2 + gap) / abs(dx) if dx else 1e9, (h / 2 + gap) / abs(dy) if dy else 1e9)
    return cx + dx * t, cy + dy * t


def centre(rect):
    return rect[0] + rect[2] / 2, rect[1] + rect[3] / 2


def badge(d, x, y, n):
    r = 34
    d.ellipse([x - r, y - r, x + r, y + r], fill=NAVY)
    f = font(40, True)
    t = str(n)
    d.text((x - f.getlength(t) / 2, y - 24), t, font=f, fill=WHITE)


def _canvas(h):
    im = Image.new("RGB", (W, int(h)), WHITE)
    return im, ImageDraw.Draw(im)


# ----------------------------------------------------------------- layouts


def flow(steps, per_row=4, box_h=250, feedback=None, numbered=True):
    n = len(steps)
    per_row = min(per_row, n)
    gx, gy = 110, 130
    rows = math.ceil(n / per_row)
    bw = (W - 2 * M - (per_row - 1) * gx) / per_row
    h = 2 * M + rows * box_h + (rows - 1) * gy + (200 if feedback else 0) + 20
    im, d = _canvas(h)
    rects = []
    for i, s in enumerate(steps):
        r, k = divmod(i, per_row)
        col = k if r % 2 == 0 else per_row - 1 - k
        x = M + col * (bw + gx)
        y = M + 20 + r * (box_h + gy)
        last = i == n - 1
        rect = (x, y, bw, box_h)
        rects.append(rect)
        box(d, rect, s, fill=FILL2 if last else FILL, bold=last)
        if numbered:
            badge(d, x + 8, y + 8, i + 1)
    for a, b in zip(rects, rects[1:]):
        ca, cb = centre(a), centre(b)
        if abs(ca[1] - cb[1]) < 1:
            p1 = (a[0] + a[2] + 6, ca[1]) if cb[0] > ca[0] else (a[0] - 6, ca[1])
            p2 = (b[0] - 6, cb[1]) if cb[0] > ca[0] else (b[0] + b[2] + 6, cb[1])
        else:
            p1, p2 = (ca[0], a[1] + a[3] + 6), (cb[0], b[1] - 6)
        arrow(d, p1, p2)
    if feedback:
        a, b = rects[-1], rects[0]
        yb = a[1] + a[3] + 110
        pts = [(centre(a)[0], a[1] + a[3] + 6), (centre(a)[0], yb), (centre(b)[0], yb),
               (centre(b)[0], b[1] + b[3] + 6)]
        path_arrow(d, pts, color=NAVY)
        f = font(46, False)
        tw = f.getlength(feedback)
        mx = (centre(a)[0] + centre(b)[0]) / 2
        d.rectangle([mx - tw / 2 - 16, yb - 32, mx + tw / 2 + 16, yb + 32], fill=WHITE)
        d.text((mx - tw / 2, yb - 26), feedback, font=f, fill=NAVY)
    return im


def tree(node, box_w=560, box_h=200, gy=110):
    def leaves(n):
        return 1 if not n[1] else sum(leaves(c) for c in n[1])

    def depth(n):
        return 1 + (max(depth(c) for c in n[1]) if n[1] else 0)

    L, D = leaves(node), depth(node)
    slot = (W - 2 * M) / L
    box_w = min(box_w, slot - 50)
    h = 2 * M + D * box_h + (D - 1) * gy
    im, d = _canvas(h)

    def place(n, lvl, left):
        lv = leaves(n)
        cx = M + (left + lv / 2) * slot
        y = M + lvl * (box_h + gy)
        rect = (cx - box_w / 2, y, box_w, box_h)
        kids = []
        off = left
        for c in n[1]:
            kids.append(place(c, lvl + 1, off))
            off += leaves(c)
        if kids:
            ymid = y + box_h + gy / 2
            d.line([(cx, y + box_h), (cx, ymid)], fill=LINE, width=6)
            xs = [centre(k)[0] for k in kids]
            d.line([(min(xs + [cx]), ymid), (max(xs + [cx]), ymid)], fill=LINE, width=6)
            for k in kids:
                arrow(d, (centre(k)[0], ymid), (centre(k)[0], k[1] - 4), width=6, head=24)
        root = lvl == 0
        box(d, rect, n[0], fill=NAVY if root else (FILL2 if n[1] else FILL),
            bold=root or bool(n[1]), color=WHITE if root else TXT, size=50)
        return rect

    place(node, 0, 0)
    return im


def _ring(n, rx, ry, cx, cy):
    return [(cx + rx * math.cos(math.radians(-90 + 360 * i / n)),
             cy + ry * math.sin(math.radians(-90 + 360 * i / n))) for i in range(n)]


def cycle(items, centre_text, bw=560, bh=210):
    H = 1560
    cx, cy = W / 2, H / 2
    im, d = _canvas(H)
    pts = _ring(len(items), W / 2 - M - bw / 2, H / 2 - M - bh / 2, cx, cy)
    rects = [(px - bw / 2, py - bh / 2, bw, bh) for px, py in pts]
    for i, a in enumerate(rects):
        b = rects[(i + 1) % len(rects)]
        arrow(d, edge(a, centre(b), 14), edge(b, centre(a), 14), color=NAVY)
    ew, eh = 560, 300
    d.ellipse([cx - ew / 2, cy - eh / 2, cx + ew / 2, cy + eh / 2], fill=NAVY)
    text_in(d, (cx - ew / 2 + 40, cy - eh / 2 + 30, ew - 80, eh - 60), centre_text, 50, True, WHITE)
    for i, (r, t) in enumerate(zip(rects, items)):
        box(d, r, t)
        badge(d, r[0] + 8, r[1] + 8, i + 1)
    return im


def hub(centre_text, items, inward=False, bw=640, bh=230):
    H = 1500
    cx, cy = W / 2, H / 2
    im, d = _canvas(H)
    pts = _ring(len(items), W / 2 - M - bw / 2, H / 2 - M - bh / 2, cx, cy)
    ew, eh = 620, 330
    ell = (cx - ew / 2, cy - eh / 2, ew, eh)
    rects = [(px - bw / 2, py - bh / 2, bw, bh) for px, py in pts]
    for r in rects:
        c = centre(r)
        ang = math.atan2(c[1] - cy, c[0] - cx)
        pe = (cx + (ew / 2 + 12) * math.cos(ang), cy + (eh / 2 + 12) * math.sin(ang))
        pb = edge(r, (cx, cy), 12)
        arrow(d, pb, pe, color=NAVY) if inward else arrow(d, pe, pb, color=NAVY)
    d.ellipse([ell[0], ell[1], ell[0] + ew, ell[1] + eh], fill=NAVY)
    text_in(d, (ell[0] + 50, ell[1] + 30, ew - 100, eh - 60), centre_text, 52, True, WHITE)
    for r, t in zip(rects, items):
        box(d, r, t)
    return im


def converge(items, target, bw=820, bh=190):
    n = len(items)
    gy = 60
    H = 2 * M + n * bh + (n - 1) * gy
    im, d = _canvas(H)
    tw, th = 760, max(300, int(H * 0.45))
    trect = (W - M - tw, (H - th) / 2, tw, th)
    for i, t in enumerate(items):
        r = (M, M + i * (bh + gy), bw, bh)
        box(d, r, t)
        arrow(d, (r[0] + r[2] + 8, centre(r)[1]), edge(trect, centre(r), 10), color=NAVY)
    box(d, trect, target, fill=NAVY, color=WHITE, bold=True, size=54)
    return im


def gantt(rows, weeks, week_labels=None):
    lab_w, rh, hh = 1040, 132, 160
    n = len(rows)
    H = 2 * M + hh + n * rh
    im, d = _canvas(H)
    gx0 = M + lab_w
    cw = (W - M - gx0) / weeks
    for wk in range(weeks):
        x = gx0 + wk * cw
        d.rectangle([x, M, x + cw, M + hh], fill=NAVY, outline=WHITE, width=3)
        text_in(d, (x, M, cw, hh * 0.55), f"Wk {wk + 1}", 46, True, WHITE, pad=4)
        if week_labels:
            text_in(d, (x, M + hh * 0.45, cw, hh * 0.55), week_labels[wk], 38, False, WHITE, pad=4)
    d.rectangle([M, M, gx0, M + hh], fill=NAVY)
    text_in(d, (M, M, lab_w, hh), "Activity / focus", 50, True, WHITE)
    for i, (label, s, e) in enumerate(rows):
        y = M + hh + i * rh
        if i % 2 == 0:
            d.rectangle([M, y, W - M, y + rh], fill=(246, 248, 252))
        size = 48
        while font(size).getlength(label) > lab_w - 36 and size > 34:
            size -= 2
        d.text((M + 18, y + rh / 2 - size * 0.6), label, font=font(size), fill=TXT)
        bx0 = gx0 + (s - 1) * cw + 10
        bx1 = gx0 + e * cw - 10
        d.rounded_rectangle([bx0, y + 26, bx1, y + rh - 26], radius=18, fill=NAVY)
    for wk in range(weeks + 1):
        x = gx0 + wk * cw
        d.line([(x, M + hh), (x, H - M)], fill=(200, 205, 215), width=2)
    d.rectangle([M, M, W - M, H - M], outline=NAVY, width=4)
    return im


LAYOUTS = {"flow": flow, "tree": tree, "cycle": cycle, "hub": hub, "converge": converge, "gantt": gantt}


def render(spec):
    kind, args, kwargs = spec[0], spec[1], (spec[2] if len(spec) > 2 else {})
    if "theme" in kwargs:
        import diagram_themes
        kwargs = dict(kwargs)
        return diagram_themes.render(kwargs.pop("theme"), kind, args, kwargs)
    return LAYOUTS[kind](*args, **kwargs)

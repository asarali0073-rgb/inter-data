"""Themed diagram designs, one per line of work (Pillow only).

A spec opts in with a "theme" option in _sources/diagram_specs.py:
    ledger   payroll and compensation: green and gold, ruled ledger sheets
    growth   talent and career development: plum and coral, rising paths
    records  HR operations and records: teal and amber, folders and checklists
Each layout takes the same arguments as its plain version in diagrams.py.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, S = 2400, 2
WHITE = "#FFFFFF"
FONT_DIR = os.environ.get("WINDIR", "C:/Windows") + "/Fonts"

THEMES = {
    "ledger": dict(main="#14573F", dark="#0C3B2B", accent="#C9962B", soft="#E6F0EA", mid="#B9D5C6",
                   ink="#1D2B25", mute="#5E7268", fonts=("cambriab.ttf", "calibri.ttf", "calibrib.ttf")),
    "growth": dict(main="#5E2B8C", dark="#3D1A5E", accent="#D9532F", soft="#F1EAF8", mid="#D3C0E8",
                   ink="#2B2036", mute="#75688A", fonts=("segoeuib.ttf", "segoeui.ttf", "segoeuib.ttf")),
    "records": dict(main="#0F6C78", dark="#0A4750", accent="#E8962E", soft="#E4F2F3", mid="#B4D9DD",
                    ink="#1B2E33", mute="#5B747A", fonts=("trebucbd.ttf", "trebuc.ttf", "trebucbd.ttf")),
}
_cache = {}


def _font(name, size):
    key = (name, int(size))
    if key not in _cache:
        for n in (name, "timesbd.ttf" if "b" in name[-8:] else "times.ttf"):
            p = os.path.join(FONT_DIR, n)
            if os.path.exists(p):
                _cache[key] = ImageFont.truetype(p, int(size) * S)
                break
        else:
            _cache[key] = ImageFont.load_default(int(size) * S)
    return _cache[key]


def mix(a, b, t):
    a, b = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _s(v):
    return [c * S for c in v]


class Canvas:
    def __init__(self, h, theme):
        self.t = THEMES[theme]
        self.kind = theme
        self.h = int(h)
        self.im = Image.new("RGB", (W * S, self.h * S), WHITE)
        self.d = ImageDraw.Draw(self.im)

    def done(self):
        return self.im.resize((W, self.h), Image.LANCZOS)

    # shapes -------------------------------------------------------------
    def rect(self, x, y, w, h, fill=None, line=None, lw=4, r=0):
        self.d.rounded_rectangle(_s([x, y, x + w, y + h]), radius=r * S, fill=fill, outline=line,
                                 width=int(lw * S))

    def circ(self, x, y, r, fill=None, line=None, lw=4):
        self.d.ellipse(_s([x - r, y - r, x + r, y + r]), fill=fill, outline=line, width=int(lw * S))

    def poly(self, pts, fill=None, line=None, lw=4):
        p = [(a * S, b * S) for a, b in pts]
        self.d.polygon(p, fill=fill)
        if line:
            self.line(list(pts) + [pts[0]], line, lw)

    def line(self, pts, col, lw=6):
        self.d.line([(a * S, b * S) for a, b in pts], fill=col, width=int(lw * S), joint="curve")

    def dash(self, a, b, col, lw=5, on=22, off=16):
        n = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
        k = 0
        while k < n:
            e = min(k + on, n)
            self.line([(a[0] + ux * k, a[1] + uy * k), (a[0] + ux * e, a[1] + uy * e)], col, lw)
            k += on + off

    def arc(self, x, y, r, a0, a1, col, lw=8):
        self.d.arc(_s([x - r, y - r, x + r, y + r]), a0, a1, fill=col, width=int(lw * S))

    def head(self, tip, ang, col, size=30):
        c, s = math.cos(ang), math.sin(ang)
        bx, by = tip[0] - size * c, tip[1] - size * s
        self.poly([tip, (bx + s * size * .55, by - c * size * .55), (bx - s * size * .55, by + c * size * .55)], col)

    def arrow(self, pts, col, lw=7, size=30):
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        ang = math.atan2(y2 - y1, x2 - x1)
        end = (x2 - size * .8 * math.cos(ang), y2 - size * .8 * math.sin(ang))
        self.line(list(pts[:-1]) + [end], col, lw)
        self.head((x2, y2), ang, col, size)

    def curve(self, a, b, col, lw=7, vertical=True):
        (x1, y1), (x2, y2) = a, b
        c1, c2 = ((x1, (y1 + y2) / 2), (x2, (y1 + y2) / 2)) if vertical else (((x1 + x2) / 2, y1), ((x1 + x2) / 2, y2))
        pts = []
        for i in range(41):
            t = i / 40
            u = 1 - t
            pts.append(tuple(u ** 3 * a[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t ** 3 * b[k]
                             for k in (0, 1)))
        self.line(pts, col, lw)

    # text ---------------------------------------------------------------
    def f(self, size, w="r"):
        return _font(self.t["fonts"][{"h": 0, "r": 1, "b": 2}[w]], size)

    def tw(self, s, size, w="r"):
        return self.f(size, w).getlength(s) / S

    def say(self, x, y, s, size=48, w="r", col=None, anchor="mm"):
        self.d.text((x * S, y * S), s, font=self.f(size, w), fill=col or self.t["ink"], anchor=anchor)

    def text(self, box, s, size=52, w="r", col=None, align="c", valign="c", lo=30):
        x, y, bw, bh = box
        while True:
            lines = []
            for para in s.split("\n"):
                cur = ""
                for word in para.split():
                    t = (cur + " " + word).strip()
                    if self.tw(t, size, w) <= bw or not cur:
                        cur = t
                    else:
                        lines.append(cur)
                        cur = word
                lines.append(cur)
            lh = size * 1.2
            if (len(lines) * lh <= bh and all(self.tw(l, size, w) <= bw for l in lines)) or size <= lo:
                break
            size -= 2
        total = len(lines) * lh
        ty = y + lh / 2 + (0 if valign == "t" else (bh - total) / 2)
        tx, anc = (x, "lm") if align == "l" else (x + bw / 2, "mm")
        for l in lines:
            self.say(tx, ty, l, size, w, col, anc)
            ty += lh

    # icons, drawn in a box of half-size r around (x, y) -------------------
    def icon(self, name, x, y, r, col, bg=None):
        lw = max(4, r * .16)
        bg = bg or WHITE
        P = lambda a, b: (x + a * r, y + b * r)
        R = lambda a, b, c, d, **k: self.rect(x + a * r, y + b * r, (c - a) * r, (d - b) * r, **k)
        L = lambda *pts: self.line([P(*p) for p in pts], col, lw)
        if name == "coin":
            self.circ(x, y, r * .92, line=col, lw=lw)
            self.circ(x, y, r * .62, line=col, lw=lw * .6)
            L((0, -.32), (0, .32))
            L((-.22, -.12), (.22, -.12))
            L((-.22, .12), (.22, .12))
        elif name == "calc":
            R(-.7, -.95, .7, .95, line=col, lw=lw, r=r * .15)
            R(-.42, -.68, .42, -.25, fill=col)
            for i in (-.35, 0, .35):
                for j in (.1, .5):
                    self.circ(*P(i, j), r * .11, fill=col)
        elif name == "cal":
            R(-.9, -.7, .9, .9, line=col, lw=lw, r=r * .12)
            R(-.9, -.7, .9, -.25, fill=col)
            L((-.45, -1), (-.45, -.6))
            L((.45, -1), (.45, -.6))
            for i in (-.45, 0, .45):
                for j in (.12, .52):
                    self.circ(*P(i, j), r * .1, fill=col)
        elif name == "bank":
            self.poly([P(-1, -.35), P(0, -1), P(1, -.35)], col)
            for i in (-.6, 0, .6):
                L((i, -.15), (i, .6))
            L((-1, .85), (1, .85))
        elif name == "home":
            L((-1, -.05), (0, -.9), (1, -.05))
            L((-.7, -.2), (-.7, .85), (.7, .85), (.7, -.2))
            R(-.2, .25, .2, .85, fill=col)
        elif name == "up":
            for i, hgt in ((-.7, .3), (0, -.2), (.7, -.8)):
                R(i - .22, hgt, i + .22, .9, fill=col)
        elif name == "shield":
            self.poly([P(0, -1), P(.85, -.65), P(.75, .25), P(0, 1), P(-.75, .25), P(-.85, -.65)], col)
            self.line([P(-.38, 0), P(-.1, .3), P(.42, -.3)], bg, lw)
        elif name == "doc":
            self.poly([P(-.7, -.95), P(.3, -.95), P(.75, -.5), P(.75, .95), P(-.7, .95)], line=col, lw=lw)
            for j in (-.3, .1, .5):
                L((-.38, j), (.42, j))
        elif name == "folder":
            self.poly([P(-1, -.75), P(-.3, -.75), P(-.1, -.5), P(1, -.5), P(1, .8), P(-1, .8)], col)
            self.line([P(-1, -.15), P(1, -.15)], bg, lw * .7)
        elif name == "check":
            self.circ(x, y, r * .92, fill=col)
            self.line([P(-.45, .02), P(-.12, .35), P(.48, -.32)], bg, lw * 1.2)
        elif name == "search":
            self.circ(*P(-.18, -.18), r * .62, line=col, lw=lw * 1.2)
            self.line([P(.28, .28), P(.9, .9)], col, lw * 1.6)
        elif name == "lock":
            self.arc(x, y - .3 * r, r * .55, 180, 360, col, lw * 1.2)
            L((-.46, -.32), (-.46, 0))
            L((.46, -.32), (.46, 0))
            R(-.8, -.1, .8, .95, fill=col, r=r * .15)
            self.circ(*P(0, .4), r * .16, fill=bg)
        elif name == "archive":
            R(-1, -.85, 1, -.35, fill=col, r=r * .08)
            R(-.82, -.2, .82, .9, line=col, lw=lw)
            L((-.3, .2), (.3, .2))
        elif name == "edit":
            self.poly([P(.45, -.95), P(.95, -.45), P(-.35, .85), P(-.95, .95), P(-.85, .35)], col)
            self.line([P(.2, -.7), P(.7, -.2)], bg, lw * .7)
        elif name == "person":
            self.circ(*P(0, -.45), r * .42, fill=col)
            self.d.pieslice(_s([x - .85 * r, y + .1 * r, x + .85 * r, y + 1.8 * r]), 180, 360, fill=col)
        elif name == "people":
            for o in (-.53, .53):
                self.circ(*P(o, -.4), r * .32, fill=col)
                self.d.pieslice(_s([x + (o - .48) * r, y + .05 * r, x + (o + .48) * r, y + 1.3 * r]), 180, 360, fill=col)
        elif name == "add":
            self.circ(*P(-.25, -.45), r * .38, fill=col)
            self.d.pieslice(_s([x - 1 * r, y + .05 * r, x + .5 * r, y + 1.6 * r]), 180, 360, fill=col)
            L((.7, -.5), (.7, .1))
            L((.4, -.2), (1, -.2))
        elif name == "star":
            self.poly([P((1 if i % 2 == 0 else .45) * math.cos(math.radians(-90 + 36 * i)),
                         (1 if i % 2 == 0 else .45) * math.sin(math.radians(-90 + 36 * i))) for i in range(10)], col)
        elif name == "target":
            self.circ(x, y, r * .95, line=col, lw=lw)
            self.circ(x, y, r * .58, line=col, lw=lw)
            self.circ(x, y, r * .22, fill=col)
        elif name == "path":
            L((-.8, .8), (-.8, .2), (.1, .2), (.1, -.6), (.6, -.6))
            self.circ(*P(-.8, .8), r * .22, fill=col)
            self.poly([P(1.05, -.6), P(.5, -1), P(.5, -.2)], col)
        elif name == "chat":
            R(-1, -.8, 1, .45, fill=col, r=r * .3)
            self.poly([P(-.5, .4), P(-.6, 1), P(.1, .4)], col)
            for i in (-.5, 0, .5):
                self.circ(*P(i, -.18), r * .13, fill=bg)
        elif name == "brief":
            R(-.4, -.85, .4, -.3, line=col, lw=lw, r=r * .1)
            R(-1, -.45, 1, .85, fill=col, r=r * .15)
            self.line([P(-1, .1), P(1, .1)], bg, lw * .7)
        elif name == "grid":
            for i in (-.9, .1):
                for j in (-.9, .1):
                    R(i, j, i + .8, j + .8, fill=col, r=r * .12)
        elif name == "swap":
            L((-.9, -.4), (.6, -.4))
            self.poly([P(1, -.4), P(.45, -.85), P(.45, .05)], col)
            L((.9, .4), (-.6, .4))
            self.poly([P(-1, .4), P(-.45, -.05), P(-.45, .85)], col)
        elif name == "minus":
            self.circ(x, y, r * .92, line=col, lw=lw)
            self.line([P(-.45, 0), P(.45, 0)], col, lw * 1.4)
        elif name == "table":
            R(-.95, -.8, .95, .8, line=col, lw=lw)
            R(-.95, -.8, .95, -.3, fill=col)
            L((-.95, .25), (.95, .25))
            L((-.3, -.3), (-.3, .8))
            L((.3, -.3), (.3, .8))
        elif name == "clock":
            self.circ(x, y, r * .92, line=col, lw=lw)
            L((0, -.55), (0, 0), (.4, .25))
        elif name == "inbox":
            L((0, -1), (0, .2))
            self.poly([P(0, .5), P(-.4, 0), P(.4, 0)], col)
            L((-1, .1), (-1, .9), (1, .9), (1, .1))
        elif name == "list":
            for j in (-.6, 0, .6):
                self.circ(*P(-.75, j), r * .16, fill=col)
                L((-.35, j), (.95, j))
        elif name == "send":
            self.poly([P(-1, -.1), P(1, -.9), P(.4, .95), P(-.05, .25)], col)
            self.line([P(-.05, .25), P(.95, -.85)], bg, lw * .6)


def _icon(icons, i, default="doc"):
    return icons[i] if icons and i < len(icons) else default


# ======================================================================= tree
def _layout_tree(node, H, bh, m=60, maxw=600):
    leaves = lambda n: 1 if not n[1] else sum(leaves(c) for c in n[1])
    depth = lambda n: 1 + max([depth(c) for c in n[1]] or [0])
    L, D = leaves(node), depth(node)
    slot = (W - 2 * m) / L
    bw = min(maxw, slot - 40)
    gy = (H - 2 * m - D * bh) / max(1, D - 1)
    out = []

    def walk(n, lvl, left):
        cx = m + (left + leaves(n) / 2) * slot
        y = m + lvl * (bh + gy)
        kids, on = [], "intern" in n[0].lower()
        off = left
        for c in n[1]:
            k = walk(c, lvl + 1, off)
            kids.append(k)
            on = on or k["on"]
            off += leaves(c)
        me = dict(label=n[0], x=cx - bw / 2, y=y, w=bw, h=bh, cx=cx, lvl=lvl, kids=kids, on=on,
                  intern="intern" in n[0].lower())
        out.append(me)
        return me

    walk(node, 0, 0)
    for n in out:
        others = [abs(o["cx"] - n["cx"]) for o in out if o is not n and o["lvl"] == n["lvl"]]
        room = min([maxw, 2 * (min(n["cx"], W - n["cx"]) - m)] + [o - 40 for o in others])
        n["w"] = max(bw, room)
        n["x"] = n["cx"] - n["w"] / 2
    return out, gy


def _tree_icon(label):
    l = label.lower()
    for k, v in (("intern", "star"), ("chief", "brief"), ("finance", "bank"), ("payroll", "calc"),
                 ("talent", "up"), ("operations", "folder"), ("human", "people")):
        if k in l:
            return v
    return "grid"


def tree(theme, node, box_w=560, box_h=200, gy=110):
    depth = lambda n: 1 + max([depth(c) for c in n[1]] or [0])
    D = depth(node)
    c = Canvas(120 + D * box_h + (D - 1) * gy, theme)
    t = c.t
    nodes, g = _layout_tree(node, c.h, 190 if theme != "records" else 200, maxw=760)
    for n in nodes:
        for k in sorted(n["kids"], key=lambda k: k["on"]):
            col, lw = (t["accent"], 10) if k["on"] else (t["mid"], 7)
            a, b = (n["cx"], n["y"] + n["h"]), (k["cx"], k["y"])
            if theme == "growth":
                c.curve(a, b, col, lw)
            else:
                ym = a[1] + g / 2
                c.line([a, (a[0], ym), (b[0], ym), b], col, lw)
                if theme == "ledger":
                    c.rect(b[0] - 10, ym - 10, 20, 20, fill=col)
    for n in nodes:
        x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        root = n["lvl"] == 0
        fill = t["main"] if root else t["accent"] if n["intern"] else t["soft"] if n["on"] else "#F4F5F6"
        on_acc = WHITE if theme == "growth" else t["dark"]
        fg = WHITE if root else on_acc if n["intern"] else t["dark"] if n["on"] else t["mute"]
        ic = _tree_icon(n["label"])
        wt = "b" if n["on"] else "r"
        if theme == "ledger":
            c.rect(x, y, w, h, fill=fill, line=t["main"] if n["on"] and not n["intern"] else None, lw=4)
            bar = t["accent"] if root else t["dark"] if n["intern"] else t["main"] if n["on"] else "#C5CCC8"
            c.rect(x, y, 130, h, fill=bar)
            c.icon(ic, x + 65, y + h / 2, 36, WHITE, bar)
            c.text((x + 155, y + 15, w - 175, h - 30), n["label"], 50, "h" if root else wt, fg, "l")
        elif theme == "growth":
            c.rect(x, y, w, h, fill=fill, r=70)
            disc = t["accent"] if root else WHITE if n["intern"] else t["main"] if n["on"] else "#CFC8D8"
            c.circ(x + 78, y + h / 2, 54, fill=disc)
            c.icon(ic, x + 78, y + h / 2, 29, t["accent"] if n["intern"] else WHITE, disc)
            c.text((x + 150, y + 15, w - 180, h - 30), n["label"].replace("\n", " "), 46, wt, fg, "l")
        else:
            tab = t["dark"] if root else mix(t["accent"], "#000000", .2) if n["intern"] else t["main"] if n["on"] else "#C9D1D3"
            c.poly([(x, y + 40), (x, y), (x + 190, y), (x + 230, y + 40)], tab)
            c.rect(x, y + 30, w, h - 30, fill=fill, line=tab, lw=5, r=10)
            c.rect(x, y + 30, w, 14, fill=tab)
            c.icon(ic, x + 80, y + 30 + (h - 30) / 2 + 5, 36, fg if root or n["intern"] else tab, fill)
            c.text((x + 145, y + 55, w - 170, h - 70), n["label"], 46, wt, fg, "l")
    return c.done()


# ====================================================================== gantt
def gantt(theme, rows, weeks, week_labels=None):
    m, lab, rh, hh = 50, 1020, 132, 180
    H = 120 + 160 + len(rows) * rh
    c = Canvas(H, theme)
    t = c.t
    gx = m + lab
    cw = (W - m - gx) / weeks
    top = m + hh
    bottom = top + len(rows) * rh
    labels = week_labels or [""] * weeks
    full = lambda s, e: s == 1 and e == weeks and weeks > 1

    if theme == "ledger":
        c.rect(m, m, W - 2 * m, hh, fill=t["dark"])
        c.say(m + 40, m + hh / 2, "Activity / focus", 56, "h", WHITE, "lm")
        for i, (label, s, e) in enumerate(rows):
            y = top + i * rh
            if i % 2:
                c.rect(m, y, W - 2 * m, rh, fill=t["soft"])
            c.text((m + 40, y + 10, lab - 80, rh - 20), label, 54, "b" if full(s, e) else "r", align="l")
        for k in range(weeks):
            x = gx + k * cw
            c.say(x + cw / 2, m + 62, f"Wk {k + 1}", 46, "h", WHITE)
            c.say(x + cw / 2, m + 125, labels[k], 40, "r", t["mid"])
            c.line([(x, m), (x, bottom)], t["mid"] if k else t["accent"], 3)
            c.line([(x, m + 20), (x, top - 20)], mix(t["dark"], WHITE, .3), 3)
        for i, (label, s, e) in enumerate(rows):
            y = top + i * rh
            c.line([(m, y + rh), (W - m, y + rh)], t["mid"], 3)
            x0, x1 = gx + (s - 1) * cw + 12, gx + e * cw - 12
            col = t["accent"] if full(s, e) else t["main"]
            c.rect(x0, y + 32, x1 - x0, rh - 64, fill=col)
            c.rect(x0, y + 32, 14, rh - 64, fill=mix(col, "#000000", .35))
        c.line([(gx, m), (gx, bottom)], t["accent"], 5)
        c.line([(gx + 12, top), (gx + 12, bottom)], t["accent"], 3)
        c.rect(m, m, W - 2 * m, bottom - m, line=t["dark"], lw=5)
        c.line([(m, bottom + 12), (W - m, bottom + 12)], t["dark"], 4)
    elif theme == "growth":
        c.say(m + 20, m + hh / 2, "Activity / focus", 54, "h", t["dark"], "lm")
        for k in range(weeks):
            x = gx + k * cw
            c.rect(x + 8, top, cw - 16, bottom - top, fill="#F7F4FB", r=30)
            c.say(x + cw / 2, m + 60, f"Wk {k + 1}", 44, "h", t["main"])
            c.say(x + cw / 2, m + 122, labels[k], 36, "r", t["mute"])
        n = len(rows)
        for i, (label, s, e) in enumerate(rows):
            y = top + i * rh + rh / 2
            col = t["accent"] if full(s, e) else mix("#A47BCB", t["dark"], i / max(1, n - 2))
            c.circ(m + 36, y, 16, fill=col)
            c.text((m + 80, y - rh / 2 + 8, lab - 110, rh - 16), label, 46, "b" if full(s, e) else "r", align="l")
            x0, x1 = gx + (s - 1) * cw + 16, gx + e * cw - 16
            c.rect(x0, y - 30, x1 - x0, 60, fill=col, r=30)
            c.circ(x1 - 30, y, 12, fill=WHITE)
    else:
        c.rect(m, m + 30, lab - 30, hh - 50, fill=t["dark"], r=12)
        c.icon("cal", m + 75, m + 20 + hh / 2, 34, t["accent"], t["dark"])
        c.say(m + 140, m + 20 + hh / 2, "Activity / focus", 50, "h", WHITE, "lm")
        for k in range(weeks):
            x = gx + k * cw
            c.rect(x + 8, m, cw - 16, hh - 20, fill=t["soft"], line=t["main"], lw=4, r=14)
            c.rect(x + 8, m, cw - 16, 72, fill=t["main"], r=14)
            c.rect(x + 8, m + 50, cw - 16, 22, fill=t["main"])
            c.say(x + cw / 2, m + 38, f"Wk {k + 1}", 40, "h", WHITE)
            c.say(x + cw / 2, m + 116, labels[k], 34, "r", t["dark"])
        for i, (label, s, e) in enumerate(rows):
            y = top + i * rh
            col = t["accent"] if full(s, e) else t["main"]
            c.rect(m, y + 10, W - 2 * m, rh - 20, fill=t["soft"] if i % 2 == 0 else "#F3F9F9", r=12)
            c.rect(m, y + 10, 18, rh - 20, fill=col)
            c.text((m + 55, y + 18, lab - 90, rh - 36), label, 44, "b" if full(s, e) else "r", align="l")
            for k in range(weeks):
                c.circ(gx + (k + .5) * cw, y + rh / 2, 9, fill=t["mid"])
            x0, x1 = gx + (s - 1) * cw + 14, gx + e * cw - 14
            c.rect(x0, y + 36, x1 - x0, rh - 72, fill=col, r=10)
            for k in range(s, e):
                c.line([(gx + k * cw, y + 46), (gx + k * cw, y + rh - 46)], mix(col, WHITE, .5), 4)
    return c.done()


# ======================================================================= flow
def _flow_h(n, per_row, box_h):
    rows = math.ceil(n / min(per_row, n))
    return 140 + rows * box_h + (rows - 1) * 130


def flow(theme, steps, per_row=4, box_h=250, icons=None, **_):
    n = len(steps)
    c = Canvas(_flow_h(n, per_row, box_h), theme)
    t, H = c.t, c.h
    half = math.ceil(n / 2)
    if theme == "ledger":
        # a ruled index of the monthly file, read down the left page then the right
        gap, m = 150, 40
        pw = (W - 2 * m - gap) / 2
        rh = (H - 2 * m) / half
        for side in range(2):
            x = m + side * (pw + gap)
            c.rect(x, m, pw, H - 2 * m, fill="#FBFCFB", line=t["dark"], lw=5)
            c.line([(x + 130, m), (x + 130, H - m)], t["accent"], 4)
            c.line([(x + 142, m), (x + 142, H - m)], t["accent"], 3)
        for i, s in enumerate(steps):
            side, r = divmod(i, half)
            x, y = m + side * (pw + gap), m + r * rh
            last = i == n - 1
            if last:
                c.rect(x + 145, y + 3, pw - 150, rh - 8, fill=t["main"])
            elif r % 2:
                c.rect(x + 145, y, pw - 150, rh, fill=t["soft"])
            if r:
                c.line([(x, y), (x + pw, y)], t["mid"], 3)
            c.say(x + 65, y + rh / 2, f"{i + 1:02d}", 60, "h", t["accent"] if last else t["main"])
            bg = t["main"] if last else t["soft"] if r % 2 else "#FBFCFB"
            c.icon(_icon(icons, i), x + 230, y + rh / 2, 40, t["accent"] if last else t["main"], bg)
            c.text((x + 310, y + 12, pw - 340, rh - 24), s, 58, "b" if last else "r", WHITE if last else t["ink"], "l")
        xm = W / 2
        y1, y2 = H - m - rh / 2, m + rh / 2
        c.arrow([(m + pw + 8, y1), (xm, y1), (xm, y2), (m + pw + gap - 8, y2)], t["accent"], 9, 34)
    elif theme == "growth":
        # a rising path of steps
        m = 40
        sw = (W - 2 * m) / n
        base = 540
        rise = (H - 2 * m - base) / (n - 1)
        for i, s in enumerate(steps):
            x = m + i * sw
            y = H - m - base - i * rise
            col = t["accent"] if i == n - 1 else mix("#8E62BC", t["dark"], i / (n - 1))
            c.rect(x + 8, y + 70, sw - 16, H - m - y - 70, fill=mix(col, WHITE, .88), r=28)
            c.rect(x + 8, H - m - 24, sw - 16, 24, fill=col)
            c.circ(x + sw / 2, y + 70, 70, fill=col, line=WHITE, lw=8)
            c.icon(_icon(icons, i), x + sw / 2, y + 70, 34, WHITE, col)
            c.say(x + sw / 2, y + 185, f"{i + 1:02d}", 44, "h", mix(col, t["dark"], .25))
            c.text((x + 20, y + 225, sw - 40, 270), s, 46, "b" if i == n - 1 else "r", valign="t", lo=28)
    else:
        # an onboarding checklist in two columns
        m, gap = 40, 120
        pw = (W - 2 * m - gap) / 2
        rh = (H - 2 * m + 20) / half
        for i, s in enumerate(steps):
            side, r = divmod(i, half)
            x, y = m + side * (pw + gap), m + r * rh
            h = rh - 20
            last = i == n - 1
            bg = t["main"] if last else t["soft"]
            c.rect(x, y, pw, h, fill=bg, r=18)
            c.rect(x, y, 120, h, fill=t["accent"] if last else t["main"], r=18)
            c.rect(x + 100, y, 20, h, fill=t["accent"] if last else t["main"])
            c.say(x + 60, y + h / 2, str(i + 1), 62, "h", t["dark"] if last else WHITE)
            c.icon(_icon(icons, i), x + 200, y + h / 2, 38, WHITE if last else t["main"], bg)
            c.text((x + 275, y + 10, pw - 410, h - 20), s, 52, "b" if last else "r", WHITE if last else t["ink"], "l")
            c.icon("check", x + pw - 75, y + h / 2, 34, t["accent"] if last else t["main"], bg)
        xm = W / 2
        y1, y2 = H - m - (rh - 20) / 2, m + (rh - 20) / 2
        c.arrow([(m + pw + 6, y1), (xm, y1), (xm, y2), (m + pw + gap - 6, y2)], t["accent"], 9, 32)
    return c.done()


# ====================================================================== cycle
def _pt(cx, cy, r, a):
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def cycle(theme, items, centre_text, icons=None, centre_icon="doc", **_):
    c = Canvas(1560, theme)
    t, n = c.t, len(items)
    step = 360 / n
    if theme == "ledger":
        # segmented month wheel with a numbered key beside it
        cx, cy, R, r = 760, 780, 700, 360
        cols = [mix("#3F8264", t["dark"], i / (n - 1)) for i in range(n - 1)] + [t["accent"]]
        for i in range(n):
            a0, a1 = -90 + i * step + 1.5, -90 + (i + 1) * step - 1.5
            outer = [_pt(cx, cy, R, a0 + (a1 - a0) * k / 30) for k in range(31)]
            inner = [_pt(cx, cy, r, a1 - (a1 - a0) * k / 30) for k in range(31)]
            c.poly(outer + inner, cols[i])
            px, py = _pt(cx, cy, (R + r) / 2, (a0 + a1) / 2)
            fg = t["dark"] if i == n - 1 else WHITE
            c.icon(_icon(icons, i), px, py - 35, 62, fg, cols[i])
            c.say(px, py + 85, f"{i + 1:02d}", 58, "h", fg)
        c.circ(cx, cy, r - 40, fill=t["soft"], line=t["accent"], lw=8)
        c.icon(centre_icon, cx, cy - 120, 70, t["main"], t["soft"])
        c.text((cx - 240, cy - 20, 480, 190), centre_text, 72, "h", t["dark"])
        x0, rh = 1580, 1400 / n
        for i, s in enumerate(items):
            y = 80 + i * rh
            c.rect(x0, y + rh / 2 - 60, 120, 120, fill=cols[i])
            c.say(x0 + 60, y + rh / 2, str(i + 1), 62, "h", t["dark"] if i == n - 1 else WHITE)
            c.text((x0 + 160, y + 20, W - 50 - x0 - 160, rh - 40), s, 62, align="l")
            if i < n - 1:
                c.line([(x0, y + rh), (W - 50, y + rh)], t["mid"], 3)
    elif theme == "growth":
        cx, cy, R = W / 2, 780, 470
        c.circ(cx, cy, R, line=t["mid"], lw=26)
        cols = [mix("#8E62BC", t["dark"], i / (n - 1)) for i in range(n - 1)] + [t["accent"]]
        for i in range(n):
            a = -90 + i * step
            c.arc(cx, cy, R + 13, a + 14, a + step - 17, cols[i], 26)
            tip = _pt(cx, cy, R, a + step - 12)
            c.head(tip, math.radians(a + step - 12 + 90), cols[i], 62)
        c.circ(cx, cy, 270, fill=t["soft"])
        c.circ(cx, cy, 230, fill=t["main"])
        c.icon(centre_icon, cx, cy - 85, 55, t["accent"], t["main"])
        c.text((cx - 180, cy - 10, 360, 150), centre_text, 58, "h", WHITE)
        for i, s in enumerate(items):
            a = -90 + i * step
            px, py = _pt(cx, cy, R, a)
            c.circ(px, py, 105, fill=cols[i], line=WHITE, lw=12)
            c.icon(_icon(icons, i), px, py, 50, WHITE, cols[i])
            bx, by = _pt(px, py, 100, -45 if px >= cx - 1 else -135)
            c.circ(bx, by, 38, fill=WHITE, line=cols[i], lw=7)
            c.say(bx, by, str(i + 1), 42, "h", cols[i])
            co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
            if abs(co) < .2:
                c.text((px - 500, py - 290 if si < 0 else py + 125, 1000, 165), s, 56, "b", t["dark"])
            elif co > 0:
                c.text((px + 150, py - 120, W - 40 - px - 150, 240), s, 56, "b", t["dark"], "l")
            else:
                c.text((40, py - 120, px - 190, 240), s, 56, "b", t["dark"])
    else:
        # a closed loop of document cards
        per = math.ceil(n / 2)
        m, gap, ch = 50, 130, 470
        cw = (W - 2 * m - (per - 1) * gap) / per
        ytop, ybot = 60, 1560 - 60 - ch
        pos = []
        for i in range(n):
            row, k = divmod(i, per)
            col = k if row == 0 else per - 1 - k
            pos.append((m + col * (cw + gap), ytop if row == 0 else ybot))
        for i, (x, y) in enumerate(pos):
            x2, y2 = pos[(i + 1) % n]
            col = t["accent"] if i == n - 1 else t["main"]
            if y == y2:
                if x2 > x:
                    c.arrow([(x + cw + 15, y + ch / 2), (x2 - 15, y + ch / 2)], col, 12, 44)
                else:
                    c.arrow([(x - 15, y + ch / 2), (x2 + cw + 15, y + ch / 2)], col, 12, 44)
            elif y2 > y:
                c.arrow([(x + cw / 2, y + ch + 15), (x + cw / 2, y2 - 15)], col, 12, 44)
            else:
                c.arrow([(x + cw / 2, y - 15), (x + cw / 2, y2 + ch + 15)], col, 12, 44)
        bw, bh = 900, 300
        bx, by = W / 2 - bw / 2, 780 - bh / 2
        c.poly([(bx, by + 60), (bx, by), (bx + 300, by), (bx + 360, by + 60)], t["accent"])
        c.rect(bx, by + 50, bw, bh - 50, fill=t["dark"], r=20)
        c.icon(centre_icon, bx + 150, by + 175, 70, t["accent"], t["dark"])
        c.text((bx + 270, by + 70, bw - 310, bh - 90), centre_text, 70, "h", WHITE)
        for i, ((x, y), s) in enumerate(zip(pos, items)):
            f = 90
            c.poly([(x, y), (x + cw - f, y), (x + cw, y + f), (x + cw, y + ch), (x, y + ch)], t["soft"], t["main"], 6)
            c.poly([(x + cw - f, y), (x + cw - f, y + f), (x + cw, y + f)], t["mid"], t["main"], 5)
            c.circ(x + 80, y + 80, 46, fill=t["accent"])
            c.say(x + 80, y + 80, str(i + 1), 52, "h", t["dark"])
            c.circ(x + cw / 2, y + 165, 100, fill=t["main"])
            c.icon(_icon(icons, i), x + cw / 2, y + 165, 52, WHITE, t["main"])
            c.text((x + 40, y + 290, cw - 80, 150), s, 60, "b", t["dark"])
    return c.done()


# ======================================================================== hub
def hub(theme, centre_text, items, icons=None, centre_icon="people", **_):
    c = Canvas(1500, theme)
    t, n = c.t, len(items)
    half = math.ceil(n / 2)
    cw, ch = 760, 270
    gap = (1500 - 120 - half * ch) / max(1, half - 1)
    cx, cy = W / 2, 750
    boxes = []
    for i in range(n):
        side, k = divmod(i, half)
        x = 50 if side == 0 else W - 50 - cw
        y = 60 + k * (ch + gap)
        boxes.append((x, y, side))
        ex = x + cw if side == 0 else x
        c.curve((ex, y + ch / 2 + 20), (cx + (-250 if side == 0 else 250), cy + 40 + (k - (half - 1) / 2) * 100),
                t["mid"], 12, vertical=False)
        c.circ(ex, y + ch / 2 + 20, 18, fill=t["accent"])
    fw, fh = 560, 480
    fx, fy = cx - fw / 2, cy - fh / 2
    c.poly([(fx, fy + 80), (fx, fy), (fx + 230, fy), (fx + 300, fy + 80)], t["accent"])
    c.rect(fx + 40, fy + 40, fw - 80, 100, fill=WHITE, line=t["mid"], lw=5)
    c.rect(fx, fy + 80, fw, fh - 80, fill=t["main"], r=24)
    c.icon(centre_icon, cx, fy + 200, 65, t["accent"], t["main"])
    c.text((fx + 40, fy + 285, fw - 80, 170), centre_text, 66, "h", WHITE)
    for i, ((x, y, side), s) in enumerate(zip(boxes, items)):
        c.poly([(x, y + 50), (x, y), (x + 220, y), (x + 265, y + 50)], t["main"])
        c.rect(x, y + 40, cw, ch - 40, fill=t["soft"], line=t["main"], lw=6, r=16)
        c.circ(x + 130, y + 155, 78, fill=WHITE, line=t["mid"], lw=5)
        c.icon(_icon(icons, i), x + 130, y + 155, 42, t["main"], WHITE)
        c.text((x + 245, y + 60, cw - 280, ch - 80), s, 58, "b", t["dark"], "l")
    return c.done()


# =================================================================== converge
def _split(s):
    if "(" in s:
        a, b = s.split("(", 1)
        return a.strip(), b.rstrip(") ").strip()
    return s, ""


def converge(theme, items, target, bw=820, bh=190, icons=None, target_icon="doc", title="", **_):
    n = len(items)
    H = 120 + n * bh + (n - 1) * 60
    c = Canvas(H, theme)
    t = c.t
    if theme == "ledger":
        # a cover sheet laid out like a statement, closing on a total line
        x, w = 160, W - 320
        c.rect(x + 18, 58, w, H - 100, fill=t["mid"])
        c.rect(x, 40, w, H - 100, fill=WHITE, line=t["dark"], lw=5)
        hh, th = 130, 170
        c.rect(x, 40, w, hh, fill=t["dark"])
        c.say(x + 60, 40 + hh / 2, title, 60, "h", WHITE, "lm")
        c.rect(x, 40 + hh, w, 12, fill=t["accent"])
        rh = (H - 100 - hh - 12 - th - 30) / n
        for i, s in enumerate(items):
            y = 40 + hh + 12 + i * rh
            if i % 2:
                c.rect(x + 5, y, w - 10, rh, fill=t["soft"])
            bg = t["soft"] if i % 2 else WHITE
            c.icon(_icon(icons, i), x + 110, y + rh / 2, 42, t["main"], bg)
            head, rest = _split(s)
            if rest:
                c.text((x + 210, y + 10, 620, rh - 20), head, 60, "h", t["dark"], "l")
                c.text((x + 880, y + 10, w - 940, rh - 20), rest[0].upper() + rest[1:], 58, align="l")
            else:
                c.text((x + 210, y + 10, w - 270, rh - 20), head, 60, "h", t["dark"], "l")
            c.line([(x + 40, y + rh), (x + w - 40, y + rh)], t["mid"], 3)
        y = 40 + H - 100 - th
        c.line([(x, y - 18), (x + w, y - 18)], t["dark"], 5)
        c.rect(x, y, w, th, fill=t["main"])
        c.icon(target_icon, x + 110, y + th / 2, 48, t["accent"], t["main"])
        c.text((x + 210, y + 15, w - 270, th - 30), target, 66, "h", WHITE, "l")
    else:
        # inputs side by side, flowing down into one record
        m, gap, ch = 50, 50, 480
        cw = (W - 2 * m - (n - 1) * gap) / n
        tw_, th = 1500, 250
        tx, ty = (W - tw_) / 2, H - 50 - th
        for i, s in enumerate(items):
            x = m + i * (cw + gap)
            col = mix("#9C72C6", t["dark"], i / max(1, n - 1))
            end = (tx + 250 + i * (tw_ - 500) / max(1, n - 1), ty - 8)
            c.curve((x + cw / 2, 50 + ch), (end[0], end[1] - 30), col, 10)
            c.head(end, math.pi / 2, col, 44)
            c.rect(x, 50, cw, ch, fill=t["soft"], r=50)
            c.circ(x + cw / 2, 190, 95, fill=col)
            c.icon(_icon(icons, i), x + cw / 2, 190, 48, WHITE, col)
            c.text((x + 40, 310, cw - 80, 190), s, 52, "b", t["dark"])
        c.rect(tx, ty, tw_, th, fill=t["accent"], r=th / 2)
        c.circ(tx + th / 2, ty + th / 2, th / 2 - 30, fill=WHITE)
        c.icon(target_icon, tx + th / 2, ty + th / 2, 52, t["accent"], WHITE)
        c.text((tx + th + 10, ty + 30, tw_ - th - 110, th - 60), target, 60, "h", WHITE)
    return c.done()


LAYOUTS = {"flow": flow, "tree": tree, "cycle": cycle, "hub": hub, "converge": converge, "gantt": gantt}


def render(theme, kind, args, kwargs):
    return LAYOUTS[kind](theme, *args, **kwargs)

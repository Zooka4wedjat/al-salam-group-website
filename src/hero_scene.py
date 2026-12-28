"""Layered architectural composition for the hero.

The scene is a tiny 3D model: every slab is described in world space and
projected through one perspective camera, so the slabs share a single
vanishing direction the way a photographed architectural model does.  Each
slab is drawn as a top face, a visible thickness with a lit bronze hairline
along its upper rim, and a soft contact shadow underneath.

Nothing here touches the copy: the caller clips the drawing to a box that
stops short of the text column.
"""

import math

# --------------------------------------------------------------------------
# scene / camera
# --------------------------------------------------------------------------


def _rx(p, a):
    x, y, z = p
    c, s = math.cos(a), math.sin(a)
    return (x, y * c - z * s, y * s + z * c)


def _ry(p, a):
    x, y, z = p
    c, s = math.cos(a), math.sin(a)
    return (x * c + z * s, y, -x * s + z * c)


def _rz(p, a):
    x, y, z = p
    c, s = math.cos(a), math.sin(a)
    return (x * c - y * s, x * s + y * c, z)


def _rot(p, rx, ry, rz):
    return _rx(_ry(_rz(p, rz), ry), rx)


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def _pts(quad):
    return " ".join("%s,%s" % (_fmt(x), _fmt(y)) for x, y in quad)


class Plate:
    """One floating slab.

    c        centre in world units
    size     (width, depth) of the top face
    rot      (rx, ry, rz) in degrees
    thick    slab thickness in world units
    kind     'ivory' | 'glass' | 'bronze'
    chamfer  cut the four corners of the top face by this much (world units)
    shadow   contact-shadow strength
    rim      opacity of the bronze hairline
    """

    def __init__(self, c, size, rot=(0, 0, 0), thick=0.022, kind="ivory",
                 shadow=1.0, alpha=1.0, rim=0.55, chamfer=0.0, shade=0.0):
        self.c = c
        self.size = size
        self.rot = tuple(math.radians(a) for a in rot)
        self.thick = thick
        self.kind = kind
        self.shadow = shadow
        self.alpha = alpha
        self.rim = rim
        self.chamfer = chamfer
        self.shade = shade

    def flat(self):
        """True when the slab lies flat: thickness runs up the world y axis."""
        return abs(math.degrees(self.rot[0]) + 90) < 1e-6 and abs(self.rot[1]) < 1e-9


class Scene:
    def __init__(self, w, h, cam=9.0, focal=9.0, ppu=430.0, cx=None, cy=None, pitch=23.0):
        self.w, self.h = w, h
        self.cam = cam
        self.focal = focal
        self.ppu = ppu
        self.pitch = math.radians(pitch)
        self.cx = w * 0.5 if cx is None else cx
        self.cy = h * 0.5 if cy is None else cy
        self.plates = []

    # -- projection --------------------------------------------------------
    def project(self, p):
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        x, y, z = p[0], p[1] * cp - p[2] * sp, p[1] * sp + p[2] * cp
        d = self.cam - z
        if d < 0.2:
            d = 0.2
        s = self.focal / d
        return (self.cx + s * x * self.ppu, self.cy - s * y * self.ppu)

    def place(self, sx, sy, z):
        """World centre that lands a flat slab on screen point (sx, sy) at depth z."""
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        u = (self.cy - sy) / self.ppu
        v = (sx - self.cx) / self.ppu
        s = (self.focal + sp * u / cp) / (self.cam - z / cp)
        h = (u / s + z * sp) / cp
        return (v / s, h, z)

    def _ring(self, pl):
        """Local perimeter of the top face, anticlockwise in screen terms."""
        hw, hh = pl.size[0] * 0.5, pl.size[1] * 0.5
        ch = pl.chamfer
        if ch <= 0:
            return [(sx * hw, sy * hh) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return [
            (-hw + ch, -hh), (hw - ch, -hh), (hw, -hh + ch), (hw, hh - ch),
            (hw - ch, hh), (-hw + ch, hh), (-hw, hh - ch), (-hw, -hh + ch),
        ]

    def _faces(self, pl):
        ht = pl.thick * 0.5
        top, bot = [], []
        for lx, ly in self._ring(pl):
            for zz, bucket in ((ht, top), (-ht, bot)):
                p = _rot((lx, ly, zz), *pl.rot)
                bucket.append((p[0] + pl.c[0], p[1] + pl.c[1], p[2] + pl.c[2]))
        return top, bot

    def add(self, pl):
        self.plates.append(pl)
        return pl

    # -- svg ---------------------------------------------------------------
    def svg(self, prefix, background=None):
        defs = []
        body = []
        for i, pl in enumerate(sorted(self.plates, key=lambda p: p.c[2])):
            top, bot = self._faces(pl)
            pt = [self.project(p) for p in top]
            pb = [self.project(p) for p in bot]
            tid = "%st%d" % (prefix, i)
            sid = "%ss%d" % (prefix, i)
            if pl.kind == "glass":
                stops = [("0%", "#b2c1c0", 0.80), ("54%", "#cfdcda", 0.84),
                         ("100%", "#ecf4f3", 0.90)]
                side = [("0%", "#cddcdb", 0.90), ("100%", "#8fa3a6", 0.88)]
                rim_col, rim_op = "#9a7a4e", 0.72
                edge_col, edge_op, edge_w = "#8fd2e6", 1.0, 2.0
            elif pl.kind == "stone":
                stops = [("0%", "#eeebe4", 1.0), ("58%", "#f8f7f3", 1.0),
                         ("100%", "#ffffff", 1.0)]
                side = [("0%", "#d9d2c3", 1.0), ("100%", "#a79f8d", 1.0)]
                rim_col, rim_op = "#8f7048", 0.95
                edge_col, edge_op, edge_w = "#ffffff", 1.0, 1.6
            elif pl.kind == "bronze":
                stops = [("0%", "#dedcd6", 0.92), ("100%", "#efeeea", 0.94)]
                side = [("0%", "#cfccc3", 0.95), ("100%", "#b2aea4", 0.95)]
                rim_col, rim_op = "#a8895f", 0.55
                edge_col, edge_op, edge_w = "#ffffff", 0.5, 1.0
            else:
                stops = [("0%", "#cbc7bd", 1.0), ("56%", "#e2ded3", 1.0),
                         ("100%", "#f7f4ed", 1.0)]
                side = [("0%", "#c3bdb1", 1.0), ("100%", "#989286", 1.0)]
                rim_col, rim_op = "#9a7a4e", min(1.0, pl.rim * 1.7)
                edge_col, edge_op, edge_w = "#ffffff", 0.95, 1.2

            # top-face gradient: far edge -> near edge
            far = _mid(pt[4], pt[5]) if pl.chamfer else _mid(pt[2], pt[3])
            near = _mid(pt[0], pt[1])
            g = ['<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s" gradientUnits="userSpaceOnUse">'
                 % (tid, _fmt(far[0]), _fmt(far[1]), _fmt(near[0]), _fmt(near[1]))]
            for off, col, op in stops:
                g.append('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (off, col, op))
            g.append("</linearGradient>")

            # side faces: lit at the top of the band, darker underneath
            sy_top = min(p[1] for p in pt)
            sy_bot = max(p[1] for p in pb)
            g.append('<linearGradient id="%s" x1="0" y1="%s" x2="0" y2="%s" gradientUnits="userSpaceOnUse">'
                     % (sid, _fmt(sy_top), _fmt(sy_bot)))
            for off, col, op in side:
                g.append('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (off, col, op))
            g.append("</linearGradient>")
            defs.extend(g)

            # contact shadow: the slab lifted and blurred beneath the drawing
            if pl.shadow:
                dy = 8 + 22 * (1.0 - min(1.0, pl.shadow))
                dx = -4 - 10 * (1.0 - min(1.0, pl.shadow))
                sh = [(x + dx, y + dy) for x, y in pt]
                body.append('<polygon points="%s" fill="#7d7869" opacity="%s" filter="url(#%sblur)"/>'
                            % (_pts(sh), _fmt(0.86 * pl.shadow), prefix))
                tight = [(x + dx * 0.35, y + 5 + 6 * (1.0 - min(1.0, pl.shadow)))
                         for x, y in pt]
                body.append('<polygon points="%s" fill="#4f4b42" opacity="%s" '
                            'filter="url(#%stight)"/>'
                            % (_pts(tight), _fmt(0.72 * pl.shadow), prefix))

            body.append('<g opacity="%s">' % _fmt(pl.alpha))
            # thickness: only the faces turned towards the camera are worth drawing
            n = len(pt)
            for k in range(n):
                a, b = k, (k + 1) % n
                body.append('<polygon points="%s" fill="url(#%s)"/>'
                            % (_pts([pt[a], pt[b], pb[b], pb[a]]), sid))
            body.append('<polygon points="%s" fill="url(#%s)"/>' % (_pts(pt), tid))
            if pl.shade:
                body.append('<polygon points="%s" fill="#4b4740" opacity="%s"/>'
                            % (_pts(pt), _fmt(pl.shade)))
            body.append('<polygon points="%s" fill="none" stroke="%s" stroke-opacity="%s" '
                        'stroke-width="1" vector-effect="non-scaling-stroke"/>'
                        % (_pts(pt), rim_col, _fmt(rim_op)))
            near = _near_chain(pt)
            if len(near) > 1:
                body.append('<polyline points="%s" fill="none" stroke="%s" stroke-opacity="%s" '
                            'stroke-width="%s" stroke-linecap="round" vector-effect="non-scaling-stroke"/>'
                            % (_pts([(x, y - 1.3) for x, y in near]), edge_col,
                               _fmt(edge_op), _fmt(edge_w)))
            body.append("</g>")
        defs.append('<filter id="%sblur" x="-45%%" y="-45%%" width="190%%" height="190%%">'
                    '<feGaussianBlur stdDeviation="7"/></filter>' % prefix)
        defs.append('<filter id="%stight" x="-40%%" y="-40%%" width="180%%" height="180%%">'
                    '<feGaussianBlur stdDeviation="2.2"/></filter>' % prefix)
        par = "none" if prefix == "d" else "xMidYMid slice"
        out = ['<svg class="geo-%s" viewBox="0 0 %d %d" preserveAspectRatio="%s" '
               'aria-hidden="true" focusable="false">' % (prefix, self.w, self.h, par),
               "<defs>", "".join(defs), "</defs>"]
        if background:
            out.append(background)
        out.extend(body)
        out.append("</svg>")
        return "".join(out)


def _near_chain(pt):
    """The bottom boundary of a convex screen polygon, left corner to right."""
    n = len(pt)
    li = min(range(n), key=lambda i: pt[i][0])
    ri = max(range(n), key=lambda i: pt[i][0])
    def walk(step):
        out, i = [], li
        while True:
            out.append(pt[i])
            if i == ri:
                return out
            i = (i + step) % n
    fwd, bwd = walk(1), walk(-1)
    return fwd if sum(p[1] for p in fwd) >= sum(p[1] for p in bwd) else bwd


def _mid(a, b):
    return ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)


# --------------------------------------------------------------------------
# the two compositions
# --------------------------------------------------------------------------


def desktop():
    """One architectural structure: a back wall, floor planes running off the
    frame and glass sheets set into the gaps between them."""
    s = Scene(1600, 760, cam=9.2, focal=9.2, ppu=430, cx=800, cy=330, pitch=23)

    def add(sx, sy, z, size, plan, **kw):
        kw.setdefault("rot", (-90, 0, plan))
        kw.setdefault("chamfer", 0.055)
        s.add(Plate(s.place(sx, sy, z), size, **kw))

    def stand(sx, sy, z, size, yaw, **kw):
        kw.setdefault("rot", (0, yaw, 0))
        kw.setdefault("chamfer", 0.06)
        s.add(Plate(s.place(sx, sy, z), size, **kw))

    # --- the back wall the structure is built against ----------------------
    stand(470, 200, -3.05, (2.6, 2.2), 24, kind="ivory", thick=0.032,
          shadow=0.3, rim=0.4, shade=0.10)
    stand(150, 180, -2.55, (1.35, 1.8), -34, kind="glass", thick=0.018,
          shadow=0.3, rim=0.5, shade=0.07)

    # --- upper planes, running off the top and left edges ------------------
    add(200, 60, -2.75, (1.95, 1.08), 10, kind="glass", thick=0.016, shadow=0.45, shade=0.06)
    add(430, 40, -2.60, (1.85, 1.02), 40, kind="ivory", thick=0.030,
        shadow=0.62, rim=0.5, shade=0.07)
    add(90, 250, -2.35, (1.75, 0.98), 25, kind="ivory", thick=0.028,
        shadow=0.6, rim=0.45, shade=0.05)
    add(305, 215, -2.20, (1.72, 0.96), 50, kind="glass", thick=0.016, shadow=0.55, shade=0.04)
    add(625, 130, -2.05, (1.60, 0.90), 4, kind="ivory", thick=0.026,
        shadow=0.5, rim=0.4, shade=0.05)

    # --- middle planes, crossing under the wall ----------------------------
    add(150, 430, -1.80, (1.85, 1.02), 35, kind="glass", thick=0.016, shadow=0.7, shade=0.03)
    add(400, 380, -1.60, (1.62, 0.92), 12, kind="ivory", thick=0.028,
        shadow=0.6, rim=0.45, shade=0.03)
    add(645, 335, -1.42, (1.50, 0.86), 55, kind="glass", thick=0.016, shadow=0.55, shade=0.02)
    stand(760, 430, -1.25, (1.15, 1.5), 34, kind="glass", thick=0.018, shadow=0.3, shade=0.02)

    # --- lower planes, running off the bottom edge -------------------------
    add(285, 625, -1.05, (1.95, 1.08), 20, kind="glass", thick=0.016, shadow=0.72)
    add(565, 695, -0.80, (1.85, 1.02), 44, kind="ivory", thick=0.028,
        shadow=0.66, rim=0.45)
    add(770, 565, -0.55, (1.42, 0.80), 8, kind="glass", thick=0.016, shadow=0.55)

    # --- the platform the mark rides --------------------------------------
    add(463, 512, 0.30, (0.84, 0.84), 44, kind="stone", thick=0.056,
        shadow=1.6, rim=0.85)
    return s.svg("d", None)


def mobile():
    """The same structure, composed vertically: a lit wall, glass sheets set
    into it, and floor planes resolving into the page below the mark."""
    s = Scene(430, 330, cam=8.4, focal=8.4, ppu=430, cx=215, cy=150, pitch=21)

    def add(sx, sy, z, size, plan, **kw):
        kw.setdefault("rot", (-90, 0, plan))
        kw.setdefault("chamfer", 0.075)
        s.add(Plate(s.place(sx, sy, z), size, **kw))

    def stand(sx, sy, z, size, yaw, **kw):
        kw.setdefault("rot", (0, yaw, 0))
        kw.setdefault("chamfer", 0.08)
        s.add(Plate(s.place(sx, sy, z), size, **kw))

    # the wall the composition is built against
    stand(215, 130, -1.85, (1.70, 1.45), 21, kind="ivory", thick=0.026,
          shadow=0.45, rim=0.7, shade=0.14)
    stand(70, 130, -1.55, (1.15, 1.3), -38, kind="glass", thick=0.016,
          shadow=0.4, rim=0.7, shade=0.11)

    # glass sheets set into the wall, overlapping each other
    add(30, 55, -1.30, (2.25, 1.32), 44, kind="glass", thick=0.016, shadow=0.6, shade=0.10)
    add(415, 90, -1.15, (2.05, 1.22), -36, kind="glass", thick=0.016, shadow=0.6, shade=0.08)
    add(-25, 205, -0.85, (2.15, 1.28), 60, kind="glass", thick=0.016, shadow=0.7, shade=0.04)
    add(460, 195, -0.70, (2.05, 1.22), -52, kind="glass", thick=0.016, shadow=0.7, shade=0.04)

    # floor planes under the mark, resolving into the page
    add(215, 320, -0.45, (2.60, 1.40), 16, kind="ivory", thick=0.028,
        shadow=0.7, rim=0.45)
    add(120, 345, -0.20, (2.15, 1.22), 38, kind="glass", thick=0.016, shadow=0.65)
    add(330, 360, -0.05, (1.90, 1.10), -14, kind="glass", thick=0.016, shadow=0.6)
    return s.svg("m", None)

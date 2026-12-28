"""Layered architectural composition for the hero.

The scene is a tiny 3D model: every slab is described in world space and
projected through one perspective camera, so the slabs share a single
vanishing direction the way a photographed architectural model does.  Each
slab is drawn as a top face, its real side faces (flat-shaded from their own
normals, so the thickness reads as solid material rather than a smear), a lit
bronze hairline along the upper rim, and a shadow that is cast onto whichever
slab lies behind and below it.

Depth comes from the geometry: the panels overlap, their edges cross in front
of one another, and the shadow of each panel is clipped to the surface it
actually lands on, so the darkness collects at the intersections instead of
washing over the whole composition.

Nothing here touches the copy: the caller clips the drawing to a box that
stops short of the text column.
"""

import math

# --------------------------------------------------------------------------
# small vector / colour helpers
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


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(v):
    l = math.sqrt(_dot(v, v)) or 1.0
    return (v[0] / l, v[1] / l, v[2] / l)


def _rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _shade(h, k):
    r, g, b = _rgb(h)
    f = lambda v: max(0, min(255, int(round(v * k))))
    return "#%02x%02x%02x" % (f(r), f(g), f(b))


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def _pts(quad):
    return " ".join("%s,%s" % (_fmt(x), _fmt(y)) for x, y in quad)


def _mid(a, b):
    return ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)


# one soft key light, high and to the right of the model
LIGHT = _norm((-0.40, 0.84, -0.36))


# --------------------------------------------------------------------------
# the slab
# --------------------------------------------------------------------------


class Plate:
    """One architectural panel.

    c        centre in world units
    size     (width, depth) of the top face
    rot      (rx, ry, rz) in degrees
    thick    slab thickness in world units
    kind     'ivory' | 'glass' | 'stone' | 'bronze'
    chamfer  cut the four corners of the top face by this much (world units)
    shadow   how strongly this panel shades what is beneath it
    rim      opacity of the bronze hairline
    shade    extra value mixed into the top face, used to separate the layers
    """

    def __init__(self, c, size, rot=(0, 0, 0), thick=0.022, kind="ivory",
                 shadow=1.0, alpha=1.0, rim=0.55, chamfer=0.0, shade=0.0,
                 far_shade=0.0, rim_near=False, edge_fade=0.0,
                 edge_fade_w=30.0):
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
        # value ramp towards the far edge, so a plate whose back edge passes
        # behind the mark dissolves into the surface behind it
        self.far_shade = far_shade
        # draw the bronze hairline only along the near edge, never across the
        # back of the plate
        self.rim_near = rim_near
        # soft value fall-off inside the far edges, so the back of the plate
        # meets the surface behind it without drawing a line
        self.edge_fade = edge_fade
        self.edge_fade_w = edge_fade_w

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
        order = sorted(self.plates, key=lambda p: p.c[2])
        geo = []
        for pl in order:
            top, bot = self._faces(pl)
            geo.append({
                "pl": pl, "top": top, "bot": bot,
                "pt": [self.project(p) for p in top],
                "pb": [self.project(p) for p in bot],
            })

        # -- definitions: top-face gradients and one clip per panel ---------
        for i, g in enumerate(geo):
            pl, pt = g["pl"], g["pt"]
            tid = "%st%d" % (prefix, i)
            if pl.kind == "glass":
                stops = [("0%", "#b2c1c0", 0.80), ("54%", "#cfdcda", 0.84),
                         ("100%", "#ecf4f3", 0.90)]
                side_base = "#d8e0dc"
                rim_col, rim_op = "#9a7a4e", 0.72
                edge_col, edge_op, edge_w = "#8fd2e6", 1.0, 2.0
            elif pl.kind == "stone":
                stops = [("0%", "#e6e2d8", 1.0), ("58%", "#f6f4ee", 1.0),
                         ("100%", "#ffffff", 1.0)]
                side_base = "#e8ddc6"
                rim_col, rim_op = "#8f7048", 0.95
                edge_col, edge_op, edge_w = "#ffffff", 1.0, 1.6
            elif pl.kind == "bronze":
                stops = [("0%", "#dedcd6", 0.92), ("100%", "#efeeea", 0.94)]
                side_base = "#dcd8ce"
                rim_col, rim_op = "#a8895f", 0.55
                edge_col, edge_op, edge_w = "#ffffff", 0.5, 1.0
            else:
                stops = [("0%", "#cbc7bd", 1.0), ("56%", "#e2ded3", 1.0),
                         ("100%", "#f7f4ed", 1.0)]
                side_base = "#e4dbc9"
                rim_col, rim_op = "#9a7a4e", min(1.0, pl.rim * 1.7)
                edge_col, edge_op, edge_w = "#ffffff", 0.95, 1.2
            g["side_base"] = side_base
            g["rim"] = (rim_col, rim_op)
            g["edge"] = (edge_col, edge_op, edge_w)

            far = _mid(pt[4], pt[5]) if pl.chamfer else _mid(pt[2], pt[3])
            near = _mid(pt[0], pt[1])
            grad = ['<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s" '
                    'gradientUnits="userSpaceOnUse">'
                    % (tid, _fmt(far[0]), _fmt(far[1]), _fmt(near[0]), _fmt(near[1]))]
            for off, col, op in stops:
                grad.append('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (off, col, op))
            grad.append("</linearGradient>")
            defs.extend(grad)

            # the side band darkens towards the surface it stands on
            gy1 = min(p[1] for p in pt)
            gy2 = max(p[1] for p in g["pb"])
            side_grad = ['<linearGradient id="%sd%d" x1="0" y1="%s" x2="0" y2="%s" '
                         'gradientUnits="userSpaceOnUse">'
                         % (prefix, i, _fmt(gy1), _fmt(gy2)),
                         '<stop offset="0%" stop-color="#3a362e" stop-opacity="0"/>',
                         '<stop offset="100%" stop-color="#3a362e" stop-opacity="0.14"/>',
                         "</linearGradient>"]
            defs.extend(side_grad)
            if pl.far_shade:
                defs.append('<linearGradient id="%sf%d" x1="%s" y1="%s" x2="%s" y2="%s" '
                            'gradientUnits="userSpaceOnUse">'
                            '<stop offset="0%%" stop-color="#6f6a5e" stop-opacity="%s"/>'
                            '<stop offset="62%%" stop-color="#6f6a5e" stop-opacity="0"/>'
                            '</linearGradient>'
                            % (prefix, i, _fmt(far[0]), _fmt(far[1]), _fmt(near[0]),
                               _fmt(near[1]), _fmt(pl.far_shade)))
            defs.append('<clipPath id="%sc%d"><polygon points="%s"/></clipPath>'
                        % (prefix, i, _pts(pt)))

        defs.append('<filter id="%sblur" x="-45%%" y="-45%%" width="190%%" height="190%%">'
                    '<feGaussianBlur stdDeviation="7"/></filter>' % prefix)
        defs.append('<filter id="%stight" x="-40%%" y="-40%%" width="180%%" height="180%%">'
                    '<feGaussianBlur stdDeviation="2.2"/></filter>' % prefix)
        defs.append('<filter id="%scast" x="-40%%" y="-40%%" width="180%%" height="180%%">'
                    '<feGaussianBlur stdDeviation="9"/></filter>' % prefix)
        defs.append('<filter id="%sedge" x="-30%%" y="-30%%" width="160%%" height="160%%">'
                    '<feGaussianBlur stdDeviation="2.2"/></filter>' % prefix)

        # -- ambient shadow under every panel -------------------------------
        for g in geo:
            pl, pt = g["pl"], g["pt"]
            if not pl.shadow:
                continue
            st = min(1.0, pl.shadow)
            dy = 14 + 26 * (1.0 - st)
            dx = -6 - 10 * (1.0 - st)
            sh = [(x + dx, y + dy) for x, y in pt]
            body.append('<polygon points="%s" fill="#7d7869" opacity="%s" filter="url(#%sblur)"/>'
                        % (_pts(sh), _fmt(0.70 * pl.shadow), prefix))
            # the defined band the panel throws where it meets the surface below
            tight = [(x + dx * 0.30, y + 15 + 6 * (1.0 - st)) for x, y in pt]
            body.append('<polygon points="%s" fill="#4f4b42" opacity="%s" '
                        'filter="url(#%stight)"/>'
                        % (_pts(tight), _fmt(min(0.92, 0.70 * pl.shadow)), prefix))

        # -- panels, back to front, each receiving what falls on it ----------
        for i, g in enumerate(geo):
            pl, pt, pb = g["pl"], g["pt"], g["pb"]

            # shadows cast by the panels in front of this one, clipped to it
            for j in range(i + 1, len(geo)):
                f = geo[j]
                if f["pl"].c[2] <= pl.c[2]:
                    continue
                st = min(1.0, f["pl"].shadow or 0.35)
                wide = [(x - 18, y + 30) for x, y in f["pt"]]
                tight = [(x - 7, y + 13) for x, y in f["pt"]]
                body.append('<g clip-path="url(#%sc%d)">' % (prefix, i))
                body.append('<polygon points="%s" fill="#6b665a" opacity="%s" '
                            'filter="url(#%scast)"/>' % (_pts(wide), _fmt(0.16 * st), prefix))
                body.append('<polygon points="%s" fill="#4a463d" opacity="%s" '
                            'filter="url(#%sedge)"/>' % (_pts(tight), _fmt(0.40 * st), prefix))
                body.append("</g>")

            body.append('<g opacity="%s">' % _fmt(pl.alpha))

            # side faces, flat-shaded from their own world normals
            dn = _rot((0, 0, -1), *pl.rot)
            n = len(pt)
            for k in range(n):
                a, b = k, (k + 1) % n
                wa, wb = g["top"][a], g["top"][b]
                e = (wb[0] - wa[0], wb[1] - wa[1], wb[2] - wa[2])
                nv = _norm(_cross(e, dn))
                mid = ((wa[0] + wb[0]) * 0.5, (wa[1] + wb[1]) * 0.5, (wa[2] + wb[2]) * 0.5)
                out = (mid[0] - pl.c[0], mid[1] - pl.c[1], mid[2] - pl.c[2])
                if _dot(nv, out) < 0:
                    nv = (-nv[0], -nv[1], -nv[2])
                lam = max(0.0, _dot(nv, LIGHT))
                k2 = 0.80 + 0.22 * lam
                quad = [pt[a], pt[b], pb[b], pb[a]]
                body.append('<polygon points="%s" fill="%s"/>'
                            % (_pts(quad), _shade(g["side_base"], k2)))
                body.append('<polygon points="%s" fill="url(#%sd%d)"/>'
                            % (_pts(quad), prefix, i))

            body.append('<polygon points="%s" fill="url(#%st%d)"/>' % (_pts(pt), prefix, i))
            if pl.far_shade:
                body.append('<polygon points="%s" fill="url(#%sf%d)"/>' % (_pts(pt), prefix, i))
            if pl.edge_fade:
                cx0 = sum(p[0] for p in pt) / len(pt)
                cy0 = sum(p[1] for p in pt) / len(pt)
                fm = _mid(pt[4], pt[5]) if pl.chamfer else _mid(pt[2], pt[3])
                fd = (fm[0] - cx0, fm[1] - cy0)
                fl = math.hypot(*fd) or 1.0
                fd = (fd[0] / fl, fd[1] / fl)
                n = len(pt)
                for k in range(n):
                    a, b = pt[k], pt[(k + 1) % n]
                    ex, ey = b[0] - a[0], b[1] - a[1]
                    el = math.hypot(ex, ey) or 1.0
                    nv = (ey / el, -ex / el)
                    mx, my = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
                    if nv[0] * (mx - cx0) + nv[1] * (my - cy0) < 0:
                        nv = (-nv[0], -nv[1])
                    if nv[0] * fd[0] + nv[1] * fd[1] < 0.15:
                        continue
                    w = pl.edge_fade_w
                    band = [a, b, (b[0] - nv[0] * w, b[1] - nv[1] * w),
                            (a[0] - nv[0] * w, a[1] - nv[1] * w)]
                    gid = "%se%d_%d" % (prefix, i, k)
                    defs.append('<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s" '
                                'gradientUnits="userSpaceOnUse">'
                                '<stop offset="0%%" stop-color="#7a7566" stop-opacity="%s"/>'
                                '<stop offset="100%%" stop-color="#7a7566" stop-opacity="0"/>'
                                '</linearGradient>'
                                % (gid, _fmt(a[0]), _fmt(a[1]), _fmt(a[0] - nv[0] * w),
                                   _fmt(a[1] - nv[1] * w), _fmt(pl.edge_fade)))
                    body.append('<polygon points="%s" fill="url(#%s)"/>' % (_pts(band), gid))
            if pl.shade:
                body.append('<polygon points="%s" fill="#4b4740" opacity="%s"/>'
                            % (_pts(pt), _fmt(pl.shade)))

            # the dark line where this panel's underside meets what is below
            pnear = _near_chain(pb)
            if len(pnear) > 1:
                body.append('<polyline points="%s" fill="none" stroke="#7f7869" '
                            'stroke-opacity="0.42" stroke-width="1.5" stroke-linecap="round" '
                            'vector-effect="non-scaling-stroke"/>' % _pts(pnear))

            rim_col, rim_op = g["rim"]
            near = _near_chain(pt)
            if pl.rim_near and len(near) > 1:
                body.append('<polyline points="%s" fill="none" stroke="%s" stroke-opacity="%s" '
                            'stroke-width="1" stroke-linecap="round" vector-effect="non-scaling-stroke"/>'
                            % (_pts(near), rim_col, _fmt(rim_op)))
            else:
                body.append('<polygon points="%s" fill="none" stroke="%s" stroke-opacity="%s" '
                            'stroke-width="1" vector-effect="non-scaling-stroke"/>'
                            % (_pts(pt), rim_col, _fmt(rim_op)))
            edge_col, edge_op, edge_w = g["edge"]
            if len(near) > 1:
                body.append('<polyline points="%s" fill="none" stroke="%s" stroke-opacity="%s" '
                            'stroke-width="%s" stroke-linecap="round" vector-effect="non-scaling-stroke"/>'
                            % (_pts([(x, y - 1.3) for x, y in near]), edge_col,
                               _fmt(edge_op), _fmt(edge_w)))
            body.append("</g>")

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
        kw.setdefault("rim_near", True)
        s.add(Plate(s.place(sx, sy, z), size, **kw))

    def stand(sx, sy, z, size, yaw, **kw):
        kw.setdefault("rot", (0, yaw, 0))
        kw.setdefault("chamfer", 0.06)
        kw.setdefault("rim_near", True)
        s.add(Plate(s.place(sx, sy, z), size, **kw))

    # --- the back wall the structure is built against ----------------------
    stand(470, 200, -3.70, (2.6, 2.2), 24, kind="ivory", thick=0.050,
          shadow=0.3, rim=0.4, shade=0.17)
    stand(150, 180, -3.05, (1.35, 1.8), -34, kind="glass", thick=0.034,
          shadow=0.3, rim=0.5, shade=0.14)

    # --- upper planes, running off the top and left edges ------------------
    add(200, 60, -3.35, (1.95, 1.08), 10, kind="glass", thick=0.030, shadow=0.45, shade=0.13)
    add(430, 40, -3.10, (1.85, 1.02), 40, kind="ivory", thick=0.058,
        shadow=0.62, rim=0.5, shade=0.12)
    add(90, 250, -2.70, (1.75, 0.98), 25, kind="ivory", thick=0.056,
        shadow=0.6, rim=0.45, shade=0.11)
    add(305, 215, -2.45, (1.72, 0.96), 50, kind="glass", thick=0.032, shadow=0.55, shade=0.12)
    add(625, 130, -2.10, (1.60, 0.90), 4, kind="ivory", thick=0.052,
        shadow=0.5, rim=0.4, shade=0.08)

    # --- middle planes, crossing under the wall ----------------------------
    add(150, 430, -1.60, (1.85, 1.02), 35, kind="glass", thick=0.032, shadow=0.7, shade=0.10)
    add(400, 420, -1.25, (1.62, 0.92), 12, kind="ivory", thick=0.060,
        shadow=0.6, rim=0.45, shade=0.06)
    add(645, 392, -0.85, (1.50, 0.86), 55, kind="glass", thick=0.032, shadow=0.55, shade=0.07)
    stand(842, 430, -0.55, (1.15, 1.5), 34, kind="glass", thick=0.032, shadow=0.3, shade=0.05)

    # --- lower planes, running off the bottom edge -------------------------
    add(285, 625, -0.20, (1.95, 1.08), 20, kind="glass", thick=0.034, shadow=0.72, shade=0.04)
    add(565, 695, 0.25, (1.85, 1.02), 44, kind="ivory", thick=0.066,
        shadow=0.66, rim=0.45, shade=0.02)
    add(770, 565, 0.65, (1.42, 0.80), 8, kind="glass", thick=0.034, shadow=0.55)

    # --- the platform the mark rides --------------------------------------
    add(463, 512, 1.05, (0.84, 0.84), 44, kind="stone", thick=0.078,
        shadow=1.6, rim=0.85, rim_near=True, edge_fade=0.62, edge_fade_w=46.0)
    return s.svg("d", None)


def mobile():
    """The same structure, composed vertically: a lit wall, glass sheets set
    into it, and floor planes resolving into the page below the mark."""
    s = Scene(430, 330, cam=8.4, focal=8.4, ppu=430, cx=215, cy=150, pitch=21)

    def add(sx, sy, z, size, plan, **kw):
        kw.setdefault("rot", (-90, 0, plan))
        kw.setdefault("chamfer", 0.075)
        kw.setdefault("rim_near", True)
        s.add(Plate(s.place(sx, sy, z), size, **kw))

    def stand(sx, sy, z, size, yaw, **kw):
        kw.setdefault("rot", (0, yaw, 0))
        kw.setdefault("chamfer", 0.08)
        kw.setdefault("rim_near", True)
        s.add(Plate(s.place(sx, sy, z), size, **kw))

    # the wall the composition is built against
    stand(215, 130, -2.00, (1.70, 1.45), 21, kind="ivory", thick=0.052,
          shadow=0.45, rim=0.7, shade=0.17)
    stand(70, 130, -1.65, (1.15, 1.3), -38, kind="glass", thick=0.040,
          shadow=0.4, rim=0.7, shade=0.15)

    # glass sheets set into the wall, overlapping each other
    add(30, 55, -1.40, (2.25, 1.32), 44, kind="glass", thick=0.044, shadow=0.6, shade=0.13)
    add(415, 90, -1.20, (2.05, 1.22), -36, kind="glass", thick=0.044, shadow=0.6, shade=0.11)
    add(-25, 205, -0.80, (2.15, 1.28), 60, kind="glass", thick=0.048, shadow=0.7, shade=0.04)
    add(460, 195, -0.65, (2.05, 1.22), -52, kind="glass", thick=0.048, shadow=0.7, shade=0.04)

    # floor planes under the mark, resolving into the page
    add(215, 185, -0.25, (2.60, 2.60), 16, kind="ivory", thick=0.062,
        shadow=0.7, rim=0.45)
    add(120, 345, 0.15, (2.15, 1.22), 38, kind="glass", thick=0.046, shadow=0.65,
        edge_fade=0.42, edge_fade_w=54.0)
    add(330, 360, 0.45, (1.90, 1.10), -14, kind="glass", thick=0.046, shadow=0.6,
        edge_fade=0.42, edge_fade_w=54.0)
    return s.svg("m", None)

"""Cairo billboards placed in 3D: ship, cartoon characters, railing, mast, barrel, lantern, lightning, rain."""
import math
import cairo
import numpy as np
from .config import INK

def outline(ctx, w=6):
    ctx.set_source_rgb(*INK); ctx.set_line_width(w); ctx.stroke()

def ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01)); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()

def grad_fill(ctx, x0, y0, x1, y1, c0, c1, keep=True):
    g = cairo.LinearGradient(x0, y0, x1, y1); g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.set_source(g); ctx.fill_preserve() if keep else ctx.fill()

def shade(c, k): return tuple(min(1, v * k) for v in c)

def draw_ship(ctx, t, x, y, s, rot, lit=1.0, spray=1.0):
    """Ship in local units (waterline y=0, hull length ~710u)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.translate(0, 38)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    sail_w, sail_r = (0.95 * lit, 0.92 * lit, 0.86 * lit), (0.84 * lit, 0.18 * lit, 0.20 * lit)
    # rigging behind
    ctx.set_source_rgba(0.1, 0.08, 0.1, 0.8); ctx.set_line_width(2.2)
    for a, b in (((-90, -540), (-345, -110)), ((-90, -540), (160, -470)), ((160, -470), (470, -150)), ((160, -470), (330, -90)), ((-90, -540), (-250, -100))):
        ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    for mx, top, sw in ((-90, -545, 230), (160, -475, 195)):
        ctx.rectangle(mx - 8, top, 16, -top - 60); grad_fill(ctx, mx - 8, 0, mx + 8, 0, (0.55, 0.34, 0.18), (0.30, 0.17, 0.08)); outline(ctx, 4)
        for j, (sy0, sh) in enumerate(((top + 55, 175), (top + 250, 165))):
            ctx.rectangle(mx - sw / 2 - 8, sy0 - 7, sw + 16, 10); ctx.set_source_rgb(0.35, 0.2, 0.1); ctx.fill()
            bill = 26 + 10 * math.sin(t * 1.8 + j + mx)
            ctx.move_to(mx - sw / 2, sy0); ctx.line_to(mx + sw / 2, sy0)
            ctx.curve_to(mx + sw / 2 + bill, sy0 + sh * 0.45, mx + sw / 2 + bill, sy0 + sh * 0.6, mx + sw / 2 + 8, sy0 + sh)
            ctx.line_to(mx - sw / 2 + 8, sy0 + sh)
            ctx.curve_to(mx - sw / 2 + bill, sy0 + sh * 0.6, mx - sw / 2 + bill, sy0 + sh * 0.4, mx - sw / 2, sy0)
            ctx.close_path(); path = ctx.copy_path()
            ctx.set_source_rgb(*sail_w); ctx.fill()
            ctx.save(); ctx.append_path(path); ctx.clip()
            ctx.set_source_rgb(*sail_r)
            for k in range(-3, 6, 2): ctx.rectangle(mx - sw / 2 + k * sw / 7 + bill * 0.3, sy0 - 10, sw / 7, sh + 30); ctx.fill()
            g = cairo.LinearGradient(mx - sw / 2, 0, mx + sw / 2 + bill, 0)
            g.add_color_stop_rgba(0, 0, 0, 0.1, 0.45); g.add_color_stop_rgba(0.55, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0, 0, 0.1, 0.35)
            ctx.set_source(g); ctx.paint()
            g = cairo.LinearGradient(0, sy0, 0, sy0 + sh)
            g.add_color_stop_rgba(0, 1, 1, 1, 0.12); g.add_color_stop_rgba(1, 0, 0, 0.15, 0.3)
            ctx.set_source(g); ctx.paint(); ctx.restore()
            ctx.append_path(path); outline(ctx, 4)
        fl = 8 * math.sin(t * 6 + mx)
        ctx.move_to(mx, top); ctx.curve_to(mx + 30, top + 6 + fl, mx + 55, top + 4 - fl, mx + 80, top + 14 + fl)
        ctx.line_to(mx + 70, top + 26); ctx.curve_to(mx + 45, top + 22 - fl, mx + 25, top + 30 + fl, mx, top + 32)
        ctx.close_path(); ctx.set_source_rgb(*sail_r); ctx.fill_preserve(); outline(ctx, 3)
    ctx.move_to(330, -80); ctx.line_to(480, -160); ctx.set_source_rgb(0.3, 0.18, 0.08); ctx.set_line_width(11); ctx.stroke()
    # stern castle
    ctx.move_to(-370, -75); ctx.line_to(-370, -150); ctx.line_to(-200, -150); ctx.line_to(-190, -75); ctx.close_path()
    grad_fill(ctx, 0, -150, 0, -75, (0.62, 0.32, 0.16), (0.38, 0.17, 0.08)); outline(ctx, 4)
    for wx in (-345, -300, -255):
        ctx.rectangle(wx, -135, 26, 30); ctx.set_source_rgb(1.0, 0.75, 0.35); ctx.fill_preserve(); outline(ctx, 3)
    ctx.move_to(-372, -150); ctx.line_to(-196, -150); ctx.set_source_rgb(0.85, 0.65, 0.3); ctx.set_line_width(6); ctx.stroke()
    # hull
    ctx.move_to(-372, -78); ctx.line_to(352, -82)
    ctx.curve_to(338, 6, 296, 70, 228, 104); ctx.line_to(-300, 104)
    ctx.curve_to(-340, 60, -362, 10, -372, -78); ctx.close_path(); hull = ctx.copy_path()
    grad_fill(ctx, 0, -82, 0, 104, (0.68, 0.18, 0.17), (0.25, 0.05, 0.06), keep=False)
    ctx.save(); ctx.append_path(hull); ctx.clip()
    ctx.set_source_rgba(0, 0, 0, 0.25); ctx.set_line_width(2)
    for yy in range(-60, 110, 18): ctx.move_to(-400, yy); ctx.line_to(400, yy + 3); ctx.stroke()
    ctx.rectangle(-400, -46, 800, 16); ctx.set_source_rgb(0.92, 0.82, 0.62); ctx.fill()
    ctx.rectangle(-400, -82, 800, 10); ctx.set_source_rgb(0.85, 0.62, 0.28); ctx.fill()
    for px in range(-250, 280, 95):
        ctx.arc(px, 10, 13, 0, 2 * math.pi); ctx.set_source_rgb(0.9, 0.66, 0.28); ctx.fill()
        ctx.arc(px, 10, 8.5, 0, 2 * math.pi); ctx.set_source_rgb(1.0, 0.78, 0.4); ctx.fill()
    g = cairo.LinearGradient(-372, 0, 352, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.85, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 0.7, 0.8, 1, 0.25)
    ctx.set_source(g); ctx.paint(); ctx.restore()
    ctx.append_path(hull); outline(ctx, 6)
    for k in range(14):
        ph = (t * 0.9 + k / 14) % 1; xk = -330 + k * 50 + 10 * math.sin(k * 3.1)
        ellipse(ctx, xk, 40 - 60 * ph * (1 if k % 3 else 1.6), 26 + 30 * ph, 14 + 16 * ph)
        ctx.set_source_rgba(0.88, 0.93, 1, 0.75 * (1 - ph) * spray); ctx.fill()
    ctx.restore()

def draw_char(ctx, x, y, s, kind, expr, t, arms=(0.25, -0.25), lean=0.0, pot=None, rim=(0.6, 0.75, 1.0)):
    """Flat cartoon character, feet at (x,y), s = px per unit (~240 units ≈ 1 m). Returns device pos of pot lip."""
    lip = None
    ctx.save(); ctx.translate(x, y)
    ctx.save(); ctx.scale(s, s)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 120); g.add_color_stop_rgba(0, 0, 0, 0, 0.5); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.save(); ctx.scale(1, 0.22); ctx.arc(0, 0, 120, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
    ctx.restore()
    ctx.rotate(lean); ctx.scale(s, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgb(*INK); ctx.set_line_width(8)
    for sx in (-1, 1): ctx.move_to(sx * 20, -80); ctx.line_to(sx * 26, -2); ctx.line_to(sx * 42, -2); ctx.stroke()
    body = {"captain": (0.16, 0.27, 0.72), "chef": (0.97, 0.97, 0.95), "sailor": (0.94, 0.58, 0.18)}[kind]
    ellipse(ctx, 0, -150, 58, 88)
    grad_fill(ctx, -50, -230, 60, -70, shade(body, 1.12), shade(body, 0.62)); outline(ctx, 7)
    ctx.save(); ellipse(ctx, 0, -150, 58, 88); ctx.clip()
    if kind == "captain":
        ctx.rectangle(-60, -230, 18, 170); ctx.rectangle(42, -230, 18, 170)
        ctx.set_source_rgb(0.12, 0.2, 0.55); ctx.fill()
        ctx.set_source_rgb(0.98, 0.8, 0.25)
        for by in (-190, -158, -126):
            for bx in (-15, 15): ctx.arc(bx, by, 6, 0, 2 * math.pi); ctx.fill()
        ctx.rectangle(-60, -102, 120, 14); ctx.set_source_rgb(0.85, 0.15, 0.18); ctx.fill()
        ctx.set_source_rgb(0.98, 0.8, 0.25); ctx.set_line_width(3)
        for sx in (-1, 1):
            for k in range(5): ctx.move_to(sx * (24 + k * 6), -232); ctx.line_to(sx * (26 + k * 6), -212); ctx.stroke()
    elif kind == "chef":
        ctx.rectangle(-38, -200, 76, 140); grad_fill(ctx, 0, -200, 0, -60, (1, 1, 1), (0.82, 0.84, 0.9))
        ctx.set_source_rgb(*INK); ctx.set_line_width(4); ctx.stroke()
        ctx.rectangle(-16, -140, 32, 26); ctx.stroke()
        ctx.move_to(-38, -200); ctx.line_to(-50, -232); ctx.move_to(38, -200); ctx.line_to(50, -232); ctx.stroke()
        ctx.move_to(-12, -236); ctx.line_to(0, -222); ctx.line_to(12, -236); ctx.set_source_rgb(0.85, 0.2, 0.3); ctx.fill()
    ctx.set_source_rgba(*rim, 0.55); ctx.set_line_width(10); ellipse(ctx, 6, -152, 58, 88); ctx.stroke()
    ctx.restore(); ellipse(ctx, 0, -150, 58, 88); outline(ctx, 7)
    hands = []
    for sx, a in ((-1, arms[0]), (1, arms[1])):
        sx0, sy0 = sx * 44, -200
        hx_, hy_ = sx0 + 95 * math.sin(a), sy0 + 95 * math.cos(a)
        ctx.move_to(sx0, sy0); ctx.line_to(hx_, hy_); ctx.set_source_rgb(*INK); ctx.set_line_width(8); ctx.stroke()
        ctx.arc(hx_, hy_, 9, 0, 2 * math.pi); ctx.fill(); hands.append((hx_, hy_))
    if pot is not None:
        ctx.save(); ctx.translate(*hands[1]); ctx.rotate(pot)
        ctx.move_to(-5, -20); ctx.line_to(22, -20); ctx.set_source_rgb(*INK); ctx.set_line_width(11); ctx.stroke()
        ctx.rectangle(18, -62, 118, 102); grad_fill(ctx, 18, 0, 136, 0, (0.98, 0.58, 0.25), (0.62, 0.26, 0.08)); outline(ctx, 6)
        ctx.rectangle(18, -50, 118, 9); ctx.set_source_rgb(0.98, 0.82, 0.35); ctx.fill()
        ellipse(ctx, 77, -62, 59, 14); grad_fill(ctx, 20, -62, 136, -62, (0.85, 0.9, 0.35), (0.6, 0.7, 0.15)); outline(ctx, 5)
        ellipse(ctx, 60, -64, 18, 4); ctx.set_source_rgba(1, 1, 0.85, 0.8); ctx.fill()
        lip = ctx.user_to_device(136, -62)
        ctx.restore()
    hy = -300
    ctx.arc(0, hy, 76, 0, 2 * math.pi)
    g = cairo.RadialGradient(-25, hy - 30, 10, 0, hy, 85); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.76, 0.79, 0.9)
    ctx.set_source(g); ctx.fill_preserve(); outline(ctx, 7)
    ctx.arc(0, hy, 76, -0.9, 0.9); ctx.set_source_rgba(*rim, 0.6); ctx.set_line_width(5); ctx.stroke()
    ctx.set_source_rgb(*INK); ctx.set_line_width(6)
    if expr == "panic":
        for ex in (-27, 27):
            ctx.arc(ex, hy - 8, 20, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); outline(ctx, 5)
            ctx.arc(ex + 3 * math.sin(t * 31), hy - 6, 7, 0, 2 * math.pi); ctx.set_source_rgb(*INK); ctx.fill()
            ctx.move_to(ex - 20, hy - 44 + (8 if ex < 0 else -8)); ctx.line_to(ex + 18, hy - 44 - (8 if ex < 0 else -8)); ctx.set_line_width(7); ctx.stroke()
        ellipse(ctx, 0, hy + 42, 28, 22 + 5 * math.sin(t * 24)); ctx.set_source_rgb(0.25, 0.05, 0.1); ctx.fill_preserve(); outline(ctx, 5)
        ellipse(ctx, 0, hy + 55, 15, 7); ctx.set_source_rgb(0.95, 0.5, 0.6); ctx.fill()
        for k in range(3):
            dd = (t * 1.7 + k * 0.33) % 1
            ellipse(ctx, 72 + 30 * dd * (1 if k % 2 else -2.2), hy - 50 + 80 * dd, 9, 14)
            ctx.set_source_rgba(0.6, 0.85, 1, 1 - dd); ctx.fill()
    elif expr == "calm":
        blink = 0.15 if (t % 3.1) < 0.12 else 1
        for ex in (-27, 27):
            ctx.move_to(ex - 19, hy - 12); ctx.line_to(ex + 19, hy - 12); ctx.stroke()
            ellipse(ctx, ex + 4, hy - 2, 7.5, 7.5 * blink); ctx.fill()
        ctx.move_to(-48, hy - 33); ctx.line_to(-10, hy - 31); ctx.stroke()
        ctx.move_to(10, hy - 40); ctx.line_to(46, hy - 48); ctx.stroke()
        ctx.move_to(-8, hy + 36); ctx.line_to(12, hy + 34); ctx.stroke()
    else:
        for ex in (-27, 27): ctx.arc(ex, hy - 4, 14, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
        ctx.arc(0, hy + 24, 26, 0, math.pi); ctx.close_path(); ctx.set_source_rgb(0.25, 0.05, 0.1); ctx.fill_preserve(); outline(ctx, 5)
    if kind == "captain":
        ctx.set_source_rgb(0.45, 0.26, 0.12)
        for sx in (-1, 1):
            ctx.move_to(0, hy + 12); ctx.curve_to(sx * 20, hy + 2, sx * 44, hy + 10, sx * 50, hy + 26)
            ctx.curve_to(sx * 38, hy + 22, sx * 20, hy + 28, 0, hy + 22); ctx.close_path(); ctx.fill_preserve(); outline(ctx, 3)
        ctx.move_to(-118, hy - 52); ctx.curve_to(-60, hy - 150, 60, hy - 150, 118, hy - 52)
        ctx.curve_to(40, hy - 84, -40, hy - 84, -118, hy - 52); ctx.close_path()
        grad_fill(ctx, 0, hy - 140, 0, hy - 60, (0.22, 0.3, 0.75), (0.08, 0.12, 0.4)); outline(ctx, 6)
        ctx.move_to(-110, hy - 56); ctx.curve_to(-40, hy - 86, 40, hy - 86, 110, hy - 56); ctx.set_source_rgb(0.98, 0.8, 0.25); ctx.set_line_width(6); ctx.stroke()
        ctx.arc(0, hy - 96, 16, 0, 2 * math.pi); ctx.set_source_rgb(0.85, 0.15, 0.18); ctx.fill_preserve(); outline(ctx, 3)
        ctx.arc(0, hy - 96, 7, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    elif kind == "chef":
        ctx.rectangle(-54, hy - 158, 108, 92); grad_fill(ctx, -54, 0, 54, 0, (1, 1, 1), (0.8, 0.82, 0.9)); outline(ctx, 6)
        for bx in (-38, 0, 38):
            ctx.arc(bx, hy - 162, 38, 0, 2 * math.pi); grad_fill(ctx, bx - 30, hy - 190, bx + 30, hy - 130, (1, 1, 1), (0.8, 0.82, 0.9)); outline(ctx, 6)
        ctx.rectangle(-50, hy - 168, 100, 44); ctx.set_source_rgb(0.96, 0.96, 0.98); ctx.fill()
        ctx.set_source_rgba(0.6, 0.62, 0.72, 0.8); ctx.set_line_width(3)
        for px in (-30, -10, 10, 30): ctx.move_to(px, hy - 124); ctx.line_to(px, hy - 72); ctx.stroke()
    ctx.restore()
    return lip

def proj_poly(ctx, cam, pts):
    pp = [cam.project(p) for p in pts]
    if any(p is None for p in pp): return False
    ctx.move_to(pp[0][0], pp[0][1])
    for p in pp[1:]: ctx.line_to(p[0], p[1])
    ctx.close_path(); return True

def railing(ctx, cam, z, y0, x0=-10, x1=10, lit=1.0, h=1.15):
    if proj_poly(ctx, cam, [(x0, y0, z), (x1, y0, z), (x1, y0 + 0.7 * h, z), (x0, y0 + 0.7 * h, z)]):
        a = cam.project((0, y0 + 0.7 * h, z)); b = cam.project((0, y0, z))
        grad_fill(ctx, 0, a[1], 0, b[1], shade((0.20, 0.55, 0.52), lit), shade((0.09, 0.28, 0.28), lit), keep=False)
    x = x0
    while x <= x1:
        if proj_poly(ctx, cam, [(x - 0.07, y0, z - 0.01), (x + 0.07, y0, z - 0.01), (x + 0.07, y0 + h, z - 0.01), (x - 0.07, y0 + h, z - 0.01)]):
            p = cam.project((x, y0, z)); grad_fill(ctx, p[0] - 0.07 * p[2], 0, p[0] + 0.07 * p[2], 0, shade((0.62, 0.38, 0.18), lit), shade((0.3, 0.16, 0.07), lit))
            outline(ctx, max(1.5, p[2] * 0.012))
        x += 0.85
    if proj_poly(ctx, cam, [(x0, y0 + h - 0.06, z - 0.02), (x1, y0 + h - 0.06, z - 0.02), (x1, y0 + h + 0.08, z - 0.02), (x0, y0 + h + 0.08, z - 0.02)]):
        a = cam.project((0, y0 + h + 0.08, z)); b = cam.project((0, y0 + h - 0.06, z))
        grad_fill(ctx, 0, a[1], 0, b[1], shade((0.92, 0.66, 0.34), lit), shade((0.5, 0.3, 0.12), lit)); outline(ctx, max(2, a[2] * 0.015))

def mast(ctx, cam, x, z, r=0.22, lit=1.0):
    a = cam.project((x, -1, z)); b = cam.project((x, 14, z))
    if not a or not b: return
    w = r * a[2]
    ctx.move_to(a[0] - w, a[1]); ctx.line_to(b[0] - w, b[1]); ctx.line_to(b[0] + w, b[1]); ctx.line_to(a[0] + w, a[1]); ctx.close_path()
    g = cairo.LinearGradient(a[0] - w, 0, a[0] + w, 0)
    for k, c in ((0, (0.35, 0.2, 0.09)), (0.35, (0.85, 0.6, 0.32)), (1, (0.25, 0.13, 0.05))): g.add_color_stop_rgb(k, *shade(c, lit))
    ctx.set_source(g); ctx.fill_preserve(); outline(ctx, max(2, w * 0.06))
    for yy in (1.6, 1.75, 2.9):
        p = cam.project((x, yy, z))
        if p: ctx.rectangle(p[0] - w * 1.04, p[1], w * 2.08, 0.07 * p[2]); ctx.set_source_rgb(0.12, 0.08, 0.06); ctx.fill()

def barrel(ctx, cam, x, z, lit=1.0):
    a = cam.project((x, 0, z)); b = cam.project((x, 0.95, z))
    if not a: return
    w = 0.36 * a[2]; hgt = a[1] - b[1]
    ctx.save(); ctx.translate(a[0], a[1])
    ctx.move_to(-w, 0); ctx.curve_to(-w * 1.2, -hgt * 0.35, -w * 1.2, -hgt * 0.65, -w, -hgt)
    ctx.line_to(w, -hgt); ctx.curve_to(w * 1.2, -hgt * 0.65, w * 1.2, -hgt * 0.35, w, 0); ctx.close_path()
    g = cairo.LinearGradient(-w, 0, w, 0)
    for k, c in ((0, (0.3, 0.16, 0.07)), (0.35, (0.82, 0.55, 0.28)), (1, (0.22, 0.1, 0.04))): g.add_color_stop_rgb(k, *shade(c, lit))
    ctx.set_source(g); ctx.fill_preserve(); outline(ctx, max(2, w * 0.05))
    for k in (0.15, 0.85):
        ctx.move_to(-w * 1.15, -hgt * k); ctx.curve_to(-w * 0.4, -hgt * k + w * 0.12, w * 0.4, -hgt * k + w * 0.12, w * 1.15, -hgt * k)
        ctx.set_source_rgb(0.18, 0.18, 0.22); ctx.set_line_width(w * 0.12); ctx.stroke()
    ellipse(ctx, 0, -hgt, w, w * 0.25); ctx.set_source_rgb(*shade((0.55, 0.35, 0.18), lit)); ctx.fill_preserve(); outline(ctx, max(2, w * 0.05))
    ctx.restore()

def lantern(ctx, cam, P, t):
    p = cam.project(P)
    if not p: return
    s = p[2]; fl = 1 + 0.06 * math.sin(t * 17) + 0.04 * math.sin(t * 29)
    g = cairo.RadialGradient(p[0], p[1], 0, p[0], p[1], 1.6 * s * fl)
    g.add_color_stop_rgba(0, 1, 0.8, 0.45, 0.55); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
    ctx.set_source(g); ctx.arc(p[0], p[1], 1.6 * s * fl, 0, 2 * math.pi); ctx.fill()
    ctx.rectangle(p[0] - 0.1 * s, p[1] - 0.16 * s, 0.2 * s, 0.3 * s); ctx.set_source_rgb(1, 0.9, 0.6); ctx.fill_preserve(); outline(ctx, max(2, s * 0.02))
    ctx.move_to(p[0] - 0.14 * s, p[1] - 0.16 * s); ctx.line_to(p[0], p[1] - 0.3 * s); ctx.line_to(p[0] + 0.14 * s, p[1] - 0.16 * s); ctx.close_path()
    ctx.set_source_rgb(0.15, 0.12, 0.1); ctx.fill()

def bolt(ctx, x, y, seed, scale=1.0):
    rng = np.random.default_rng(seed)
    pts = [(x, y)]
    for i in range(9): pts.append((pts[-1][0] + rng.uniform(-50, 50) * scale, pts[-1][1] + rng.uniform(45, 80) * scale))
    for wdt, a in ((26, 0.15), (12, 0.4), (4, 1.0)):
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.set_source_rgba(0.85, 0.9, 1, a); ctx.set_line_width(wdt * scale); ctx.stroke()

def rain(ctx, t, n, alpha, wind=0.22):
    if alpha <= 0.01: return
    for layer, (spd, ln, wd, al) in enumerate(((1700, 40, 1.6, 0.35), (2600, 75, 2.6, 0.5))):
        ctx.set_source_rgba(0.78, 0.86, 1, alpha * al); ctx.set_line_width(wd)
        for i in range(n):
            r1 = (math.sin(i * 12.9898 + layer * 7) * 43758.5453) % 1; r2 = (math.sin(i * 78.233 + layer) * 12543.12) % 1
            y = (r2 * 2400 + t * spd) % 2400 - 250; x = r1 * 1600 - 150 - y * wind
            ctx.move_to(x, y); ctx.line_to(x - ln * wind, y + ln)
        ctx.stroke()

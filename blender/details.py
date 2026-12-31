"""v2 furnishings and fixtures built from soft, rounded shapes (plan feet). Placeholders, not plan items."""
import math, random
from lib import prism, box, pcyl, rbox, loft, ring, lathe, curtain, picture, rug, Y, face


def pillow(mat, x0, x1, f0, f1, z0, z1, seed=0, tilt=None, puff=0.13):
    rbox(mat, x0, x1, f0, f1, z0, z1, 0.1, puff, 7, 2, seed, tilt=tilt)


def bed(x0, x1, fy0, fy1, head_side):
    """Upholstered bed: plinth, mattress, duvet with a folded sheet, four pillows and a throw."""
    box("colonly", x0, x1, fy0, fy1, 0, 2.2)
    w = head_side == "w"
    L0, L1, S0, S1 = (x0, x1, fy0, fy1) if w else (fy0, fy1, x0, x1)
    def R(m, l0, l1, s0, s1, z0, z1, r=.08, puff=0, mid=1, seed=0, tilt=None):
        a = (l0, l1, s0, s1) if w else (s0, s1, l0, l1)
        rbox(m, *a, z0, z1, r, puff, mid, 3, seed, tilt=tilt)
    R("walnut", L0, L1, S0, S1, 0.3, 0.95, .05)
    for l in (L0 + .3, L1 - .5):
        for s in (S0 + .3, S1 - .5):
            R("black", l, l + .2, s, s + .2, 0, .32, .02)
    R("linen", L0 + .08, L1 - .1, S0 + .08, S1 - .08, .95, 1.85, .22)
    R("duvet", L0 + 2.35, L1 + .06, S0 - .1, S1 + .1, 1.0, 2.08, .2, .05, 12, 3)
    R("linen", L0 + 1.95, L0 + 2.75, S0 - .12, S1 + .12, 1.12, 2.2, .16, .03, 8, 5)
    R("rust", L1 - 1.9, L1 - .7, S0 - .2, S1 + .2, 1.02, 2.26, .14, .03, 8, 7)
    n = 5
    for i in range(n):
        q = (S1 - S0 + .5) / n
        R("sofa", L0 - .28, L0 + .02, S0 - .25 + i * q + .01, S0 - .25 + (i + 1) * q - .01, .3, 4.3, .1, .05, 5, i)
    m = (S0 + S1) / 2
    for k, (a, b) in enumerate(((S0 + .35, m - .12), (m + .12, S1 - .35))):
        ax = ("x" if w else "y")
        for j, (mt, off, h) in enumerate((("linen", .12, 1.55), ("boucle", .55, 1.4))):
            tl = (ax, -24 if w else 24)
            R(mt, L0 + off, L0 + off + .42, a + j * .15, b - j * .15, 1.88, 1.88 + h, .16, .12, 7, k * 3 + j, tl)
    R("rust", L0 + 1.02, L0 + 1.36, m - .75, m + .75, 1.92, 2.85, .13, .1, 7, 4, (ax, -28 if w else 28))


def table_lamp(x, fy, z, h=1.9):
    lathe("clay" if int(x * 7) % 2 else "porcelain", x, fy, [(.2, z), (.3, z + .15), (.34, z + .4), (.26, z + .7), (.09, z + .9), (.07, z + 1.0)], 20)
    lathe("brass", x, fy, [(.03, z + 1.0), (.03, z + 1.3)], 8)
    zz = z + h - .85
    loft("shade", [ring(x, fy, r, r, q, 28) for (r, q) in ((.5, zz), (.4, zz + .8), (.385, zz + .8), (.485, zz))], False, False)


def nightstand(x0, x1, fy0, fy1, face_dir="e"):
    box("colonly", x0, x1, fy0, fy1, 0, 2.0)
    rbox("walnut", x0, x1, fy0, fy1, .45, 1.95, .03)
    for x in (x0 + .1, x1 - .22):
        for f in (fy0 + .1, fy1 - .22):
            box("black", x, x + .12, f, f + .12, 0, .46, False)
    if face_dir == "e":
        for z in (.55, 1.25):
            rbox("walnut", x1, x1 + .05, fy0 + .06, fy1 - .06, z, z + .62, .02)
            rbox("brass", x1 + .05, x1 + .1, (fy0 + fy1) / 2 - .2, (fy0 + fy1) / 2 + .2, z + .46, z + .5, .015)
    else:
        for z in (.55, 1.25):
            rbox("walnut", x0 + .06, x1 - .06, fy1, fy1 + .05, z, z + .62, .02)
            rbox("brass", (x0 + x1) / 2 - .2, (x0 + x1) / 2 + .2, fy1 + .05, fy1 + .1, z + .46, z + .5, .015)
    table_lamp((x0 + x1) / 2, (fy0 + fy1) / 2, 1.95)


def dresser(x0, x1, fy0, fy1):
    """Six-drawer dresser with fronts facing west."""
    box("colonly", x0, x1, fy0, fy1, 0, 3.0)
    rbox("walnut", x0, x1, fy0, fy1, .4, 3.0, .03)
    m = (fy0 + fy1) / 2
    for (a, b) in ((fy0 + .06, m - .03), (m + .03, fy1 - .06)):
        for i in range(3):
            z = .5 + i * .82
            rbox("walnut", x0 - .05, x0, a, b, z, z + .76, .02)
            rbox("brass", x0 - .1, x0 - .05, (a + b) / 2 - .28, (a + b) / 2 + .28, z + .56, z + .6, .015)
    for f in (fy0 + .1, fy1 - .25):
        for x in (x0 + .1, x1 - .25):
            box("black", x, x + .14, f, f + .14, 0, .42, False)


def sofa(x0, x1, fy0, fy1):
    """Three-seat linen sofa facing east."""
    box("colonly", x0, x1, fy0, fy1, 0, 2.4)
    rbox("sofa", x0, x1 - .1, fy0, fy1, .35, 1.0, .08)
    for f in (fy0 + .3, fy1 - .5):
        for x in (x0 + .3, x1 - .5):
            rbox("walnut", x, x + .2, f, f + .2, 0, .4, .03)
    aw = .62
    rbox("sofa", x0, x1 - .05, fy0, fy0 + aw, .4, 2.05, .16, .04, 6, seed=1)
    rbox("sofa", x0, x1 - .05, fy1 - aw, fy1, .4, 2.05, .16, .04, 6, seed=2)
    rbox("sofa", x0, x0 + .7, fy0 + .1, fy1 - .1, .4, 2.55, .16, .03, 8, seed=3)
    q = (fy1 - fy0 - 2 * aw) / 3
    for i in range(3):
        a = fy0 + aw + i * q
        rbox("sofa", x0 + .55, x1, a + .015, a + q - .015, 1.0, 1.58, .13, .07, 7, 3, i)
        rbox("sofa", x0 + .6, x0 + 1.15, a + .02, a + q - .02, 1.5, 2.95, .2, .12, 7, 3, i + 4, tilt=("x", -10))
    pillow("rust", x0 + 1.15, x0 + 1.5, fy0 + aw + .1, fy0 + aw + 1.6, 1.62, 3.0, 2, ("x", -20))
    pillow("boucle", x0 + 1.3, x0 + 1.65, fy0 + aw + 1.05, fy0 + aw + 2.3, 1.62, 2.8, 5, ("x", -24))
    pillow("duvet", x0 + 1.15, x0 + 1.5, fy1 - aw - 1.6, fy1 - aw - .1, 1.62, 3.0, 8, ("x", -20))


def toilet(x, fy, facing):
    """Skirted two-piece toilet. x, fy is the bowl centre."""
    dx, df = {"s": (0, 1), "n": (0, -1), "w": (-1, 0), "e": (1, 0)}[facing]
    box("colonly", x - .8, x + .8, fy - .9, fy + .9, 0, 2.4)
    def E(shift, a, b, z, p=2.3):          # a along facing, b across
        return ring(x + dx * shift, fy + df * shift, a if dx else b, b if dx else a, z, 32, p)
    loft("porcelain", [E(-.1, .72, .4, 0), E(-.1, .7, .38, .1), E(-.06, .72, .42, .5), E(0, .86, .56, 1.0), E(.03, .93, .62, 1.28), E(.03, .93, .62, 1.36)])
    loft("porcelain", [E(.04, .92, .62, 1.375), E(.04, .95, .64, 1.40), E(.04, .95, .64, 1.46), E(.04, .88, .57, 1.50)])
    tx, tf = x - dx * 1.0, fy - df * 1.0
    a, b = (.36, .78) if dx else (.78, .36)
    rbox("porcelain", tx - a, tx + a, tf - b, tf + b, 1.25, 2.55, .1)
    rbox("porcelain", tx - a - .04, tx + a + .04, tf - b - .04, tf + b + .04, 2.55, 2.68, .05)
    lathe("steel", tx, tf, [(.1, 2.68), (.1, 2.7)], 14)


def tub(x0, x1, fy0, fy1):
    """Freestanding soaking tub."""
    box("colonly", x0, x1, fy0, fy1, 0, 2.0)
    cx, cf, hx, hf = (x0 + x1) / 2, (fy0 + fy1) / 2, (x1 - x0) / 2, (fy1 - fy0) / 2
    P = [(.82, 0), (.86, .06), (.9, .8), (.97, 1.7), (1, 1.88), (1, 1.95), (.985, 1.98), (.95, 1.98), (.93, 1.94), (.88, 1.5), (.8, .7), (.7, .42), (.3, .36)]
    loft("porcelain", [ring(cx, cf, hx * (1 - (1 - s) * 1.6), hf * s, z, 48, 2.6) for (s, z) in P])


def wall_filler(x, fy, z, reach=.8):
    """Wall-mounted tub spout with two handles, on a wall whose face is at x; the room is on the -x side."""
    def rod(pts, f, n=16):   # (distance out from the wall, radius)
        loft("black", [[(x - d, Y(f) + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)] for (d, r) in pts])
    rod([(-.01, .15), (.04, .15), (.05, .05), (reach, .05)], fy)
    lathe("black", x - reach + .05, fy, [(.05, z - .2), (.05, z + .049)], 16)
    for f in (fy - .55, fy + .55):
        rod([(-.01, .12), (.04, .12), (.05, .045), (.2, .045), (.2, .07), (.27, .07)], f)
        rbox("black", x - .26, x - .21, f - .17, f + .17, z - .025, z + .025, .02)


def vessel_sink(x, fy, z):
    loft("porcelain", [ring(x, fy, .62 * s, .5 * s, z + h, 32, 2.4) for (s, h) in ((.6, 0), (.8, .1), (.96, .3), (1, .4), (.97, .42), (.92, .4), (.8, .16), (.4, .07))])


def tap(x, fy, z, dx, df):
    lathe("black", x, fy, [(.09, z), (.09, z + .03), (.04, z + .05), (.04, z + .95)], 12)
    a, b = x + dx * .5, fy + df * .5
    rbox("black", min(x, a) - .035, max(x, a) + .035, min(fy, b) - .035, max(fy, b) + .035, z + .88, z + .95, .03)


def towel_bar(x0, x1, fy, z, side=1, mat="boucle"):
    """Bar along x on a wall at fy; side=1 means the room is on the +fy side."""
    f = fy + side * .22
    rbox("black", x0, x1, f - .025, f + .025, z, z + .05, .02)
    for x in (x0 + .05, x1 - .1):
        box("black", x, x + .05, min(fy, f), max(fy, f), z, z + .05, False)
    m = (x0 + x1) / 2
    rbox(mat, m - .62, m + .62, f - .06, f + .06, z - 1.9, z + .08, .055, .02, 5)


def vanity_light(axis, a0, a1, c, z, d):
    """Black bar with frosted globes. axis x or fy; d = +1/-1 out from the wall in plan units."""
    n = max(2, round((a1 - a0) / 1.1))
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n
        x, fy = (a, c + d * .28) if axis == "x" else (c + d * .28, a)
        lathe("light", x, fy, [(.02, z - .3), (.12, z - .28), (.17, z - .16), (.17, z - .06), (.1, z + .04), (.03, z + .05)], 16)
    if axis == "x":
        box("black", a0, a1, *sorted((c, c + d * .08)), z, z + .16, False)
        box("black", a0, a1, *sorted((c + d * .2, c + d * .34)), z + .05, z + .1, False)
    else:
        box("black", *sorted((c, c + d * .08)), a0, a1, z, z + .16, False)
        box("black", *sorted((c + d * .2, c + d * .34)), a0, a1, z + .05, z + .1, False)


def drapes(axis, s, e, sill, head, c_in, d, drop=.12, mat="linen", z=0.0):
    """Rod and two stacked panels beside an opening. world coords; d=+1/-1 into the room."""
    c = c_in + d * .3
    zt = head + .75
    if axis == "x":
        prism("black", s - 1.0, e + 1.0, c - .025, c + .025, zt, zt + .05, False)
    else:
        prism("black", c - .025, c + .025, s - 1.0, e + 1.0, zt, zt + .05, False)
    curtain(axis, s - .95, s + .25, c, z + drop, zt + .03, mat)
    curtain(axis, e - .25, e + .95, c, z + drop, zt + .03, mat)


def bookshelf(x0, x1, fy0, fy1, z0, h):
    """Open shelving on the west wall filled with books, facing east."""
    rnd = random.Random(4)
    box("colonly", x0, x1, fy0, fy1, z0, z0 + h)
    box("walnut", x0, x0 + .05, fy0, fy1, z0, z0 + h, False)
    n = 3
    bay = (fy1 - fy0) / n
    for i in range(n + 1):
        f = fy0 + i * bay
        box("walnut", x0, x1, f - .05, f + .05, z0, z0 + h, False)
    rows = 5
    for r in range(rows + 1):
        z = z0 + r * (h - .1) / rows
        box("walnut", x0, x1, fy0, fy1, z, z + .1, False)
    for i in range(n):
        for r in range(rows):
            z = z0 + r * (h - .1) / rows + .1
            f = fy0 + i * bay + .1
            end = fy0 + (i + 1) * bay - .1
            if rnd.random() < .22:
                lathe(rnd.choice(("clay", "porcelain")), x0 + .65, (f + end) / 2, [(.2, z), (.3, z + .25), (.22, z + .55), (.1, z + .7), (.12, z + .76)], 18)
                continue
            stop = end - rnd.uniform(.1, 1.0)
            while f < stop:
                w = rnd.uniform(.07, .17)
                box(rnd.choice(("book_a", "book_b", "book_c", "book_c", "book_d", "book_e")), x0 + .3, x0 + .3 + rnd.uniform(.55, .75), f, f + w - .008, z, z + rnd.uniform(.62, .92), False)
                f += w


def fruit_and_board():
    pass


def bed_plants(x0, x1, y0, y1):
    """Mulch bed with a steel edge, in world y."""
    prism("mulch", x0, x1, y0, y1, -.5, -.4, False, skip="b")
    for (a, b, c, d) in ((x0, x1, y0 - .05, y0), (x0 - .05, x0, y0, y1), (x1, x1 + .05, y0, y1)):
        prism("black", a, b, c, d, -.5, -.34, False)


def boxwood(x, fy, r, seed=0, n=520):
    """Clipped shrub: dark core with a shell of small leaves."""
    rnd = random.Random(seed)
    cy, z0 = Y(fy), -.42
    loft("leaf_dark", [ring(x, fy, r * .86 * s, r * .86 * s, z0 + h * r, 14) for (s, h) in ((.55, 0), (.9, .35), (1, .8), (.85, 1.3), (.45, 1.62))])
    for i in range(n):
        u, a = rnd.uniform(-.55, 1), rnd.uniform(0, 2 * math.pi)
        q = math.sqrt(1 - u * u)
        d = (q * math.cos(a), q * math.sin(a), u)
        rr = r * rnd.uniform(.88, 1.06) * (1 + .06 * math.sin(3 * a + seed) * q)
        p = (x + d[0] * rr, cy + d[1] * rr, z0 + r * .8 + d[2] * rr * .92)
        if p[2] < z0: continue
        t = [rnd.gauss(0, 1) for _ in range(3)]
        dt = sum(t[k] * d[k] for k in range(3)); t = [t[k] - dt * d[k] * .75 for k in range(3)]
        ln = math.sqrt(sum(k * k for k in t)); t = [k / ln for k in t]
        b = (d[1] * t[2] - d[2] * t[1], d[2] * t[0] - d[0] * t[2], d[0] * t[1] - d[1] * t[0])
        L, W = rnd.uniform(.12, .2), rnd.uniform(.06, .1)
        v = [tuple(p[k] + t[k] * L * e + b[k] * W * f for k in range(3)) for (e, f) in ((-.5, 0), (0, -.6), (.6, 0), (0, .6))]
        e1 = [v[1][k] - v[0][k] for k in range(3)]; e2 = [v[2][k] - v[0][k] for k in range(3)]
        nn = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        if sum(nn[k] * d[k] for k in range(3)) < 0: v.reverse()          # baked side faces out
        face(rnd.choice(("leaf_a", "leaf_a", "leaf_b", "leaf_c")), v, False)


def tuft(x, fy, h, seed=0, n=46, mat="leaf_grass"):
    """Ornamental grass clump of arching blades."""
    rnd = random.Random(seed)
    cy, z0 = Y(fy), -.42
    for i in range(n):
        a, out, hh = rnd.uniform(0, 6.283), rnd.uniform(.25, .85) * h * .7, h * rnd.uniform(.65, 1.05)
        c, s = math.cos(a), math.sin(a); w = .03
        P = [(0, 0), (.25, .6), (.65, .95), (1, .92)]
        q = [((x + c * out * u - s * w * k, cy + s * out * u + c * w * k, z0 + hh * v), (x + c * out * u + s * w * k, cy + s * out * u - c * w * k, z0 + hh * v)) for (u, v), k in zip(P, (1, 1, .7, .1))]
        for (l0, r0), (l1, r1) in zip(q, q[1:]): face(mat, [r0, l0, l1, r1], False)


def landscaping():
    k = 0
    for x in (54, 57.4, 66.2, 75.1, 84.2, 87.2): k += 1; boxwood(x, 36.6, 1.15 if k % 2 else .95, k)
    for x in (60.4, 62.6, 69.6, 71.8, 78.4, 80.8): k += 1; tuft(x, 36.7, 2.3, k)
    for f in (3.5, 13.0, 16.5, 20, 31): k += 1; boxwood(-1.7, f, 1.05, k)
    for f in (24, 27.5): k += 1; tuft(-1.7, f, 2.4, k)
    for x in (1.6, 8.6, 15.6, 22.6, 33.0, 38.4): k += 1; boxwood(x, 44.4, .78, k, 380)
    for x in (4.2, 6.4, 11, 13.2, 18, 20.2, 25, 34.9, 36.6): k += 1; tuft(x, 44.4, 1.7, k, 38)


def globe_pendant(x, fy, z, ceiling, r=.46):
    """Opal glass globe on a slim brass rod."""
    n = 16
    lathe("opal", x, fy, [(max(.02, r * math.sin(math.pi * i / n)), z - r * math.cos(math.pi * i / n)) for i in range(n + 1)], 32)
    lathe("brass", x, fy, [(.2, z + r * .9), (.2, z + r * .98), (.13, z + r * 1.12), (.05, z + r * 1.2), (.05, z + r * 1.5)], 20)
    lathe("brass", x, fy, [(.022, z + r * 1.5), (.022, ceiling)], 8)
    lathe("brass", x, fy, [(.24, ceiling - .07), (.24, ceiling + .05)], 20)

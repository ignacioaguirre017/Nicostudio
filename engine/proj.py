"""A tiny 3D helper for sets that need several consistent camera angles of the same room.

World units are metres: X to the right, Y up, Z away from the room's front wall.
A Proj is a pinhole camera; every quad / line / box goes through it, so the same room drawn from two
cameras always has the same layout, scale and perspective. Characters are 2D sprites placed with
Proj.place(): it returns the screen point of their floor position and the sprite scale (person() at s=1
is about 1.7 m tall, i.e. 200 px per metre).
"""
import math
from .draw import OUT, poly, line

NEAR = 0.06


class Proj:
    def __init__(self, pos, pitch=0.0, yaw=0.0, F=520.0, cx=360.0, cy=640.0):
        self.pos = pos
        th, ya = math.radians(pitch), math.radians(yaw)
        self.f = (math.sin(ya) * math.cos(th), -math.sin(th), math.cos(ya) * math.cos(th))
        self.u = (math.sin(ya) * math.sin(th), math.cos(th), math.cos(ya) * math.sin(th))
        self.r = (math.cos(ya), 0.0, -math.sin(ya))
        self.F, self.cx, self.cy = F, cx, cy

    def to_cam(self, X, Y, Z):
        v = (X - self.pos[0], Y - self.pos[1], Z - self.pos[2])
        return (sum(a * b for a, b in zip(v, self.r)), sum(a * b for a, b in zip(v, self.u)),
                sum(a * b for a, b in zip(v, self.f)))

    def scr(self, xc, yc, zc):
        zc = max(zc, 1e-4)
        return (self.cx + self.F * xc / zc, self.cy - self.F * yc / zc)

    def p(self, X, Y, Z):
        return self.scr(*self.to_cam(X, Y, Z))

    def depth(self, X, Y, Z):
        return self.to_cam(X, Y, Z)[2]

    def place(self, X, Z, Y=0.0, k=1.0):
        """Screen point of a floor position and the sprite scale there."""
        xc, yc, zc = self.to_cam(X, Y, Z)
        return self.scr(xc, yc, zc), self.F / (max(zc, NEAR) * 200.0) * k

    def _clip(self, pts):
        cam = [self.to_cam(*q) for q in pts]
        out = []
        n = len(cam)
        for i in range(n):
            a, b = cam[i], cam[(i + 1) % n]
            ina, inb = a[2] >= NEAR, b[2] >= NEAR
            if ina:
                out.append(a)
            if ina != inb:
                k = (NEAR - a[2]) / (b[2] - a[2])
                out.append(tuple(a[j] + (b[j] - a[j]) * k for j in range(3)))
        return [self.scr(*q) for q in out]

    def quad(self, d, c, pts, fill, w=3, outline=OUT):
        sp = self._clip(pts)
        if len(sp) >= 3:
            poly(d, c, sp, fill, outline=outline, w=w)
        return sp

    def seg(self, d, c, a, b, w=3, fill=OUT):
        A, B = self.to_cam(*a), self.to_cam(*b)
        if A[2] < NEAR and B[2] < NEAR:
            return
        if A[2] < NEAR or B[2] < NEAR:
            k = (NEAR - A[2]) / (B[2] - A[2])
            M = tuple(A[j] + (B[j] - A[j]) * k for j in range(3))
            if A[2] < NEAR:
                A = M
            else:
                B = M
        line(d, c, [self.scr(*A), self.scr(*B)], w=w, fill=fill)

    def box(self, d, c, x0, y0, z0, x1, y1, z1, col, w=3, side_k=0.78, top_k=1.12, shade_fn=None):
        """Axis-aligned box; only the faces turned towards the camera are drawn (far ones first)."""
        from .draw import shade
        cxp, cyp, czp = self.pos
        faces = [  # (points, outward normal, colour factor)
            ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1), 1.0),
            ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), 0.9),
            ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0), side_k),
            ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0), side_k),
            ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0), top_k),
            ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0), 0.6),
        ]
        vis = []
        for pts, n, k in faces:
            mx = sum(q[0] for q in pts) / 4; my = sum(q[1] for q in pts) / 4; mz = sum(q[2] for q in pts) / 4
            to_cam = (cxp - mx, cyp - my, czp - mz)
            if n[0] * to_cam[0] + n[1] * to_cam[1] + n[2] * to_cam[2] > 1e-6:
                vis.append((self.depth(mx, my, mz), pts, k))
        for _, pts, k in sorted(vis, key=lambda v: -v[0]):
            self.quad(d, c, pts, shade(col, k), w=w)

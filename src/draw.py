"""Anti-aliased vector drawing via analytic distance fields (numpy only).

Coordinates: symbol space is a unit circle (ring radius = 1), y axis points UP.
A Canvas maps symbol space to pixels (center, radius in px).
"""
import numpy as np


class Canvas:
    def __init__(self, w, h, cx, cy, R):
        self.w, self.h, self.cx, self.cy, self.R = w, h, cx, cy, R
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        # pixel centers -> symbol space
        self.X = (xs + 0.5 - cx) / R
        self.Y = -(ys + 0.5 - cy) / R
        self.px = 1.0 / R  # one pixel in symbol units

    def seg_dist(self, a, b):
        ax, ay = a; bx, by = b
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            return np.hypot(self.X - ax, self.Y - ay)
        t = np.clip(((self.X - ax) * dx + (self.Y - ay) * dy) / L2, 0, 1)
        return np.hypot(self.X - (ax + t * dx), self.Y - (ay + t * dy))

    def arc_dist(self, c, r, a0, a1):
        """Distance to a circular arc. Angles in radians, measured clockwise from 12 o'clock,
        arc goes from a0 to a1 (a1 > a0)."""
        X, Y = self.X - c[0], self.Y - c[1]
        ang = np.mod(np.arctan2(X, Y), 2 * np.pi)  # clockwise from +y
        span = a1 - a0
        if span <= 0:
            return np.full_like(X, 1e9)
        rel = np.mod(ang - a0, 2 * np.pi)
        on = rel <= span
        d_ring = np.abs(np.hypot(X, Y) - r)
        p0 = (c[0] + r * np.sin(a0), c[1] + r * np.cos(a0))
        p1 = (c[0] + r * np.sin(a1), c[1] + r * np.cos(a1))
        d_end = np.minimum(np.hypot(self.X - p0[0], self.Y - p0[1]),
                           np.hypot(self.X - p1[0], self.Y - p1[1]))
        return np.where(on, d_ring, d_end) if span < 2 * np.pi - 1e-6 else d_ring


def stroke(d, width_px, px):
    """Coverage (0..1) of a stroke of given pixel width from a distance field (symbol units)."""
    half = 0.5 * width_px * px
    return np.clip((half - d) / px + 0.5, 0, 1)


def glow(d, sigma_px, px):
    return np.exp(-0.5 * (d / (sigma_px * px)) ** 2)

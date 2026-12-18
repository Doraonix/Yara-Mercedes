"""Geometry of the candidate symbols.

All coordinates live in "symbol space": the ring is the unit circle centred on the
origin, x to the right, y UP. Angles given in degrees are measured clockwise from
12 o'clock (so 0 = straight up, 90 = 3 o'clock, 180 = straight down).

Every symbol is a list of strokes. A stroke is a dense polyline (N x 2 array) that
starts at the point where it should start growing when the symbol is drawn on, so
the same data serves the static design boards and the animated reveal.
"""
import numpy as np


def _dir(deg):
    a = np.deg2rad(deg)
    return np.array([np.sin(a), np.cos(a)])


def ring_hit(P, deg):
    """Where a ray from P (inside the ring) heading at `deg` meets the unit circle."""
    P = np.asarray(P, float)
    u = _dir(deg)
    b = P @ u
    c = P @ P - 1.0
    return P + (-b + np.sqrt(b * b - c)) * u


def segment(P, Q, n=64):
    t = np.linspace(0, 1, n)[:, None]
    return np.asarray(P, float) * (1 - t) + np.asarray(Q, float) * t


def bent_arm(J, deg0, curvature, step=0.002):
    """Circular arc starting at J, initial heading deg0, bending at constant curvature
    (positive = clockwise) until it reaches the ring."""
    pts = [np.asarray(J, float)]
    a = np.deg2rad(deg0)
    p = pts[0].copy()
    for _ in range(5000):
        q = p + step * np.array([np.sin(a), np.cos(a)])
        if q @ q >= 1.0:
            lo, hi = 0.0, 1.0
            for _ in range(40):
                m = 0.5 * (lo + hi)
                r = p + m * (q - p)
                lo, hi = (m, hi) if r @ r < 1.0 else (lo, m)
            pts.append(p + lo * (q - p))
            break
        p = q
        a += curvature * step
        pts.append(p.copy())
    return np.array(pts)


# --------------------------------------------------------------------------------------
# Option A  "Y"  -- straight, symmetric letter Y.
# Junction 0.30 R below centre; the arms open at about 62 degrees (a letter Y, not a
# 120-degree star) and land on the ring 40 degrees either side of 12 o'clock.
def symbol_A():
    J = np.array([0.0, -0.30])
    # arm angle chosen so the arm lands exactly 40 degrees from 12 o'clock on the ring
    target = np.array([np.sin(np.deg2rad(40)), np.cos(np.deg2rad(40))])
    arm = np.rad2deg(np.arctan2(target[0] - J[0], target[1] - J[1]))
    return {
        "junction": J,
        "strokes": [
            segment(J, ring_hit(J, -arm)),
            segment(J, ring_hit(J, arm)),
            segment(J, ring_hit(J, 180)),
        ],
    }


# Option B  "y / branch"  -- asymmetric: one long main stroke (top-right to bottom-left,
# like the long stroke of a lowercase y, or a leaf's midrib) and one side branch.
def symbol_B():
    tilt = 12.0
    C = np.array([0.12, 0.0])
    top = ring_hit(C, tilt)
    bottom = ring_hit(C, 180 + tilt)
    J = bottom + 0.42 * (top - bottom)
    return {
        "junction": J,
        "strokes": [
            segment(J, top),
            segment(J, ring_hit(J, -28.0)),
            segment(J, bottom),
        ],
    }


# Option C  "open Y"  -- symmetric, the two arms are circular arcs that leave the
# junction at +-20 degrees and bend outward (radius 1.82 x ring radius).
def symbol_C():
    J = np.array([0.0, -0.30])
    k = 0.55
    return {
        "junction": J,
        "strokes": [
            bent_arm(J, -20.0, -k),
            bent_arm(J, 20.0, k),
            segment(J, ring_hit(J, 180)),
        ],
    }


SYMBOLS = {"A": symbol_A, "B": symbol_B, "C": symbol_C}


def get(name):
    return SYMBOLS[name]()

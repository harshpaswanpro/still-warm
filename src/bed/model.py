"""Pebble-bed heat battery: six modules, a kiln that gives heat by day and batches that need steam at night.
web/model.js is the same model."""
import math

import numpy as np

WAYS = ["together", "one", "chain"]
STEP = 60.0


class Rng:
    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFF

    def u(self):
        self.s = self.s + 0x6D2B79F5 & 0xFFFFFFFF
        t = (self.s ^ self.s >> 15) * (self.s | 1) & 0xFFFFFFFF
        t ^= t + ((t ^ t >> 7) * (t | 61) & 0xFFFFFFFF) & 0xFFFFFFFF
        return (t ^ t >> 14) / 4294967296


def days(c):
    """Kiln heat and batch loads for each day, as factors around 1."""
    r = Rng(4021)
    return [(1 + c["kiln_spread"] * (2 * r.u() - 1), [1 + c["batch_spread"] * (2 * r.u() - 1) for _ in c["batches"]]) for _ in range(c["days"])]


def full(c):
    """Air flow times its heat capacity, W per degree, at full charging rate."""
    return c["charge_mw"] * 1e6 / (c["gas"] - c["back"])


def fan_kw(c):
    """Fan power to push the full charging air through one module, from the Ergun equation for pressure drop."""
    t = (c["gas"] + c["back"]) / 2 + 273
    rho, mu, cp = 101325 / (287 * t), 2.9e-5, 1040
    flow = full(c) / cp / rho
    v, e, d = flow / (math.pi / 4 * c["wide"] ** 2), c["empty"], c["pebble"]
    drop = (150 * mu * (1 - e) ** 2 * v / (e ** 3 * d ** 2) + 1.75 * rho * v ** 2 * (1 - e) / (e ** 3 * d)) * c["tall"]
    return drop * flow / c["fan_efficiency"] / 1000


def blow(c, bed, air, w, up):
    """Push air (degrees, flow w) through one module for a minute. Returns the air temperature on leaving."""
    # contact grows with flow to the power 0.6, so slower air gives up more of its heat
    pull = 1 - math.exp(-c["ntu"] * (w / full(c)) ** -0.4 / c["cells"])
    k = w * STEP / (c["mass"] * c["heat"] / c["cells"])
    for i in range(len(bed)) if up else range(len(bed) - 1, -1, -1):
        d = (air - bed[i]) * pull
        air -= d
        bed[i] += d * k
    return air


def through(c, beds, line, air, w, up):
    for m in line:
        air = blow(c, beds[m], air, w, up)
    return air


def load(c, h, f):
    """Steam heat wanted at hour h, in W."""
    return sum(1e6 * mw * k for (s, long, mw), k in zip(c["batches"], f) if (h - s) % 24 < long)


def run(c, way):
    n = c["modules"]
    beds = [[float(c["back"])] * c["cells"] for _ in range(n)]
    cap = n * c["mass"] * c["heat"] * (c["gas"] - c["back"])
    out = {"want": 0.0, "gave": 0.0, "took": 0.0, "fan": 0.0, "left": 0.0}
    all_ = list(range(n))
    fill, use, push = 0, 0, fan_kw(c)
    for d, (kiln, f) in enumerate(days(c)):
        # a day runs from 08:00 to 08:00
        for t in range(1440):
            h = (8 + t / 60) % 24
            if t == 0:
                fill = 0
            keep = d > 1
            fan = push * 1000 * STEP
            if c["kiln"][0] <= h < c["kiln"][1]:
                w, use = full(c) * kiln, 0
                if way == "together":
                    if fill < n:
                        end = 0.0
                        for b in beds:
                            end += blow(c, b, c["gas"], w / n, False) / n
                        out["took"] += keep * w * (c["gas"] - end) * STEP
                        out["fan"] += keep * fan * n * (1 / n) ** 2.75
                        if end > c["stop"]:
                            fill = n
                elif fill < n:
                    line = all_[fill:fill + (2 if way == "chain" else 1)]
                    mid = blow(c, beds[line[0]], c["gas"], w, False)
                    end = blow(c, beds[line[1]], mid, w, False) if len(line) > 1 else mid
                    out["took"] += keep * w * (c["gas"] - end) * STEP
                    out["fan"] += keep * fan * len(line)
                    # a chain moves on when the first module is nearly full, because the next one catches the rest
                    if mid > (c["gas"] - 25 if len(line) > 1 else c["stop"]):
                        fill += 1
            q = load(c, h, f)
            if q > 0:
                gave = 0.0
                while use < n:
                    line = all_[use:use + (2 if way == "chain" else 1)]
                    last = beds[line[-1]][-1] if way != "together" else sum(b[-1] for b in beds) / n
                    if last < c["need"]:
                        use = n if way == "together" else use + 1
                        if way == "chain" and use < n:
                            use = n if len(line) == 1 else use
                        continue
                    w = min(full(c) * 1.6, q / (last - c["back"]))
                    if way == "together":
                        end = sum(blow(c, b, c["back"], w / n, True) for b in beds) / n
                        out["fan"] += keep * fan * n * (w / n / full(c)) ** 2.75
                    else:
                        first = blow(c, beds[line[0]], c["back"], w, True)
                        end = blow(c, beds[line[1]], first, w, True) if len(line) > 1 else first
                        out["fan"] += keep * fan * len(line) * (w / full(c)) ** 2.75
                        if len(line) > 1 and first < c["back"] + 25:
                            use += 1
                    gave = min(q, w * (end - c["back"]))
                    break
                out["want"] += keep * q * STEP
                out["gave"] += keep * gave * STEP
            if t % 60 == 0:
                for b in beds:
                    for i in range(len(b)):
                        b[i] -= (b[i] - c["back"]) * c["leak"]
        if d > 1:
            out["left"] += sum(x - c["back"] for b in beds for x in b) * c["mass"] * c["heat"] / c["cells"] / cap
    k = (c["days"] - 2)
    mwh = 3.6e9 * k
    return {"share": 100 * out["gave"] / out["want"], "want": out["want"] / mwh, "gave": out["gave"] / mwh, "boiler": (out["want"] - out["gave"]) / mwh,
            "took": out["took"] / mwh, "fan": out["fan"] / 3.6e6 / k, "left": 100 * out["left"] / k, "label": cap / 3.6e9}

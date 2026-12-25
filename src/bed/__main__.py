"""Compare the three ways and write reports/, assets/ and web/data.json."""
import json
from pathlib import Path

import matplotlib
import yaml

from .model import WAYS, run

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
C = yaml.safe_load((ROOT / "config.yml").read_text())


def main():
    base = {w: run(C, w) for w in WAYS}
    size = {n: {w: run({**C, "modules": n}, w)["share"] for w in WAYS} for n in range(4, 9)}
    need = {t: {w: run({**C, "need": t}, w)["share"] for w in WAYS} for t in (180, 220, 250, 280, 320)}
    # the same pebbles in a wider, shorter bed
    shape = {b: {w: run({**C, "wide": b, "tall": C["tall"] * (C["wide"] / b) ** 2}, w)["fan"] for w in WAYS} for b in (C["wide"], 1.5, 1.8, 2.1, 2.4)}
    (ROOT / "reports/results.json").write_text(json.dumps({"base": base, "by_modules": size, "by_steam_air_temperature": need, "fan_kwh_by_bed_width": shape}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps(C))
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=150)
    for w, col, name in (("chain", "#b4531a", "In a chain"), ("together", "#22496b", "All together"), ("one", "#6f7a80", "One after another")):
        ax.plot(list(size), [size[n][w] for n in size], color=col, lw=2.4, marker="o", ms=4, label=name)
    ax.legend(frameon=False, loc="lower right")
    ax.set(ylim=(0, 104), xticks=list(size), xlabel="Modules in the battery", ylabel="Night steam from the battery, %")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "assets/modules.png")
    for w in WAYS:
        print(w, {k: round(v, 1) for k, v in base[w].items()})
    print(size, need, shape)


if __name__ == "__main__":
    main()

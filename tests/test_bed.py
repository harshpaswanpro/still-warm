import json
import subprocess
from pathlib import Path

import pytest
import yaml

from bed.model import WAYS, blow, full, run

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())
R = {w: run(C, w) for w in WAYS}


def test_heat_lost_by_air_is_heat_gained_by_pebbles():
    bed = [float(C["back"])] * C["cells"]
    w = full(C)
    out = blow(C, bed, C["gas"], w, True)
    stored = sum(x - C["back"] for x in bed) * C["mass"] * C["heat"] / C["cells"]
    assert stored == pytest.approx(w * (C["gas"] - out) * 60)


def test_no_heat_appears_from_nowhere():
    for r in R.values():
        assert r["gave"] < r["took"] < r["gave"] * 1.12


def test_pebbles_never_leave_the_possible_range():
    bed = [float(C["back"])] * C["cells"]
    for up in (False, True) * 200:
        blow(C, bed, C["back"] if up else C["gas"], full(C), up)
        assert all(C["back"] - 1e-6 <= x <= C["gas"] + 1e-6 for x in bed)


def test_chain_gives_more_steam_but_needs_more_fan_power():
    assert R["chain"]["share"] > R["together"]["share"] + 10 > R["one"]["share"]
    assert R["chain"]["fan"] > R["together"]["fan"]
    # both in MWh: the extra heat is worth several times the extra electricity
    assert R["chain"]["gave"] - R["together"]["gave"] > 5 * (R["chain"]["fan"] - R["together"]["fan"]) / 1000


def test_a_large_battery_hides_the_difference():
    a, b = (run({**C, "modules": 8}, w)["share"] for w in ("together", "chain"))
    assert abs(a - b) < 3


def test_web_page_gives_the_same_numbers():
    js = "import{run,WAYS}from'./web/model.js';const c=JSON.parse(process.argv[1]);console.log(JSON.stringify([4,6,7].map(m=>WAYS.map(w=>run({...c,modules:m},w)))))"
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(C)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for m, row in zip((4, 6, 7), got):
        for w, g in zip(WAYS, row):
            assert g == pytest.approx(run({**C, "modules": m}, w))

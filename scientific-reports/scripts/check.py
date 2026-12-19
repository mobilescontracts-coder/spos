#!/usr/bin/env python3
"""Verify the compact SPoS data and optionally replay all 20 reference S6 seeds."""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean
import subprocess
import sys
import xml.etree.ElementTree as ET

from models import ROOT, menu, restore


def require(test, label):
    if not test:
        raise ValueError(label)


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def checks(name):
    return rows(f"results/checks/{name}.csv")


def files():
    manifest = (ROOT / "SHA256SUMS").read_text("utf-8").splitlines()
    for line in manifest:
        expected, rel = line.split("  ", 1)
        path = ROOT / rel
        require(path.is_file(), f"Missing file {rel}")
        raw = path.read_bytes()
        if path.suffix in (".md", ".py", ".json", ".cff"):
            raw = raw.replace(b"\r\n", b"\n")
        require(hashlib.sha256(raw).hexdigest() == expected, f"Checksum mismatch in {rel}")
    print(f"Verified {len(manifest)} file digests.")


def diagram_check(data):
    net = ET.fromstring(data)
    arcs, guards = [], []
    for page in net.iter("page"):
        name = page.find("pageattr").get("name")
        nodes = {n.get("id"): n for n in page if n.tag in ("place", "trans")}
        for t in page.findall("trans"):
            if t.findtext("cond/text"):
                guards.append((name, t.findtext("text"), t.findtext("cond/text")))
        for arc in page.findall("arc"):
            p = nodes[arc.find("placeend").get("idref")]
            t = nodes[arc.find("transend").get("idref")]
            a, b = p.findtext("text"), t.findtext("text")
            if arc.get("orientation") == "TtoP":
                a, b = b, a
            arcs.append((name, a, b, arc.findtext("annot/text"), p.findtext("type/text")))
    for kind, records in (("arcs", arcs), ("guards", guards)):
        exported = rows(f"figures/cpn/CPN_{kind}.csv")
        require(sorted(records) == sorted(tuple(r.values()) for r in exported), "CPN " + kind)
    print(f"Matched {len(arcs)} arcs and {len(guards)} nonempty guards to the CPN model.")


def model_checks():
    variants = restore()
    diagram_check(variants["SPoS_Issuance.cpn"])
    cases = menu()
    full = {i for i, row in cases.items() if row["recharge"] == "full recharge"}
    require(full == set(range(425, 437)), "Full recharge case IDs")
    print(f"Verified {len(variants)} model hashes and opening markings, {len(cases)} RQ2 cases.")
    for name, count in (("state_space", 47), ("issuance_state_space", 18)):
        cases = checks(name)
        require(len(cases) == len({r["case"] for r in cases}) == count, name)
        for r in cases:
            state = tuple(int(r[k]) for k in ("markings", "arcs", "terminal", "unintended_dead"))
            require(state == (449, 976, 1, 0), r["case"])
            require(int(r["valid"]) == int(r["certified"]) + int(r["unserved_valid"]), r["case"])
            require(int(r["matched"]) == 3 * int(r["certified"]), r["case"])
    print("Verified archived state-space summaries for 47 main and 18 issuance cases.")


def payments():
    data = checks("payments")
    keys = {(int(r["scenario"]), int(r["seed"])) for r in data}
    require(len(data) == 120 and keys == {(i, j) for i in range(1, 7) for j in range(4101, 4121)},
            "Reference scenario and seed pairs")
    for r in data:
        n = int(r["certificates"])
        require(n == int(r["receipts"]) and 3*n == int(r["expected"]) == int(r["matched"])
                and int(r["credits"]) == 18*n and int(r["residual"]) == 0, "Payment run " + r["run"])
    for item in rows("results/main/table_05.csv"):
        runset = [r for r in data if "S" + r["scenario"] == item["case"]]
        require(sum(int(r["matched"]) for r in runset) == int(item["paid_duties"]), item["case"])
    sample = checks("witness")
    require(len(sample) == 192 and all(r["amount"] == "6" for r in sample)
            and len({(r["tx"],r["slot"]) for r in sample}) == 192, "First epoch duties")
    print("Verified 120 payment records against Table 5 and 192 first-epoch duties.")


def issuance():
    groups = defaultdict(dict)
    for r in checks("issuance_runs"):
        n = int(r["certs"])
        pay, cap, seed = (int(r[k]) for k in ("pay", "cap", "seed"))
        group = groups[pay, r["arm"], cap]
        require(seed not in group, "Duplicate issuance trajectory")
        require(3*n == int(r["paid"]) and 4*n == int(r["work"])
                and 3*n*pay == int(r["credits"]) == int(r["closing_supply"])-31200
                and n + int(r["failed"]) == int(r["offered"]) == 102400, "Issuance run " + r["run"])
        group[seed] = r
    require(len(groups) == 18 and all(set(g) == set(range(12101,12121)) for g in groups.values()),
            "Issuance seed sets")
    cap_points = rows("figures/results/FigureS12.csv")
    require(len(cap_points) == 1200, "Cap trajectory length")
    for r in cap_points:
        pct = 100*int(r["at_cap_count"])/int(r["key_runs"])
        require(abs(pct - float(r["at_cap_pct"])) < 1e-8, "Cap count")
        key = (int(r["pay"]), r["arm"], int(r["cap"]))
        field = "cap_pct_e" + r["opening_epoch"]
        if field in groups[key][12101]:
            require(abs(mean(float(t[field]) for t in groups[key].values()) - pct) < 1e-8, field)
    for r in rows("results/supplementary/S12.csv"):
        key = int(r["credits_per_duty"]), r["rule"].lower(), int(r["cap"] or 0)
        for field in ("seat_gini", "closing_gini", "group_seats_pct", "completion_pct", "rate"):
            source = "group_seat_pct" if field == "group_seats_pct" else field
            require(abs(mean(float(t[source]) for t in groups[key].values()) - float(r[field])) < 1e-8,
                    f"S12 {key} {field}")
    for r in rows("results/supplementary/S13.csv"):
        pay, cap = int(r["pay"]), int(r["cap"])
        test, base = groups[pay, "spos", cap], groups[pay, "root", 0]
        for k, field in (("seat_gini","seat_gini_delta"), ("completion_pct","completion_pp")):
            delta = mean(float(test[s][k]) - float(base[s][k]) for s in test)
            require(abs(delta - float(r[field])) < 1e-8, "S13 " + field)
        ratio = math.exp(mean(math.log(float(test[s]["rate"])/float(base[s]["rate"])) for s in test))
        require(abs(ratio - float(r["rate_ratio"])) < 1e-8, "S13 rate ratio")
    print("Verified 360 issuance runs, S12 cap counts and S12-S13 point estimates.")


def replay():
    from s6_reference import simulate
    expected = checks("s6_expected")
    require([int(r["seed"]) for r in expected] == list(range(4101,4121)), "S6 seeds")
    for r in expected:
        h = hashlib.sha256()
        totals = [0] * 4
        for row in simulate(int(r["seed"])):
            h.update(("\t".join(map(str, row)) + "\n").encode("ascii"))
            if row[0] == "E":
                for i, j in enumerate((4, 5, 8, 16)):
                    totals[i] += row[j]
        require(h.hexdigest() == r["sha256"], "Replay digest for seed " + r["seed"])
        require(totals == [int(r[k]) for k in ("offers","certificates","paid_duties","ticks")],
                "Replay totals for seed " + r["seed"])
    print("S6 Python replay matched all 20 archived digests over 2,000 epochs and 128,000 owner records.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Also simulate the S6 Python reference")
    args = parser.parse_args()
    files()
    model_checks()
    payments()
    issuance()
    for script, options in (("build_tables.py", ["--check"]), ("check_native.py", [])):
        sys.stdout.flush()
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts" / script), *options], check=True)
    if args.replay:
        replay()

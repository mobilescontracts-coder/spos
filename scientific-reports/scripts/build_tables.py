#!/usr/bin/env python3
"""Rebuild or check SPoS article Tables 5–11 from the compact seed extracts."""
import argparse
import csv
import io
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MAIN = ROOT / "results" / "main"

# Input filename, archive path below study/, fields, selection, first seed, groups
# The archive version is 1.0.0, https://doi.org/10.5281/zenodo.25243072.
SUITES = {
    "integrated": (
        "integrated/study/seeds.csv",
        "run cell scen seed epochs nshards nval ntx policy capon compon screen recover "
        "valid finalised missed paid matched short fixed post full_runs opening_gini closing_gini "
        "seats_gini seats_hhi seats_majority credits_hhi members vote_mass focal_seats_pct "
        "focal_vote_pct focal_credits_pct completion_pct",
        lambda r: int(r["cell"]) in (*range(1, 11), 26, 28, 30, 32, 39, 40, 41), 4101, 17),
    "ownership": (
        "integrated/split/by_seed.csv",
        "run seed horizon mode keys reward opening focal_seats all_seats focal_credits "
        "all_credits closing total_closing seats_pct credits_pct closing_pct",
        lambda r: r["horizon"] == "200" and r["reward"] == "flat" and
        (r["mode"] == "hidden" or (r["mode"] == "ideal" and r["keys"] in ("2", "4"))), 4101, 5),
    "screening": (
        "threshold/seeds.csv",
        "source seed case recovery cutoff offers certificates short fixed unfilled extra ticks "
        "perfect completion_pct extra_per_100 throughput",
        lambda r: r["case"] == "6" and r["recovery"] == "1", 4101, 5),
    "workload": (
        "targeted/study/seeds.csv",
        "run seed block arm nval nshards ntx epochs valid finalised ticks cohort_seats_pct "
        "seat_gini completion_pct goodput",
        lambda r: r["block"] == "17", 8101, 4),
    "scaling": (
        "targeted/confirm/seeds.csv",
        "run seed reset arm load_per_shard nshards nval ntx offered finalised ticks completion_pct goodput",
        lambda r: r["reset"] == "0" and r["arm"] in ("raw", "full") and
        (r["load_per_shard"] == "256" or (r["load_per_shard"], r["nshards"]) == ("32", "128")), 9101, 10),
    "device": (
        "lightweight/runs.csv",
        "run seed arm load recovery offered certs ticks work debit extra completion_pct rate "
        "retries_per_100_offers max_device_work max_device_share_pct debit_per_cert",
        lambda r: r["load"] == "1024", 12101, 5),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(archive=None):
    data = {}
    for name, (rel, fields, keep, _, groups) in SUITES.items():
        path = DATA / (name + ".csv")
        if archive:
            path = archive / "study" / rel
        with path.open(newline="", encoding="utf-8-sig") as f:
            rows = [{k: row[k] for k in fields.split()} for row in csv.DictReader(f)
                    if archive is None or keep(row)]
        require(len(rows) == groups * 20 and all(keep(row) for row in rows),
                f"Unexpected run set in {path}")
        data[name] = rows
    return data


def group(data, suite, **filters):
    rows = sorted((r for r in data[suite] if all(r[k] == str(v) for k, v in filters.items())),
                  key=lambda r: int(r["seed"]))
    first = SUITES[suite][3]
    require([int(r["seed"]) for r in rows] == list(range(first, first + 20)),
            f"Missing or duplicate seed in {suite} {filters}")
    return rows


def mean(rows, name):
    # Match the release's floating-point addition order for a vector of 20 values.
    vals = [float(r[name]) for r in rows]
    require(len(vals) == 20 and all(math.isfinite(v) for v in vals), name)
    a, b, c, d, e, f, g, h = [vals[i] + vals[i + 8] for i in range(8)]
    total = ((a + b) + (c + d)) + ((e + f) + (g + h))
    for x in vals[16:]:
        total += x
    return total / 20


def means(rows, fields):
    return [mean(rows, k) for k in fields.split()]


def count(rows, key):
    return sum(int(r[key]) for r in rows)


def validate(data):
    for r in data["integrated"]:
        require(int(r["finalised"]) + int(r["missed"]) == int(r["valid"]) and
                int(r["short"]) == int(r["fixed"]) + int(r["post"]) and
                int(r["paid"]) == int(r["matched"]) == 3 * int(r["finalised"]) and
                int(r["full_runs"]) == (int(r["missed"]) == 0),
                "Accounting mismatch in integrated run " + r["run"])
    for r in data["ownership"]:
        for field, num, den in [("seats_pct", "focal_seats", "all_seats"),
                                ("credits_pct", "focal_credits", "all_credits"),
                                ("closing_pct", "closing", "total_closing")]:
            require(math.isclose(float(r[field]), 100 * int(r[num]) / int(r[den])),
                    "Owner share mismatch in run " + r["run"])
    for suite, certs, offers, rate in [("screening", "certificates", "offers", "throughput"),
                                        ("workload", "finalised", "valid", "goodput"),
                                        ("scaling", "finalised", "offered", "goodput"),
                                        ("device", "certs", "offered", "rate")]:
        for r in data[suite]:
            n = int(r[certs])
            require(math.isclose(float(r["completion_pct"]), 100 * n / int(r[offers])) and
                    math.isclose(float(r[rate]), n / int(r["ticks"])),
                    f"Completion or rate mismatch in {suite}, seed {r['seed']}")
    for r in data["device"]:
        require(int(r["work"]) == 4 * int(r["certs"]), "Work mismatch, run " + r["run"])


def results(data):
    def cell(i):
        return group(data, "integrated", cell=i)

    tables = {}
    a, b = [], []
    for i in range(1, 7):
        rows = cell(i)
        a.append([f"S{i}", *(count(rows, k) for k in
                            "finalised missed paid short fixed post full_runs".split())])
        b.append([f"S{i}", *means(rows, "opening_gini closing_gini seats_gini seats_hhi "
                                         "seats_majority credits_hhi")])
    tables["05"] = "case certificates missed paid_duties short filled residual complete_runs", a
    tables["06a"] = "case opening_gini closing_gini seats_gini seats_hhi seats_majority credits_hhi", b

    a = []
    for mode, label, keys in [("hidden", "Separate tags", (1, 2, 4)), ("ideal", "Shared tag", (2, 4))]:
        for k in keys:
            rows = group(data, "ownership", mode=mode, keys=k)
            a.append([label, k, *means(rows, "seats_pct credits_pct closing_pct")])
    tables["06b"] = "registration keys seats_pct credits_pct closing_pct", a

    a = []
    for s2, s6, label in [(7, 26, "SPoS"), (8, 28, "Traditional PoS"),
                          (9, 30, "Sortition"), (10, 32, "Round-robin")]:
        a.append([label, *means(cell(s2), "members vote_mass focal_seats_pct focal_vote_pct "
                                          "focal_credits_pct"), mean(cell(s6), "completion_pct")])
    tables["07"] = "rule s2_keys s2_votes s2_seats_pct s2_votes_pct s2_credits_pct s6_completion_pct", a

    a = []
    for cutoff in (45, 49, 53, 57, 61):
        rows = group(data, "screening", cutoff=cutoff)
        shard_epochs = len(rows) * 100 * 4
        a.append([cutoff, 100 * count(rows, "short") / shard_epochs, count(rows, "unfilled"),
                  *means(rows, "completion_pct extra_per_100 throughput"), count(rows, "perfect")])
    tables["08"] = "cutoff short_pct unfilled completion_pct extra_per_100 rate complete_runs", a

    a = []
    for arm in ("raw", "transform", "score", "full"):
        rows = group(data, "workload", arm=arm)
        a.append([arm, *means(rows, "cohort_seats_pct seat_gini completion_pct goodput")])
    tables["09"] = "rule group_seats_pct seat_gini completion_pct rate", a

    a = []
    for n in (4, 16, 64, 128):
        pair = [group(data, "scaling", load_per_shard=256, nshards=n, arm=arm)
                for arm in ("raw", "full")]
        require(all(int(r["nval"]) == n * 32 and int(r["ntx"]) == n * 256
                    for rows in pair for r in rows), f"Unexpected scaling inputs for {n} shards")
        a.append([n, n * 32, n * 256, *(mean(rows, k)
                                       for k in ("completion_pct", "goodput") for rows in pair)])
    tables["10"] = "shards validators offers_per_epoch raw_completion_pct spos_completion_pct raw_rate spos_rate", a

    a = []
    for arm, label in [("pos", "Traditional PoS"), ("algo", "Sortition"), ("spos", "SPoS"),
                       ("rawR", "Raw stake"), ("sposR", "SPoS")]:
        rows = group(data, "device", arm=arm)
        a.append([label, ("Off", "On")[int(rows[0]["recovery"])],
                  *means(rows, "completion_pct rate retries_per_100_offers max_device_work "
                               "max_device_share_pct debit_per_cert")])
    tables["11"] = "rule recovery completion_pct rate retries_per_100 busiest busiest_share_pct debit_per_cert", a
    return tables


def contrasts(data):
    shares = [mean(group(data, "integrated", cell=i), "focal_seats_pct") for i in (39, 41, 40, 2)]
    print("S2 seat share (neither, cap, square root, both):", ", ".join(f"{x:.3f}%" for x in shares))
    for load in (32, 256):
        pair = [group(data, "scaling", load_per_shard=load, nshards=128, arm=arm)
                for arm in ("raw", "full")]
        def rate(row):
            return int(row["finalised"]) / int(row["ticks"])
        ratio = math.exp(math.fsum(math.log(rate(b) / rate(a)) for a, b in zip(*pair)) / 20)
        print(f"128 shards, {load} requests/shard: SPoS/raw rate {ratio:.2f}x ({(ratio-1)*100:+.2f}%)")


def formatted(x):
    return f"{x:.10f}".rstrip("0").rstrip(".") if isinstance(x, float) else x


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with the distributed CSV files without writing.")
    parser.add_argument("--archive", type=Path, help="Also verify inputs and outputs against an extracted Zenodo SPoS directory.")
    args = parser.parse_args()
    data = load()
    if args.archive:
        require(data == load(args.archive), "Extracts differ from the release")
    validate(data)
    tables = results(data)
    outputs = {}
    for label, (fields, rows) in tables.items():
        s = io.StringIO()
        w = csv.writer(s, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows([formatted(x) for x in row] for row in rows)
        name = MAIN / f"table_{label}.csv"
        if args.archive:
            archived = args.archive / "results" / f"T{label.upper()}.csv"
            require(archived.read_text(encoding="utf-8") == s.getvalue(), f"Mismatch with {archived}")
        if args.check:
            require(name.read_text(encoding="utf-8") == s.getvalue(), f"Mismatch with {name}")
        outputs[name] = s.getvalue()
    contrasts(data)
    if not args.check:
        MAIN.mkdir(parents=True, exist_ok=True)
        for path, contents in outputs.items():
            path.write_bytes(contents.encode("utf-8"))
    print("Verified" if args.check else "Wrote", len(outputs), "CSV files for Tables 5-11.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, ZeroDivisionError) as error:
        sys.exit(f"Table reconstruction failed: {error}")

#!/usr/bin/env python3
"""Reconstruct archived SPoS study models or create a single configured RQ2 case."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "model"
NAMES = ("SPoS_Issuance.cpn", "SPoS_LW.cpn", "SPoS_RQ2.cpn", "SPoS_RQ2_FullRecharge.cpn")
THRESHOLDS = (45, 49, 53, 57, 61)


def verify_xml(data, token):
    doc = ET.fromstring(data)
    pages = doc.findall("./cpnet/page")
    tokens = doc.findall('.//place[text="P_RunConfig"]/initmark/text')
    if len(pages) != 7 or [node.text for node in tokens if node.text] != [token]:
        raise ValueError("Expected seven pages and a single P_RunConfig marking " + token)


def restore():
    """Recover exact archived bytes, applying edits in reverse source-line order."""
    manifest = json.loads((MODEL / "variants.json").read_text(encoding="utf-8"))
    if tuple(r["name"] for r in manifest) != NAMES:
        raise ValueError("Unexpected model manifest")
    result = {}
    for entry in manifest:
        name = entry["name"]
        if name == NAMES[0]:
            data = (MODEL / name).read_bytes()
        else:
            lines = result[entry["parent"]].decode("utf-8").splitlines(keepends=True)
            for start, stop, replacement in reversed(entry["edits"]):
                lines[start:stop] = replacement.splitlines(keepends=True)
            data = "".join(lines).encode("utf-8")
        if hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError("Archived SHA-256 mismatch for " + name)
        verify_xml(data, entry["token"])
        result[name] = data
    return result


def menu():
    with (MODEL / "experiments.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    index = {int(row["case"]): row for row in rows}
    if len(index) != 339 or len(rows) != len(index):
        raise ValueError("Unexpected RQ2 case menu")
    return index


def configure(variants, row, offset=0, cutoff=53):
    case = int(row["case"])
    if offset not in range(20) or cutoff not in THRESHOLDS:
        raise ValueError("Unknown seed offset or cutoff")
    if cutoff != 53 and case not in (5, 6, 12, 26):
        raise ValueError("Cutoff sensitivity is defined only for cases 5, 6, 12 and 26")
    full = row["recharge"] == "full recharge"
    data = variants[NAMES[3] if full else NAMES[2]]
    original = b'1`rq2(430,0)' if full else b'1`rq2(6,0)'
    threshold = b"val mobileThreshold = 53;"
    if data.count(original) != 1 or data.count(threshold) != 2:
        raise ValueError("Unexpected RQ2 configuration declarations")
    token = f"1`rq2({case},{offset})"
    data = data.replace(original, token.encode()).replace(
        threshold, f"val mobileThreshold = {cutoff};".encode())
    verify_xml(data, token)
    return data


def save(name, data):
    path = ROOT / "generated" / name
    path.parent.mkdir(exist_ok=True)
    if path.is_symlink():
        raise FileExistsError("Refusing a symbolic link at " + str(path))
    if path.exists() and path.read_bytes() == data:
        print("Already matches", path.name)
        return
    with path.open("xb") as target:
        target.write(data)
    print("Created", path.relative_to(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=int, help="Case ID from model/experiments.csv")
    parser.add_argument("--offset", type=int, choices=range(20), default=0)
    parser.add_argument("--cutoff", type=int, choices=THRESHOLDS, default=53)
    args = parser.parse_args()
    variants = restore()
    if args.case is None:
        if args.offset or args.cutoff != 53:
            parser.error("Specify --case with a non-default offset or cutoff")
        for name in NAMES[1:]:
            save(name, variants[name])
        return
    row = menu().get(args.case)
    if row is None:
        parser.error("Use a case number listed in model/experiments.csv")
    try:
        data = configure(variants, row, args.offset, args.cutoff)
    except ValueError as error:
        parser.error(str(error))
    seed = int(row["seed"]) + args.offset
    save(f"rq2-{args.case}-seed-{seed}-cutoff-{args.cutoff}.cpn", data)
    print(f"Case {args.case}, seed {seed}, {row['epochs']} epochs, {row['recharge']}.")


if __name__ == "__main__":
    main()

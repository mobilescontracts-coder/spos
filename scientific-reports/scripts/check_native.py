"""Check archived Access/CPN markings against three issuance run summaries, offline."""
import csv
import gzip
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "model/SPoS_Issuance.cpn"
RUNS = ROOT / "results/checks/issuance_runs.csv"
NATIVE = ROOT / "results/checks/native"


def check(ok, label):
    if not ok:
        raise ValueError(f"Native marking mismatch: {label}")


def numbers(text):
    return {k: int(v.replace("~", "-")) for k, v in re.findall(r"(\w+)=(~?\d+)", text)}


def gini(values):
    return sum((2*i - 129)*x for i, x in enumerate(sorted(values), 1)) / (128*sum(values))


def verify(case, row, digest):
    name, cap, pay = case["name"], case["stake_cap"], case["reward_per_duty"]
    status = (NATIVE / f"{name}-status.tsv").read_text().split("\t")
    check(status[:6] == [name, digest, "100", "1", "3701", "No more enabled transitions!"], name)
    with gzip.open(NATIVE / f"{name}-closing.txt.gz", "rt") as f:
        closing = f.read()
    cfg = dict(seed=12101, epochs=100, nshards=4, nval=128, ntx=1024, scen=8, split=1,
               policy=0, k=4, lanes=1, retries=2, stakeCap=cap, slotPay=pay)
    check(cfg.items() <= numbers(closing.split("},ep=")[0]).items(), name + " configuration")
    check(all(x in closing for x in ("},ep=101,vals=[", "screen=true", "recover=true",
                                     "capon=true", "compon=true")), name + " settings")
    with gzip.open(NATIVE / f"{name}-epochs.txt.gz", "rt") as f:
        tokens = f.read().split("++")
    check(len(tokens) == 100, name + " epoch count")
    balance = {i: 2400 if i <= 8 else 100 for i in range(1, 129)}
    seats, sums = Counter(), Counter()
    tokens.sort(key=lambda t: int(re.search(r"ep=(\d+)", t).group(1)))
    for e, token in enumerate(tokens, 1):
        head, data, tail = re.fullmatch(r"1`\{(ep=.*?),owners=\[(.*?)\](.*?)\}", token.strip()).groups()
        r = numbers(head + tail)
        obs = [numbers(t) for t in re.findall(r"\{([^{}]+)\}", data)]
        tag = f"{name} epoch {e}"
        check(r["ep"] == e and len(obs) == 128 and {o["owner"] for o in obs} == balance.keys(), tag)
        n = r["finalized"]
        check(r["bad"] == r["residual"] == r["rejected"] == 0 and r["receipts"] == n, tag)
        check(r["expected"] == r["matched"] == r["paid"] == 3*n, tag + " duties")
        check(r["offered"] == n + r["lwFailed"] == 1024 and r["lwWork"] == 4*n, tag + " work")
        capped = sum(v >= cap for v in balance.values())
        if e in (1, 11, 26, 51, 76, 100):
            sums[f"cap_pct_e{e}"] = 100*capped/128
        for o in obs:
            i = o["owner"]
            check(o["initial"] == balance[i] and o["penalties"] == o["rewards"] % pay == 0, tag)
            balance[i] += o["rewards"]
            check(balance[i] == o["closing"], f"{tag} owner {i}")
            seats[i] += o["seats"]
        credits = sum(o["rewards"] for o in obs)
        check(credits == pay*r["paid"], tag + " credits")
        check(sum(o["seats"] for o in obs) == r["primarySeats"] + r["recoveredSeats"], tag + " seats")
        sums.update(offered=r["offered"], certs=n, ticks=r["ticks"], work=r["lwWork"],
                    debit=r["lwDebit"], extra=r["lwExtra"], failed=r["lwFailed"], paid=r["paid"], credits=credits)
    vals = [numbers(t) for t in re.findall(r"\{(key=[^{}]+)\}", closing)]
    check(len(vals) == 128 and {v["key"]: v["bal"] for v in vals} == balance, name + " final balances")
    s, b, n = sum(seats.values()), sum(balance.values()), sums["certs"]
    sums.update(cap=cap, pay=pay, seed=12101, seats=s, closing_supply=b, seat_gini=gini(seats.values()),
                seat_hhi=sum((v/s)**2 for v in seats.values()), largest_seat_pct=100*max(seats.values())/s,
                groupSeats=sum(seats[i] for i in range(1, 9)), closing_gini=gini(balance.values()),
                group_closing_pct=100*sum(balance[i] for i in range(1, 9))/b, issued_to_opening=sums["credits"]/31200,
                completion_pct=100*n/sums["offered"], rate=n/sums["ticks"], retries_per_100=100*sums["extra"]/sums["offered"])
    sums["group_seat_pct"] = 100*sums["groupSeats"]/s
    for key, value in sums.items():
        check(math.isclose(value, float(row[key]), rel_tol=1e-11), f"{name} {key}")
    check(case["epochs"] == 100 and case["firings"] == 3701 and case["completed"] == n and
          case["ticks"] == sums["ticks"] and case["credits"] == sums["credits"] and
          case["capped_at_opening_100"] == capped, name + " summary")


def main():
    archive = json.loads((NATIVE / "results.json").read_text())
    digest = hashlib.sha256(MODEL.read_bytes()).hexdigest()
    check(archive["sha256"] == digest and archive["seed"] == 12101, "model or seed")
    with RUNS.open(newline="") as f:
        rows = list(csv.DictReader(f))
    cases = archive["cases"]
    check([(c["name"], c["run"]) for c in cases] == [("reference", 1), ("middle", 301), ("low", 141)],
          "case list")
    check(archive["epoch_rows"] == 300 and archive["owner_rows"] == 38400 and
          archive["final_balances"] == 384, "archive dimensions")
    for case in cases:
        row, = [r for r in rows if int(r["run"]) == case["run"]]
        check(row["arm"] == "spos", case["name"])
        verify(case, row, digest)
    print("Verified 3 archived Access/CPN runs, 300 epochs and 384 terminal balances.")


if __name__ == "__main__":
    main()

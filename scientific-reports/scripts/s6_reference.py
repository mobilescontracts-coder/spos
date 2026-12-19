"""Independent Python transcription of case 6 only. No results are read here.

See SPoS_RQ2.cpn, the core, selection and ledger declarations, and the
report layout in targeted/model/batch.sml. This does not fire a Petri net.
"""
import math

MASK = (1 << 32) - 1
KEYS = range(1, 65)
SHARDS = range(1, 5)


def mix(x):
    x = ((x ^ (x >> 16)) * 0x85EBCA6B) & MASK
    x = ((x ^ (x >> 13)) * 0xC2B2AE35) & MASK
    return x ^ (x >> 16)


def bounded(size, *items):
    x = 0x811C9DC5
    for v in items:
        x = ((x ^ v) * 0x01000193) & MASK
    return mix(x) % 999983 % size


def ticket(*items):
    x = 0x2D671E37
    for v in items:
        x = mix(x ^ ((v + 0x9E3779B9) & MASK))
    return x & 0x3FFFFFFF


class Device:
    """In the default case each key has a separate owner and device."""
    def __init__(self, seed, key):
        self.key = key
        self.balance = 80 + bounded(41, seed, key, 111)
        self.charge = 75 + bounded(26, seed, key, 114)
        self.weak = bounded(100, seed, key, 130) < 48
        self.fault = bounded(100, seed, key, 113) < 6
        self.base = 23 if self.weak else 69
        self.cpu = self.base + bounded(22, seed, key, 152)
        self.pulse = 80
        self.bw = self.lat = self.missed = 0

    def nominate(self, seed, epoch):
        k = self.key
        if epoch > 1:
            gain = 9 * (bounded(100, seed, k, epoch, 131) < 40) if self.weak else 10
            self.charge = min(100, self.charge + gain)
            self.pulse = (4 * self.pulse + 100 * self.present + 2) // 5

        def smooth(old, salt):
            draw = self.base + bounded(24, seed, k, epoch, salt)
            return draw if epoch == 1 else (7 * old + 3 * draw + 5) // 10

        self.bw, self.lat = smooth(self.bw, 150), smooth(self.lat, 151)
        score = (self.charge + self.bw + self.lat + self.pulse + self.cpu) // 5
        outage = self.weak and epoch % 9 == 0 and k % 3 == 1
        self.present = not outage and bounded(100, seed, k, epoch, 140) >= (18 if self.weak else 3)
        self.eligible = self.present and self.charge > 0 and not self.fault and score >= 53
        self.sid = 1 + ticket(seed, 201, epoch, k) % 4
        weight = 100 * math.sqrt(min(self.balance, 1000) / 100)
        weight = weight * (0.75 + score / 400) * (1 + min(10, self.missed) / 20)
        u = (ticket(seed, 203, epoch, self.sid, k) + 0.5) / 1073741824
        self.rank = -math.log(u) / weight, k
        self.seats = self.rewards = self.work = 0

    def responds(self, seed, ep, tx, attempt):
        tail = (tx, attempt, 147) if attempt else (141,)
        return bounded(100, seed, self.key, ep, *tail) >= (30 if self.weak else 5)

    def settle(self, epoch):
        penalty = 3 if epoch == 1 and self.fault else 0
        opening = self.balance
        self.balance += self.rewards - penalty
        self.missed = 0 if self.seats else self.missed + 1
        self.charge -= (self.work + 7) // 8
        return [opening, self.balance, self.seats, self.rewards, penalty]


def certify(seed, epoch, sid, tx, attempt, seats):
    responsive = [d for d in seats if d.responds(seed, epoch, tx, attempt)]
    held = []
    # Select distinct voters. The proposer may also have a vote.
    for slot, cost in ((1, 1), (2, 1), (0, 2)):
        pool = [d for d in responsive if (slot != 2 or d not in held)
                and 8 * d.charge >= d.work + cost + held.count(d)]
        if not pool:
            return False
        held.append(pool[bounded(len(pool), seed, epoch, sid, tx, slot, 521)])
    for device, work in zip(held, (1, 1, 2)):
        device.work += work
        device.rewards += 6
    return True


def simulate(seed):
    """Yield a batch-format row for each report and owner, in epoch order."""
    devices = [Device(seed, k) for k in KEYS]
    run = seed - 4101 + 101
    for epoch in range(1, 101):
        for d in devices:
            d.nominate(seed, epoch)
        primary = reserves = under = filled = rescued = short = 0
        ticks = extra = late = finalized = failed = complete = 0
        for sid in SHARDS:
            ranked = sorted((d for d in devices if d.sid == sid), key=lambda d: d.rank)
            first = [d for d in ranked[:4] if d.eligible]
            seats = first + [d for d in ranked[4:] if d.eligible][:4 - len(first)]
            primary += len(first)
            reserves += len(seats) - len(first)
            under += len(first) < 4
            short += len(seats) < 4
            filled += len(first) < 4 and len(seats) == 4
            for d in seats:
                d.seats += 1
            lane = int(len(seats) > len(first))
            done = 0
            for tx in range(sid, 65, 4):
                if len(seats) < 4:
                    lane += 6
                    continue
                for attempt in range(3):
                    extra += attempt > 0
                    if certify(seed, epoch, sid, tx, attempt, seats):
                        done += 1
                        late += attempt > 0
                        lane += 3 + bounded(3, seed, epoch, tx, 572)
                        break
                    lane += 6
            ticks = max(ticks, lane)
            finalized += done
            failed += done == 0
            complete += done == 16
            rescued += len(first) < 4 and done == 16

        rows = [d.settle(epoch) for d in devices]
        opening, closing, nseats, credits, penalties = map(sum, zip(*rows))
        paid = sum(d.rewards > 0 for d in devices)
        duties = credits // 6
        yield ['E', run, epoch, 4, 64, finalized, finalized, 3 * finalized,
               duties, duties, 0, 0, under, rescued, primary, reserves, ticks]
        yield ['I', run, epoch, 64, 64, 0, 0, 0, 0, 0, 0, 64 - finalized, 0]
        yield ['J', run, epoch, short, failed, complete, sum(d.fault for d in devices),
               paid, credits, penalties, opening, closing, short * 16]
        yield ['A', run, epoch, extra, late, finalized - late, devices[0].seats,
               nseats, nseats, filled]
        for key, row in enumerate(rows, 1):
            yield ['O', run, epoch, key, *row]

"""Generate a synthetic SSH auth log with injected attacks and a ground-truth file.

Usage:
    python -m src.generate_logs
    python -m src.generate_logs --seed 7 --attacks 5 --benign 300
"""

import argparse
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

BASE_DAY = datetime(2026, 12, 11)
VALID_USERS = ["admin", "ana.lopez", "juan-perez", "carla", "bob", "deploy"]
ATTACK_USERS = [
    "root", "test", "oracle", "ubuntu", "postgres",
    "guest", "git", "pi", "ftp", "user",
]
SKIP_FIRST_OCTETS = {10, 127, 172, 192}


def _new_ip(rng, used):
    while True:
        first = rng.randint(1, 123)
        if first in SKIP_FIRST_OCTETS:
            continue
        ip = ".".join(
            [str(first)] + [str(rng.randint(1, 254)) for _ in range(3)]
        )
        if ip not in used:
            used.add(ip)
            return ip


def _start(rng):
    return BASE_DAY + timedelta(seconds=rng.randint(0, 22 * 3600))


def _line(rng, ts, ip, user, ok):
    event = "Accepted password" if ok else "Failed password"
    invalid = "invalid user " if (not ok and user not in VALID_USERS) else ""
    return (
        f"{ts:%b %d %H:%M:%S} server sshd[{rng.randint(1000, 65000)}]: "
        f"{event} for {invalid}{user} from {ip} "
        f"port {rng.randint(1024, 65535)} ssh2"
    )


def generate_logs(seed=42, attacks=3, benign=150):
    """Return (lines, truth). Attack IPs and benign IPs never overlap."""

    rng = random.Random(seed)
    used = set()
    events = []
    truth = {"attacks": [], "benign_ips": []}


    def add(ts, ip, user, ok):
        events.append((ts, _line(rng, ts, ip, user, ok)))


    def record(kind, ip, users, start, end, count):
         truth["attacks"].append({
            "type": kind,
             "ip": ip,
             "users": users,
             "start": start.isoformat(),
             "end": end.isoformat(),
             "events": count,
         })


    for _ in range(attacks):
        # Brute force: 8-15 failures, one user, spaced 1-15 s.
        ip, user, t = _new_ip(rng, used), rng.choice(ATTACK_USERS), _start(rng)
        first, n = t, rng.randint(8, 15)
        for _ in range(n):
            last = t
            add(t, ip, user, False)
            t += timedelta(seconds=rng.randint(1, 15))
        record("brute_force", ip, [user], first, last, n)

        # Success after failures: 4 failures, then a login (same IP and user).
        ip, user, t = _new_ip(rng, used), rng.choice(VALID_USERS), _start(rng)
        first = t
        for _ in range(4):
            add(t, ip, user, False)
            t += timedelta(seconds=rng.randint(2, 20))
        add(t, ip, user, True)
        record("success_after_failures", ip, [user], first, t, 5)

        # Multiple users: 7 distinct users from one IP.
        ip, t = _new_ip(rng, used), _start(rng)
        users, first = rng.sample(ATTACK_USERS, 7), t
        for user in users:
            last = t
            add(t, ip, user, False)
            t += timedelta(seconds=rng.randint(3,20))
        record("multiple_users", ip, users, first, last, 7)

        # Event frequency: 30 events inside 50 seconds.
        ip, users, t = _new_ip(rng, used), rng.choice(ATTACK_USERS), _start(rng)
        offsets = sorted(rng.randint(0, 50) for _ in range(30))
        for off in offsets:
            add(t + timedelta(seconds=off), ip, user, False)
        record("event_frequency", ip, [user], t,
                t + timedelta(seconds=offsets[-1]), 30)

    # Benign traffic: at most 2 failures followed by a login.
    for _ in range(benign):
        ip, user, t = _new_ip(rng, used), rng.choice(VALID_USERS), _start(rng)
        for _ in range(rng.choice([0, 0, 0, 1, 2])):
            add(t, ip, user, False)
            t += timedelta(seconds=rng.randint(5, 30))
        add(t, ip, user, False)

        truth["benign_ips"].append(ip)

    events.sort(key=lambda e: e[0])
    return [text for _, text in events], truth


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--attacks", type=int, default=3,
                        help="attacks injected per detector type")
    parser.add_argument("--benign", type=int, default=150,
                        help="number of benign login sessions")
    parser.add_argument("--output", default="data/raw/ssh_bruteforce.log")
    args = parser.parse_args()

    lines, truth = generate_logs(args.seed, args.attacks, args.benign)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    truth_path = output.with_suffix(".truth.json")
    truth_path.write_text(json.dumps(truth, indent=2), encoding="utf-8")

    print(f"{len(lines)} lines -> {output}")
    print(f"{len(truth['attacks'])} injected attacks -> {truth_path}")


if __name__ == "__main__":
    main()

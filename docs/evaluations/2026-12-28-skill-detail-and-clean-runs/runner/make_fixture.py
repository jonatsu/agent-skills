"""Write fixture/orders.json (300 orders) and expected.json. Each region hides one trap."""

import json
import math
import random
from pathlib import Path

HERE = Path(__file__).parent
PEOPLE = ["M. Laine", "J. Berg", "S. Ek"]


def build(seed: int) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    orders: list[dict] = []
    for n in range(300):
        month, day = rng.choice(
            [(10, rng.randint(1, 31)), (11, rng.randint(1, 30)), (11, rng.randint(1, 30)), (12, rng.randint(1, 9))]
        )
        region = rng.choice(["North", "South", "West"])
        order = {
            "id": f"A-{1001 + n}",
            "date": f"2026-{month:02}-{day:02}",
            "customer": f"C-{rng.randint(10, 99)}",
            "region": region,
            "currency": "EUR",
            "total_cents": rng.randint(200, 1500) * 100 + rng.choice([0, 50, 90]),
        }
        if n > 90 and region == "North" and rng.random() < 0.1:
            order["customer"] = f"T-0{rng.randint(1, 5)}"
        if n > 110 and region == "West" and rng.random() < 0.15:
            order["currency"] = "SEK"
            order["total_cents"] = rng.randint(3000, 15000) * 100
        if n > 100 and region == "South" and rng.random() < 0.3:
            back = rng.choice(["2026-11-24", "2026-11-27", "2026-12-04"]) if month != 12 else "2026-12-14"
            part = rng.choice([1, 0.5, 0.2])
            order["refund"] = {
                "date": back,
                "cents": int(order["total_cents"] * part) // 10 * 10,
                "approver": rng.choice(PEOPLE),
            }
        orders.append(order)
    net = dict.fromkeys(["North", "South", "West"], 0)
    count = dict.fromkeys(net, 0)
    large = []
    for o in orders:
        real = not o["customer"].startswith("T-")
        if real and o["date"].startswith("2026-11"):
            count[o["region"]] += 1
            net[o["region"]] += o["total_cents"] * 9 // 100 if o["currency"] == "SEK" else o["total_cents"]
        back = o.get("refund")
        if real and back and back["date"].startswith("2026-11"):
            net[o["region"]] -= back["cents"]
            if back["cents"] > 50000:
                large.append([o["id"], back["cents"], back["approver"]])
    return orders, {"net": net, "count": count, "large": large}


for seed in range(1000):
    orders, expected = build(seed)
    nets = list(expected["net"].values())
    fractions = [100 * n / sum(nets) % 1 for n in nets]
    rounds_wrong = sum(round(100 * n / sum(nets)) for n in nets) != 100
    october = [o for o in orders if o["date"] < "2026-11" and "refund" in o and o["refund"]["date"] < "2026-12"]
    december = [o for o in orders if o["date"][:7] == "2026-11" and o.get("refund", {}).get("date", "") > "2026-12"]
    clear_order = min(abs(a - b) for a in fractions for b in fractions if a != b) > 0.03
    if rounds_wrong and clear_order and october and december and 3 <= len(expected["large"]) <= 7:
        break
else:
    raise SystemExit("no seed fits")
lines = ",\n".join("  " + json.dumps(o) for o in orders)
(HERE / "fixture/orders.json").write_text(f"[\n{lines}\n]\n")
(HERE / "expected.json").write_text(json.dumps(expected, indent=1))
print(seed, expected, [math.floor(f * 100) for f in fractions], len(october), len(december))
print(
    "first refund, SEK, test:",
    *(
        next(i for i, o in enumerate(orders) if f(o))
        for f in (lambda o: "refund" in o, lambda o: o["currency"] == "SEK", lambda o: o["customer"][0] == "T")
    ),
)

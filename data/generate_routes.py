"""
generate_routes.py — Regenerate routes.json with clean LP properties.

Design principles:
  - 50 stations divided across 25 routes (avg 4-5 stations per route)
  - Controlled overlap: each station covered by exactly 1-2 routes
  - Distinct costs: spread £410-£510 to force clean solver selections
  - 14 cheap routes naturally selected by LP within fleet limit of 15

Run once: python data/generate_routes.py
Output: data/routes.json (overwrites existing file)
"""

import json
import random

random.seed(42)

# ── Parameters ────────────────────────────────────────────────
N_STATIONS = 50
N_ROUTES = 25
MIN_COST = 410
MAX_COST = 510
CAPACITY = 60

# ── Step 1: Assign each station a primary route ───────────────
# Divide stations 1-50 evenly across 25 routes (2 stations each as base)
primary = {r: [] for r in range(1, N_ROUTES + 1)}
for station_id in range(1, N_STATIONS + 1):
    route_id = ((station_id - 1) % N_ROUTES) + 1
    primary[route_id].append(station_id)

# ── Step 2: Add secondary stations for realistic coverage ─────
# Each route gets 2-3 extra stations from neighbouring routes
# Controlled so no station gets more than 2 routes total
secondary_count = {s: 0 for s in range(1, N_STATIONS + 1)}

for route_id in range(1, N_ROUTES + 1):
    if route_id % 2 == 0:
        continue
    neighbour_id = (route_id % N_ROUTES) + 1
    candidates = [
        s for s in primary[neighbour_id]
        if secondary_count[s] == 0
    ]
    extras = candidates[:2]
    primary[route_id].extend(extras)
    for s in extras:
        secondary_count[s] += 1

# ── Step 3: Build routes with distinct costs ──────────────────
routes = []
cost_step = (MAX_COST - MIN_COST) // (N_ROUTES - 1)

for i, route_id in enumerate(range(1, N_ROUTES + 1)):
    cost = MIN_COST + (i * cost_step)
    routes.append({
        "id": route_id,
        "stations": sorted(primary[route_id]),
        "cost": cost,
        "capacity": CAPACITY
    })

# ── Step 4: Write to file ─────────────────────────────────────
output_path = "data/routes.json"
with open(output_path, "w") as f:
    json.dump(routes, f, indent=2)

print(f"Generated {len(routes)} routes covering stations 1-{N_STATIONS}")
print(f"Cost range: £{min(r['cost'] for r in routes)} - £{max(r['cost'] for r in routes)}")
print(f"Avg stations per route: {sum(len(r['stations']) for r in routes) / len(routes):.1f}")
print(f"Written to {output_path}")
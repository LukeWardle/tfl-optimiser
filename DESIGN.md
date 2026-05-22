TfL Bus Route Optimisation — Design Document
Author: L Wardle
Date: 23rd April 2026
Status: Design Phase
1. Requirements
Must-Have:

Load and validate stations.json and routes.json with clear error messages for bad data
Build a 50x25 coverage matrix A where A[i,j] = 1 if route j serves station i
Build cost vector c containing the daily operating cost for each of the 25 routes
Apply fleet constraint — no more than 15 routes selected
Solve using scipy.optimize.linprog (LP relaxation — x_j in [0,1])
Validate solution against all constraints after solving
22 pytest tests covering all modules
Professional README explaining the problem, approach, and results
Written results report summarising selected routes and total daily cost

Should-Have:

Verify formulation before running solver (verify_formulation.py)
Export results to CSV for TfL operations team

Could-Have (deferred to v2):

Route visualisation on a map (matplotlib)
What-if scenario analysis
Multi-objective optimisation (cost vs service quality)
Real-time passenger tracking
Multi-day scheduling

2. Problem Formulation
Type: Linear Programming
Variables: x_j in [0,1] for j = 1..25 routes (LP relaxation of binary selection)
Objective: minimise total daily operating cost
minimise c @ x
Constraints:

Coverage:  -A_cov @ x <= -1  (50 constraints, one per active station, negated for scipy)
Fleet:      sum(x) <= 15      (1 constraint — max buses available)
Bounds:     0 <= x_j <= 1    (handled by scipy bounds — not added to A_ub)

Note on LP relaxation: x_j is allowed to be fractional rather than strictly 0 or 1.
After solving, any route with x_j > 0.5 is treated as selected. This makes the
problem solvable with scipy.optimize.linprog rather than requiring integer programming.
Note on 30-minute circuit constraint: routes exceeding 30 minutes are not included
in routes.json — this constraint is pre-enforced by the dataset and does not need
to be added to the solver.
3. Architecture
```
tfl_optimiser/
├── src/
│   ├── __init__.py
│   ├── data.py             — Load and validate stations.json and routes.json
│   ├── formulation.py      — Build A_cov, cost vector c, fleet constraint
│   ├── solver.py           — scipy.optimize.linprog wrapper
│   └── validation.py       — Coverage, capacity, fleet checks
├── tests/
│   ├── __init__.py
│   ├── test_data.py
│   ├── test_formulation.py
│   ├── test_solver.py
│   ├── test_validation.py
│   └── test_integration.py
├── data/
|   ├── generate_routes.py  — Script to generate synthetic routes.json data.
│   ├── stations.json       — 50 station records (id, name, demand)
│   └── routes.json         — 25 route records (id, stations, cost, capacity)
├── main.py                 — Orchestration: load → formulate → solve → validate → report
├── verify_formulation.py   — Sanity check formulation before solving
├── export_results.py       — Export results to CSV for stakeholders
├── DESIGN.md               — This document
├── README.md
└── requirements.txt
```
4. Risks

Infeasible solution: if any station has zero route coverage the solver will fail.
Mitigation: run verify_formulation.py before solver to catch uncovered stations early.
Float tolerance: LP solver returns floating-point values, not exact integers.
Mitigation: use tolerance=1e-6 in all validation checks, never exact equality.
Data quality: malformed JSON or missing fields will cause silent errors downstream.
Mitigation: validate all fields in data.py at load time — fail fast with clear messages.

5. Success Criteria

All 50 active stations covered (validate_solution() returns valid=True)
Fleet size is 15 or fewer routes selected
Solver completes in under 10 seconds
22 pytest tests passing
Professional README complete with LP formulation section
Written results report complete

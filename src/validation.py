""" 
validation.py — Post-solve constraint verification 
=================================================== 
Checks that the LP solution satisfies all TfL constraints: 
binary relaxation, station coverage, and fleet size limit. 

"""

import numpy as np 
from typing import List, Dict

def validate_solution(solution: np.ndarray, 
                      stations: List[Dict], 
                      routes: List[Dict], 
                      max_buses: int = 15, 
                      tolerance: float = 1e-6) -> Dict:
  """ 
  Validate LP solution against all TfL constraints. 
 
  Args: 
    solution:   Route selection vector x (n_routes,) 
    stations:   Station data from load_stations() 
    routes:     Route data from load_routes() 
    max_buses:  Fleet size limit (default 15) 
    tolerance:  Numerical tolerance for float comparisons 
 
  Returns dict with: 
    valid:      bool — True iff all constraints satisfied 
    violations: List[str] — empty if valid 
    coverage:   np.ndarray — routes per station 
    total_cost: float — total daily operating cost 
    buses_used: int — number of selected routes 

  """
  violations = []

  # ── Check 1: Binary constraint  (x_j in [0, 1]) ─────────────
  non_binary = np.where( 
    (solution < -tolerance) | (solution > 1 + tolerance) 
  )[0] 
  if len(non_binary) > 0: 
    violations.append( 
      f"Non-binary values at route indices {non_binary.tolist()}" 
    )

  # ── Check 2: Station coverage  (each station ≥ 1 route) ─────
  coverage = _compute_coverage(solution, stations, routes) 
  uncovered = [i for i, c in enumerate(coverage) if c < 1 - tolerance] 
  if uncovered: 
    violations.append( 
      f"{len(uncovered)} stations without coverage: {uncovered[:5]}" 
    )

  # ── Check 3: Fleet size  (sum(x) ≤ max_buses) ───────────────
  buses_used = solution.sum() 
  if buses_used > max_buses + tolerance: 
    violations.append( 
      f"Fleet exceeded: {buses_used:.2f} > {max_buses}" 
    )

  # ── Compute cost ─────────────────────────────────────────────
  total_cost = float(sum( 
    route["cost"] * solution[j] 
    for j, route in enumerate(routes) 
  )) 
 
  return { 
    "valid":      len(violations) == 0, 
    "violations": violations, 
    "coverage":   coverage, 
    "total_cost": total_cost, 
    "buses_used": int(round(buses_used)), 
  }

def _compute_coverage(solution: np.ndarray, 
                      stations: List[Dict], 
                      routes: List[Dict]) -> np.ndarray: 
  """
  
  Count how many selected routes serve each station.
  
  """ 
  coverage = np.zeros(len(stations)) 
  for j, route in enumerate(routes): 
    if solution[j] > 0.5:   # Route is selected (≥0.5 threshold) 
      for station_id in route["stations"]: 
        i = station_id - 1   # 1-indexed to 0-indexed 
        if 0 <= i < len(stations): 
          coverage[i] += 1 
  return coverage
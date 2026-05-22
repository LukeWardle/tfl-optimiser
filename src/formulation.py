""" 
  formulation.py — Build LP constraint matrices from TfL data 
  ============================================================= 
  Translates business rules into scipy.optimize.linprog format: 
      minimise:    c @ x 
      subject to:  A_ub @ x <= b_ub 
                   bounds: 0 <= x_j <= 1 
                   
"""
import numpy as np
from typing import List, Dict, Tuple

def build_coverage_matrix(stations: List[Dict],
                          routes: List[Dict]) -> np.ndarray:
  """
  Build coverage constraint matrix A_cov.

  A_cov[i, j] = 1 if route j serves station i, else 0.
  shape: (n_stations, n_routes) = (50, 25) in full Tfl data.
  Sparse: ~80% zeros (each route serves ~5 of 50 stations).

  Coverage constraint (before negation):
    A_cov @ x >= ones(n_stations)
  After negation for scipy:
    -A_cov @ x <= -ones (n_stations)
  
  """
  n_s = len(stations)
  n_r = len(routes)
  A = np.zeros((n_s, n_r), dtype=float)
  for j, route in enumerate(routes):
    for station_id in route["stations"]:
      i = station_id -1   # Convert 1-indexed ID to 0-indexed row
      if not (0 <= i < n_s):
        raise ValueError(
          f"Route {route['id']} references invalid station ID {station_id}"
        )
      A[i, j] = 1.0
  return A

def build_cost_vector(routes: List[Dict]) -> np.ndarray:
  """
  Extract daily operating cost for each route.

  c[j] = cost of operating route j for one day (£).
  Objective: minimise c @ x = total daily cost.
  
  """
  return np.array([route["cost"] for route in routes], dtype=float)

def build_capacity_constraints(routes: List[Dict]) -> Tuple[np.ndarray, np.ndarray]:
  """
  Build binary relaxation constraint: x_j <= 1 for all j.
  (LP relaxation: x_j in [0, 1] instead of strict {0, 1})

  Returns:
  A_ub: Identity matrix (n_routes, n_routes)
  B_ub: Ones vector (n_routes,)
  
  """
  n_r = len(routes)
  return np.eye(n_r, dtype=float), np.ones(n_r, dtype=float)

def build_fleet_constraint(routes: List[Dict],
                           max_buses: int = 15) -> Tuple[np.ndarray, np.ndarray]:
  """
  Build fleet size constraint: sum(x_j) <= max_buses.

  Returns:
    A_ub: Row vector of ones, shape (1, n_routes)
    B_ub: [max_buses], shape (1,)
  
  """
  n_r = len(routes)
  return np.ones((1, n_r), dtype=float), np.array([max_buses], dtype=float)

def formulate_problem(stations: List[Dict], 
                        routes: List[Dict], 
                        max_buses: int = 15) -> Dict: 
  """ 
  Build complete LP problem in scipy.optimize.linprog format. 
 
  Returns dict with: 
    "c":      cost vector (n_routes,) 
    "A_ub":   inequality constraint matrix (51, n_routes) 
    "b_ub":   inequality bounds (51,) 
    "bounds": (0, 1) — LP relaxation of binary variables 
  
  """ 
  c = build_cost_vector(routes) 
 
  # Coverage: negate for scipy  A @ x <= b  convention 
  A_cov = build_coverage_matrix(stations, routes) 
  A_cov_ub = -A_cov 
  b_cov_ub = -np.ones(len(stations), dtype=float) 
 
  # Fleet size: sum(x) <= max_buses 
  A_fleet, b_fleet = build_fleet_constraint(routes, max_buses) 
 
  # Stack all inequality constraints 
  A_ub = np.vstack([A_cov_ub, A_fleet]) 
  b_ub = np.hstack([b_cov_ub, b_fleet]) 
  # A_ub.shape = (n_s + n_r + 1, n_r) = (51, 25) for full data 
  return {"c": c, "A_ub": A_ub, "b_ub": b_ub, "bounds": [(0, 1)] * len(routes)} 
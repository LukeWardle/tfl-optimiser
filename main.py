""" 
main.py — Complete TfL optimisation pipeline 
============================================= 
Orchestrates: load → formulate → solve → validate → report. 
Each stage exits cleanly on failure with an informative message. 

""" 
import sys
import numpy as np
from src.data import load_stations, load_routes
from src.formulation import formulate_problem
from src.solver import solve_optimization, SolverError
from src.validation import validate_solution

def main() -> int:
  """
  Run complete optimisation pipeline. Returns 0 on success, 1 on failure.
  
  """
  print("=" * 62)
  print("TfL Bus Route Optimisation")
  print("=" * 62)

  # ── Stage 1: Load data ────────────────────────────────────── 
  print("\nLoading data...")
  try:
    stations = load_stations()
    routes = load_routes()
    print(f"Loaded {len(stations)} stations, {len(routes)} routes")
  except FileNotFoundError as e:
    print(f"Data file not found: {e}")
    return 1
  except Exception as e:
    print(f"Error loading data: {e}")
    return 1
  
  # ── Stage 2: Formulate LP ─────────────────────────────────── 
  print("\nFormulating LP problem...")
  problem = formulate_problem(stations, routes, max_buses=15)
  print(f"Variables: {len(problem['c'])} (routes)")
  print(f"Constraints: {problem['A_ub'].shape[0]}")

  # ── Stage 3: Solve ────────────────────────────────────────── 
  print("\nSolving optimisation...")
  try:
    result = solve_optimization(
      c = problem["c"],
      A_ub = problem["A_ub"],
      b_ub = problem["b_ub"],
      bounds = problem["bounds"]
    )
  except SolverError as e:
    print(f"SOLVER ERROR: {e}")
    return 1
  
  print(f"Status: {result['message']}")
  print(f"Solve time: {result['solve_time']:.3f} seconds")

  if not result["success"]:
    print("\n Solver did not find a feasible solution.")
    print("Check: all stations appear in at least one route?")
    print("Check: fleet size >= minimum routes needed?")
    return 1
  # ── Stage 4: Validate ─────────────────────────────────────── 
  print("\nValidating solution...")
  validation = validate_solution(result["solution"], stations, routes)

  if validation["valid"]:
    print("All constraints satisfied")
  else:
    print("Constraint violations detected:")
    for v in validation["violations"]:
      print(f" - {v}")

  # ── Stage 5: Report results ─────────────────────────────────
  print(f"\n{'=' * 62}\nRESULTS\n{'=' * 62}") 
  print(f"Total daily cost: £{validation['total_cost']:,.2f}") 
  print(f"Buses used: {validation['buses_used']} / 15")

  selected = [j for j, x in enumerate(result["solution"]) if x > 0.5]
  # Validate rounded binary solution
  binary_solution = np.array([1.0 if x > 0.5 else 0.0 
                              for x in result["solution"]])
  binary_validation = validate_solution(binary_solution, stations, routes)
  if not binary_validation["valid"]:
    print("\nWARNING: rounded solution violates constraints:")
    for v in binary_validation["violations"]:
      print(f" - {v}")
  print(f"\nSelected routes ({len(selected)})")

  for j in selected[:10]:
    r = routes[j]
    print(f"Route {r['id']:3d}: £{r['cost']} - {len(r['stations'])} stations")

  if len(selected) > 10:
    print(f"... and {len(selected) - 10} more")

  return 0 if validation["valid"] else 1

if __name__ == "__main__":
  sys.exit(main())
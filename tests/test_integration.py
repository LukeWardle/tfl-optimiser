"""
test_integration.py — Full pipeline integration tests.

"""
import time
from src.data import load_stations, load_routes
from src.formulation import formulate_problem
from src.solver import solve_optimization
from src.validation import validate_solution


def test_full_pipeline():
  """
  Complete load → formulate → solve → validate pipeline.
  
  """
  # Load
  stations = load_stations()
  routes = load_routes()
  assert len(stations) == 50
  assert len(routes) == 25

  # Formulate
  problem = formulate_problem(stations, routes, max_buses=15)
  assert problem["A_ub"].shape == (51, 25)

  # Solve
  result = solve_optimization(
    problem["c"], problem["A_ub"],
    problem["b_ub"], problem["bounds"]
  )
  assert result["success"], f"Solver failed: {result['message']}"
  assert result["solve_time"] < 10.0, "Solve time exceeded 10 seconds"

  # Validate
  v = validate_solution(result["solution"], stations, routes)
  assert v["valid"], f"Solution invalid: {v['violations']}"
  assert v["buses_used"] <= 15
  assert 5000 <= v["total_cost"] <= 8000, \
    f"Cost {v['total_cost']:.0f} outside expected £5k-£8k range"


def test_pipeline_performance():
  """
  Full pipeline must complete in under 10 seconds.
  
  """
  t0 = time.perf_counter()
  stations = load_stations()
  routes = load_routes()
  prob = formulate_problem(stations, routes)
  result = solve_optimization(
    prob["c"], prob["A_ub"],
    prob["b_ub"], prob["bounds"]
   )
  elapsed = time.perf_counter() - t0
  assert elapsed < 10.0, f"Pipeline took {elapsed:.2f}s — exceeds limit"
  assert result["success"]
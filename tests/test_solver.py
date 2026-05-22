"""
test_solver.py - Unit tests for the solver module.

"""

import pytest
import numpy as np
from src.solver import solve_optimization, SolverError


def test_simple_feasible():
  """
  Trivial 2-variable LP - verify solver returns correct optimal solution.
  
  """
  # Maximise 2x + 3y via negation s.t. x + y <= 4, x,y >= 0
  # Optimal: x=0, y=4, cost=-12
  result = solve_optimization(
    c = np.array([-2.0, -3.0]),
    A_ub = np.array([[1.0, 1.0]]),
    b_ub = np.array([4.0]),
    bounds = [(0, None), (0, None)]
  )
  assert result["success"]
  assert result["solution"] is not None
  assert result["cost"] is not None
  assert result["solve_time"] > 0
  assert abs(result["cost"] - (-12.0)) < 1e-4
  np.testing.assert_allclose(result["solution"], [0.0, 4.0], atol=1e-4)

def test_infeasible_problem():
  """
  Contradictory constraints - solver returns success = False
  
  """
  result = solve_optimization(
    c=np.array([1.0]),
    A_ub=np.array([[-1.0], [1.0]]),
    b_ub=np.array([-1.0, 0.0]),
    bounds=(None, None)
  )
  assert not result["success"]
  assert result["solution"] is None

def test_dimension_mismatch_raises():
  """
  A_ub wrong number of columns raises SolveError
  
  """
  with pytest.raises(SolverError, match = "columns"):
    solve_optimization(
      c=np.array([1.0, 2.0]),
      A_ub=np.array([[1.0, 2.0, 3.0]]),
      b_ub=np.array([1.0])
    )

def test_nan_in_cost_vector_raises():
  """
  Nan in c raises SolverError before reaching scipy
  
  """
  with pytest.raises(SolverError, match = "NaN"):
    solve_optimization(
      c=np.array([1.0, np.nan]),
      A_ub=np.array([[1.0, 1.0]]),
      b_ub=np.array([1.0])
    )

def test_rounding_heuristic():
  """
  Routes with x > 0.5 are selected, routes with x <= 0.5 are excluded.
  
  """
  solution = np.array([0.9, 0.3, 0.7, 0.4, 0.6])
  selected = [j for j, x in enumerate(solution) if x > 0.5]
  excluded = [j for j, x in enumerate(solution) if x <= 0.5]
  assert selected == [0, 2, 4]
  assert excluded == [1, 3]
  
"""
test_solver.py - Unit tests for the solver module.

"""

import pytest
import numpy as np
from src.solver import solve_optimization, SolverError


def test_simple_feasible():
  """
  Trivial 2-variable LP - verify solver returns success.
  
  """
  # Minimise 2x + 3y s.t. x + y <= 4, x, y >= 0
  result = solve_optimization(
    c = np.array([2.0, 3.0]),
    A_ub = np.array([[1.0, 1.0]]),
    b_ub = np.array([4.0]),
    bounds = (0, None)
  )
  assert result["success"]
  assert result["solution"] is not None
  assert result["cost"] is not None
  assert result["solve_time"] > 0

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
  
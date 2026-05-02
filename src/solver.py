""" 
solver.py — Linear programming solver wrapper 
============================================= 
Wraps scipy.optimize.linprog with validation, 
timing, and standardised return format. 

""" 

import time
import numpy as np
from scipy.optimize import linprog
from typing import Dict, Optional, Tuple

class SolverError(Exception):
  """
  Raised when solver inputs are invalid or solver crashes.
  
  """
  pass

def solve_optimization(c: np.ndarray,
                       A_ub: np.ndarray,
                       b_ub: np.ndarray,
                       bounds: tuple = (0, 1),
                       method: str = "highs") -> Dict:
  """
  Solve LP: minimise c @ x subject to A_ub @ x <= b_ub.

  Args:
    c: Cost vector (n_routes,)
    A_ub:   Inequality constraint matrix (m, n_routes)
    b_ub:   Inequality bounds (m,)
    bounds: Variable bounds (lower, upper). Default (0, 1).
    method: scipy solver method. Default "highs" (fastest).

  Returns dict with:
    solution:   np.ndarray or None
    cost:       float or None
    status:     int ( 0=optimal, 2=feasible, 3=unbounded)
    message:    str from scipy
    solve_time: float seconds
    success:    bool
  
  Raises:
    SolveError: If inputs are malformed.
  
  """

  _validate_inputs(c, A_ub, b_ub)

  t0 = time.perf_counter()
  try:
    result = linprog(
      c = c,
      A_ub = A_ub,
      b_ub = b_ub,
      bounds = bounds,
      method = method,
      options = {"disp": False}
    )
  except Exception as e:
    raise SolverError(f"scipy.optimize.linprog crashed: {e}")
  
  return {
    "solution": result.x if result.success else None,
    "cost": result.fun if result.success else None,
    "status": result.status,
    "message": result.message,
    "solve_time": time.perf_counter() - t0,
    "success": result.success
  }

def _validate_inputs(c: np.ndarray,
                     A_ub: np.ndarray,
                     b_ub: np.ndarray) -> None:
  """
  Validate LP input dimensions and numerical content.

  """
  if c.ndim != 1:
    raise SolverError(f"c must be 1D, got shape {c.shape}")
  n = len(c)
  if A_ub.shape[1] != n:
    raise SolverError(
      f"A_ub columns ({A_ub.shape[1]}) must match c length ({n})"
    )
  if len(b_ub) != A_ub.shape[0]:
    raise SolverError(
      f"b_ub length ({len(b_ub)}) must match A_ub rows ({A_ub.shape[0]})"
    )
  if not np.isfinite(c).all():
    raise SolverError("c contains NaN or inf - check cost data")
  if not np.isfinite(A_ub).all():
    raise SolverError("A_ub contains NaN or inf - check formulation")
  if not np.isfinite(b_ub).all():
    raise SolverError("b_ub contains NaN or inf - check formulation")
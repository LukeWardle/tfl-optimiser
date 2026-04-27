"""test_formulation.py — Tests for the formulation module."""

import pytest
import numpy as np
from src.formulation import (
  build_coverage_matrix,
  build_cost_vector,
  build_capacity_constraints,
  build_fleet_constraint,
  formulate_problem,
)

@pytest.fixture
def sample_stations():
  """Three-station test dataset with known properties."""
  return[
    {"id": 1, "name": "King's Cross", "demand": 100},
    {"id": 2, "name": "Oxford Circus", "demand": 150},
    {"id": 3, "name": "Victoria", "demand": 120},
  ]

@pytest.fixture
def sample_routes():
  """Two-route test dataset — designed so all 3 stations are covered."""
  return [
    {"id": 1, "stations": [1, 2], "cost": 400, "capacity": 60},
    {"id": 2, "stations": [2, 3], "cost": 420, "capacity": 60},
  ]

def test_coverage_matrix_shape(sample_stations, sample_routes):
  """Shape must be (n_stations, n_routes) = (3, 2)."""
  A = build_coverage_matrix(sample_stations, sample_routes)
  assert A.shape == (3, 2), f"Expected (3,2), got {A.shape}"

def test_coverage_matrix_values(sample_stations, sample_routes):
  """Exact cell values must match route station lists."""
  A = build_coverage_matrix(sample_stations, sample_routes)
  # Route 0 (id=1) serves stations 1,2 (rows 0,1)
  assert A[0, 0] == 1, "Station 0 should be on route 0"
  assert A[1, 0] == 1, "Station 1 should be on route 0"
  assert A[2, 0] == 0, "Station 2 should NOT be on route 0"
  # Route 1 (id=2) serves stations 2,3 (rows 1,2)
  assert A[0, 1] == 0, "Station 0 should NOT be on route 1"
  assert A[1, 1] == 1, "Station 1 should be on route 1"
  assert A[2, 1] == 1, "Station 2 should be on route 1"

def test_all_stations_covered(sample_stations, sample_routes):
  """Every station must appear in at least one route."""
  A = build_coverage_matrix(sample_stations, sample_routes)
  for i in range(len(sample_stations)):
    assert A[i, :].sum() >= 1, f"Station {i} has no coverage!"


def test_cost_vector(sample_routes):
  """Costs must be extracted in route order."""
  c = build_cost_vector(sample_routes)
  assert len(c) == 2, "One cost per route"
  assert c[0] == 400, "Route 0 costs £400"
  assert c[1] == 420, "Route 1 costs £420"


def test_formulate_problem_keys(sample_stations, sample_routes):
  """Return dict must contain all four required keys."""
  prob = formulate_problem(sample_stations, sample_routes, max_buses=2)
  assert set(prob.keys()) == {"c", "A_ub", "b_ub", "bounds"}

def test_formulate_problem_shape(sample_stations, sample_routes):
  """A_ub must be (n_s + n_r + 1, n_r) = (6, 2) for sample data."""
  prob = formulate_problem(sample_stations, sample_routes, max_buses=2)
  expected_rows = len(sample_stations) + len(sample_routes) + 1
  assert prob["A_ub"].shape == (expected_rows, 2), \
  f"Expected ({expected_rows},2), got {prob['A_ub'].shape}"

def test_formulation_feasibility(sample_stations, sample_routes):
  """Selecting all routes must satisfy all constraints."""
  prob = formulate_problem(sample_stations, sample_routes, max_buses=2)
  x_all = np.ones(len(sample_routes))
  lhs = prob["A_ub"] @ x_all
  violations = lhs > prob["b_ub"] + 1e-8
  assert not violations.any(), \
    f"Selecting all routes should be feasible, {violations.sum()} violations"
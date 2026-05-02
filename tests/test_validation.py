"""
test_validation.py - Unit tests for the validation module.

"""
import numpy as np
from src.validation import validate_solution

def test_valid_solution_passes():
  """
  Complete valid solution - no violations.
  
  """
  stations = [{"id": 1, "name": "A"}, {"id": 2, "name": "B"}]
  routes = [{"id": 1, "stations": [1, 2], "cost": 400}]
  x = np.array([1.0])
  result = validate_solution(x, stations, routes, max_buses=1)
  assert result["valid"]
  assert result["violations"] == []
  assert result["total_cost"] == 400.0
  assert result["buses_used"] == 1

def test_uncovered_station_fails():
    """
    Station 2 has no routes — should produce a violation.
    
    """
    stations = [{"id": 1, "name": "A"}, {"id": 2, "name": "B"}]
    routes = [{"id": 1, "stations": [1], "cost": 400}]
    x = np.array([1.0])
    result = validate_solution(x, stations, routes)
    assert not result["valid"]
    assert any("without coverage" in v for v in result["violations"])


def test_fleet_size_exceeded_fails():
    """
    20 routes selected but max_buses=15 — fleet violation.
    
    """
    stations = [{"id": 1, "name": "A"}]
    routes = [{"id": i, "stations": [1], "cost": 400} for i in range(20)]
    x = np.ones(20)
    result = validate_solution(x, stations, routes, max_buses=15)
    assert not result["valid"]
    assert any("Fleet exceeded" in v for v in result["violations"])
"""test_data.py — Tests for the data loading module."""
import pytest
import json
from src.data import load_stations, load_routes, DataValidationError


def test_load_stations_success():
  """Load real stations file — should return 50 stations."""
  stations = load_stations()
  assert len(stations) == 50


def test_load_routes_success():
  """Load real routes file — should return 25 routes."""
  routes = load_routes()
  assert len(routes) == 25

def test_load_stations_missing_file():
  """Missing file should raise FileNotFoundError."""
  with pytest.raises(FileNotFoundError):
    load_stations("data/nonexistent.json")

def test_validate_stations_negative(tmp_path):
  """Negative demand should raise DataValidationError."""
  bad_data = [{"id": 1, "name": "A", "demand": -10}]
  f = tmp_path / "bad_stations.json"
  f.write_text(json.dumps(bad_data))
  with pytest.raises(DataValidationError):
    load_stations(str(f))


def test_validate_routes_empty(tmp_path):
  """Empty routes list should raise DataValidationError."""
  f = tmp_path / "empty_routes.json"
  f.write_text(json.dumps([]))
  with pytest.raises(DataValidationError):
    load_routes(str(f))
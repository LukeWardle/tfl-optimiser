"""
data.py — TfL data loading and validation
==========================================
Loads stations.json and routes.json, validates all fields,
and raises DataValidationError for any malformed input.
"""

import json
from pathlib import Path
from typing import List, Dict

class DataValidationError(Exception):
    """Raised when loaded data fails validation checks."""
    pass

def load_stations(filepath: str = "data/stations.json") -> List[Dict]:
    """
    Load and validate station data from JSON

    Args:
      filepath: Path to stations JSON file.

    Returns:
      List of validated station dicts.
    
    Raises:
      FileNotFoundError: If file not found.
      DataValidationError: If data is malformed.
    
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Stations file not found: {filepath}")
    with open(path, "r") as f:
        stations = json.load(f)
    _validate_stations(stations)
    return stations

def load_routes(filepath: str = "data/routes.json") -> List[Dict]:
    """
    Load and validate route data from JSON

    Args:
      filepath: Path to routes JSON file.

    Returns:
      List of validated routes dicts.
    
    Raises:
      FileNotFoundError: If file not found.
      DataValidationError: If data is malformed.
    
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Routes file not found: {filepath}")
    with open(path, "r") as f:
        routes = json.load(f)
    _validate_routes(routes)
    return routes

def _validate_stations(stations: List[Dict]) -> None:
     """Validate station list — called internally by load_stations()."""
     if not stations:
         raise DataValidationError("Stations list is empty")
     required = {"id", "name", "demand"}
     for i, s in enumerate(stations):
         missing = required - set(s.keys())
         if missing:
             raise DataValidationError(f"Station {i}: missing fields {missing}")
         if not isinstance(s["id"], int) or s["id"] < 1:
             raise DataValidationError(f"Station {i}: invalid id {s['id']}")
         if not isinstance (s["demand"], (int, float)) or s["demand"] < 0:
             raise DataValidationError(f"Station {i}: invalid demand {s['demand']}")
     ids = [s["id"] for s in stations]
     if len(ids) != len(set(ids)):
         raise DataValidationError("Duplicate station IDs found")

def _validate_routes(routes: List[Dict]) -> None:
     """Validate route list — called internally by load_routes()."""
     if not routes:
         raise DataValidationError("Routes list is empty")
     required = {"id", "stations", "cost", "capacity"}
     for i, s in enumerate(routes):
         missing = required - set(s.keys())
         if missing:
             raise DataValidationError(f"Route {i}: missing field {missing}")
         if not isinstance(s["id"], int) or s["id"] < 1:
             raise DataValidationError(f"Route {i}: invalid id {s['id']}")
         if not isinstance(s["stations"], list) or not s["stations"]:
             raise DataValidationError(f"Route {i}: invalid station {s['stations']}")
         if not isinstance(s["cost"], (int, float)) or s["cost"] <= 0:
             raise DataValidationError(f"Route {i}: invalid cost {s['cost']}")
         if not isinstance(s["capacity"], int) or s["capacity"] <= 0:
             raise DataValidationError(f"Route {i}: invalid capacity {s['capacity']}")
     ids = [s["id"] for s in routes]
     if len(ids) != len(set(ids)):
         raise DataValidationError("Duplicate route IDs found")
      
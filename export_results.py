"""
export_results.py - Export optimisation results to CSV for stakeholders

Produce three files in results/:
  selected_routes.csv   - which routes to operate
  coverage_summary.csv  - coverage per station
  summary.csv           - headline metrics for management

"""
import csv 
from pathlib import Path 
from src.data import load_stations, load_routes 
from src.formulation import formulate_problem 
from src.solver import solve_optimization 
from src.validation import validate_solution

def export_results(output_dir: str = "results") -> None:
  """
  Run optmisation and export results to CSV files.
  
  """
  Path(output_dir).mkdir(exist_ok=True)

  # Run pipeline
  stations = load_stations()
  routes = load_routes()

  problem = formulate_problem(stations, routes, max_buses = 15)
  result = solve_optimization(
    problem["c"],
    problem["A_ub"],
    problem["b_ub"],
    problem["bounds"]
  )
  if not result["success"]:
    print(f"Optimisation failed - cannot export results.")
    return
  validation = validate_solution(result["solution"], stations, routes)

   # ── File 1: Selected routes ───────────────────────────────── 
  with open(Path(output_dir)/"selected_routes.csv", "w",newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Route ID", "Name", "Stations", "Cost (£)", "selected"])
    for j, route in enumerate(routes):
      sel = "Yes" if result["solution"][j] > 0.5 else "No"
      writer.writerow([
        route["id"],
        route.get("name", f"Route {route['id']}"),
        len(route["stations"]),
        route["cost"],
        sel,
      ])
  print(f"Exported: {output_dir}/selected_routes.csv")

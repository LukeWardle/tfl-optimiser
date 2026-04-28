# Create verify_formulation.py in the project root 
""" 
verify_formulation.py — Sanity-check formulation on real TfL data. 
Run before solver to catch data/formulation issues early. 

""" 
from src.data import load_stations, load_routes
from src.formulation import build_coverage_matrix, formulate_problem
import numpy as np

stations = load_stations()
routes = load_routes()
print(f"Loaded: {len(stations)} stations, {len(routes)} routes")

prob = formulate_problem(stations, routes, max_buses=15)
print(f"c shape:     {prob['c'].shape}          # Should be (25,)") 
print(f"A_ub shape:  {prob['A_ub'].shape}     # Should be (76, 25)") 
print(f"b_ub shape:  {prob['b_ub'].shape}     # Should be (76,)") 
print(f"Cost range:  £{prob['c'].min():.0f} – £{prob['c'].max():.0f}/day")

# Coverage check
A_cov = build_coverage_matrix(stations, routes)
coverage_per_station = A_cov.sum(axis=1) # How many routes cover each station
sparsity = 1-(A_cov != 0).mean()
print(f"\nCoverage matrix sparsity: {sparsity:.1%}")
print(f"Min routes per station: {coverage_per_station.min():.0f}") 
print(f"Max routes per station: {coverage_per_station.max():.0f}") 

if coverage_per_station.min() == 0: 
  uncovered = np.where(coverage_per_station == 0)[0] 
  print(f"WARNING: {len(uncovered)} stations uncovered: {list(uncovered)}") 
  print("Add routes covering these stations to routes.json before solving.") 
else: 
  print("All stations have at least one route — formulation is feasible") 